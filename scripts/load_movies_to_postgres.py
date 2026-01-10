"""Script to load movie data from CSV files into PostgreSQL"""
import pandas as pd
import sys
from pathlib import Path
from sqlalchemy import create_engine

try:
    from tqdm import tqdm
    HAS_TQDM = True
except ImportError:
    HAS_TQDM = False
    def tqdm(iterable, **kwargs):
        return iterable

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.movie_recs.frontend.config import (
    MOVIES_DATASET_PATH,
    TMDB_DATASET_PATH,
    POSTGRES_CONNECTION_STRING
)
from src.movie_recs.frontend.database.postgres_schema import init_schema, Movie, get_session


def load_and_standardize_movies():
    """Load movies from CSV files and standardize columns"""
    movies_list = []
    
    # Load movies_dataset.csv
    if MOVIES_DATASET_PATH.exists():
        print(f"Loading {MOVIES_DATASET_PATH}...")
        try:
            df1 = pd.read_csv(MOVIES_DATASET_PATH)
            if 'id' in df1.columns and 'title' in df1.columns:
                df1 = df1.rename(columns={'id': 'movie_id'})
                df1['source'] = 'movies_dataset'
                movies_list.append(df1)
                print(f"  Loaded {len(df1)} movies")
        except Exception as e:
            print(f"Error loading movies_dataset.csv: {e}")
    
    # Load 10k_tmdb_dataset.csv
    if TMDB_DATASET_PATH.exists():
        print(f"Loading {TMDB_DATASET_PATH}...")
        try:
            df2 = pd.read_csv(TMDB_DATASET_PATH)
            if 'index' in df2.columns:
                df2 = df2.rename(columns={'index': 'movie_id'})
            elif 'id' in df2.columns:
                df2 = df2.rename(columns={'id': 'movie_id'})
            df2['source'] = 'tmdb_dataset'
            movies_list.append(df2)
            print(f"  Loaded {len(df2)} movies")
        except Exception as e:
            print(f"Error loading 10k_tmdb_dataset.csv: {e}")
    
    if not movies_list:
        print("No movie data found!")
        return None
    
    # Combine datasets
    combined_df = pd.concat(movies_list, ignore_index=True)
    
    # Standardize columns
    column_mapping = {
        'movie_id': 'movie_id',
        'title': 'title',
        'genres': 'genres',
        'overview': 'overview',
        'release_date': 'release_date',
        'popularity': 'popularity',
        'vote_average': 'vote_average',
        'vote_count': 'vote_count',
        'original_language': 'original_language',
        'source': 'source',
    }
    
    # Select and rename columns
    available_cols = {}
    for std_col in column_mapping.keys():
        if std_col in combined_df.columns:
            available_cols[std_col] = std_col
        else:
            # Try to find similar column names
            for col in combined_df.columns:
                if col.lower() == std_col.lower():
                    available_cols[std_col] = col
                    break
    
    # Select columns that exist
    cols_to_keep = [c for c in column_mapping.keys() if c in available_cols.values() or c in combined_df.columns]
    final_df = combined_df[[c for c in cols_to_keep if c in combined_df.columns]].copy()
    
    # Handle duplicates - keep first occurrence
    final_df = final_df.drop_duplicates(subset=['movie_id'], keep='first')
    
    # Fill missing values
    final_df['overview'] = final_df.get('overview', pd.Series()).fillna('')
    final_df['genres'] = final_df.get('genres', pd.Series()).fillna('')
    final_df['title'] = final_df.get('title', pd.Series()).fillna('Unknown')
    
    # Convert movie_id to string
    final_df['movie_id'] = final_df['movie_id'].astype(str)
    
    return final_df


def load_to_postgres(df, batch_size=1000):
    """Load DataFrame to PostgreSQL in batches"""
    print(f"\nInitializing database schema...")
    init_schema()
    
    print(f"\nLoading {len(df)} movies to PostgreSQL...")
    engine = create_engine(POSTGRES_CONNECTION_STRING)
    
    # Prepare data for insertion
    movies_data = []
    for _, row in df.iterrows():
        movie = {
            'id': str(row.get('movie_id', '')),
            'title': str(row.get('title', 'Unknown'))[:500],  # Limit title length
            'genres': str(row.get('genres', ''))[:200] if pd.notna(row.get('genres')) else '',
            'overview': str(row.get('overview', ''))[:5000] if pd.notna(row.get('overview')) else '',
            'release_date': str(row.get('release_date', ''))[:50] if pd.notna(row.get('release_date')) else None,
            'popularity': float(row.get('popularity', 0)) if pd.notna(row.get('popularity')) else 0.0,
            'vote_average': float(row.get('vote_average', 0)) if pd.notna(row.get('vote_average')) else 0.0,
            'vote_count': int(row.get('vote_count', 0)) if pd.notna(row.get('vote_count')) else 0,
            'original_language': str(row.get('original_language', ''))[:10] if pd.notna(row.get('original_language')) else '',
            'source': str(row.get('source', 'unknown')),
        }
        movies_data.append(movie)
    
    # Insert in batches
    if HAS_TQDM:
        pbar = tqdm(total=len(movies_data), desc="Inserting movies")
    else:
        print(f"Inserting {len(movies_data)} movies...")
    
    for i in range(0, len(movies_data), batch_size):
        batch = movies_data[i:i + batch_size]
        batch_df = pd.DataFrame(batch)
        
        # Use pandas to_sql for efficient bulk insert
        batch_df.to_sql(
            'movies',
            engine,
            if_exists='append',
            index=False,
            method='multi'
        )
        
        if HAS_TQDM:
            pbar.update(len(batch))
        elif (i // batch_size + 1) % 10 == 0:
            print(f"  Inserted {i + len(batch)}/{len(movies_data)} movies...")
    
    if HAS_TQDM:
        pbar.close()
    
    print(f"\n✓ Successfully loaded {len(movies_data)} movies to PostgreSQL")


def main():
    """Main function"""
    print("=" * 60)
    print("Movie Data Loader - CSV to PostgreSQL")
    print("=" * 60)
    
    # Check PostgreSQL connection
    from src.movie_recs.frontend.database.postgres_schema import check_connection
    if not check_connection():
        print("\n✗ Cannot connect to PostgreSQL. Please ensure:")
        print("  1. PostgreSQL is running")
        print("  2. Database 'movie_recs' exists")
        print("  3. Connection settings in config.py are correct")
        print("  4. Environment variables are set if needed")
        sys.exit(1)
    
    # Load movies from CSV
    df = load_and_standardize_movies()
    if df is None or df.empty:
        print("No movies to load!")
        sys.exit(1)
    
    print(f"\nTotal unique movies: {len(df)}")
    
    # Ask for confirmation
    response = input("\nProceed with loading to PostgreSQL? (y/n): ")
    if response.lower() != 'y':
        print("Aborted.")
        sys.exit(0)
    
    # Load to PostgreSQL
    try:
        load_to_postgres(df)
        print("\n✓ Done!")
    except Exception as e:
        print(f"\n✗ Error loading to PostgreSQL: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

