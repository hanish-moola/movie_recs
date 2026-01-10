"""Movie data loading and search utilities"""
import pandas as pd
import streamlit as st
from pathlib import Path
from src.movie_recs.frontend.config import MOVIES_DATASET_PATH, TMDB_DATASET_PATH


@st.cache_data
def load_movie_data() -> pd.DataFrame:
    """
    Load and combine movie data from both CSV files
    
    Returns:
        Combined DataFrame with standardized columns
    """
    movies_list = []
    
    # Load movies_dataset.csv
    if MOVIES_DATASET_PATH.exists():
        try:
            df1 = pd.read_csv(MOVIES_DATASET_PATH)
            # Standardize columns
            if 'id' in df1.columns and 'title' in df1.columns:
                df1 = df1.rename(columns={'id': 'movie_id'})
                df1['source'] = 'movies_dataset'
                movies_list.append(df1)
        except Exception as e:
            st.warning(f"Error loading movies_dataset.csv: {e}")
    
    # Load 10k_tmdb_dataset.csv
    if TMDB_DATASET_PATH.exists():
        try:
            df2 = pd.read_csv(TMDB_DATASET_PATH)
            # Standardize columns - this dataset uses 'index' as ID
            if 'index' in df2.columns:
                df2 = df2.rename(columns={'index': 'movie_id'})
            elif 'id' in df2.columns:
                df2 = df2.rename(columns={'id': 'movie_id'})
            df2['source'] = 'tmdb_dataset'
            movies_list.append(df2)
        except Exception as e:
            st.warning(f"Error loading 10k_tmdb_dataset.csv: {e}")
    
    if not movies_list:
        return pd.DataFrame()
    
    # Combine datasets
    combined_df = pd.concat(movies_list, ignore_index=True)
    
    # Standardize column names
    column_mapping = {
        'title': 'title',
        'genres': 'genres',
        'overview': 'overview',
        'release_date': 'release_date',
        'popularity': 'popularity',
        'vote_average': 'vote_average',
        'vote_count': 'vote_count',
        'original_language': 'original_language',
    }
    
    # Keep only columns that exist
    available_cols = {}
    for std_col, possible_cols in column_mapping.items():
        for col in combined_df.columns:
            if col.lower() == std_col.lower() or col.lower() == possible_cols.lower():
                available_cols[std_col] = col
                break
    
    # Select and rename columns
    cols_to_keep = ['movie_id', 'source'] + list(available_cols.keys())
    cols_to_keep = [c for c in cols_to_keep if c in combined_df.columns or c in available_cols.values()]
    
    final_df = combined_df[cols_to_keep].copy()
    
    # Rename to standard names
    rename_dict = {v: k for k, v in available_cols.items()}
    final_df = final_df.rename(columns=rename_dict)
    
    # Handle duplicates - keep first occurrence
    final_df = final_df.drop_duplicates(subset=['movie_id'], keep='first')
    
    # Fill missing values
    final_df['overview'] = final_df.get('overview', pd.Series()).fillna('')
    final_df['genres'] = final_df.get('genres', pd.Series()).fillna('')
    final_df['title'] = final_df.get('title', pd.Series()).fillna('Unknown')
    
    return final_df


def search_movies(query: str, filters: dict = None, limit: int = None, offset: int = 0) -> pd.DataFrame:
    """
    Search movies by query and apply filters
    
    Args:
        query: Search query string
        filters: Dictionary of filters (genre, min_year, max_year, min_rating, language)
        limit: Maximum number of results
        offset: Offset for pagination
        
    Returns:
        Filtered DataFrame
    """
    df = load_movie_data()
    
    if df.empty:
        return df
    
    # Apply text search
    if query:
        query_lower = query.lower()
        mask = (
            df['title'].str.lower().str.contains(query_lower, na=False) |
            df.get('overview', pd.Series()).str.lower().str.contains(query_lower, na=False) |
            df.get('genres', pd.Series()).str.lower().str.contains(query_lower, na=False)
        )
        df = df[mask]
    
    # Apply filters
    if filters:
        # Genre filter
        if 'genre' in filters and filters['genre']:
            genre_mask = df.get('genres', pd.Series()).str.lower().str.contains(
                filters['genre'].lower(), na=False
            )
            df = df[genre_mask]
        
        # Year filters
        if 'min_year' in filters and filters['min_year']:
            if 'release_date' in df.columns:
                df['year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year
                df = df[df['year'] >= filters['min_year']]
        
        if 'max_year' in filters and filters['max_year']:
            if 'year' not in df.columns and 'release_date' in df.columns:
                df['year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year
            if 'year' in df.columns:
                df = df[df['year'] <= filters['max_year']]
        
        # Rating filter
        if 'min_rating' in filters and filters['min_rating']:
            if 'vote_average' in df.columns:
                df = df[df['vote_average'] >= filters['min_rating']]
        
        # Language filter
        if 'language' in filters and filters['language']:
            if 'original_language' in df.columns:
                df = df[df['original_language'] == filters['language']]
    
    # Sort by relevance (title match first) then popularity
    if query:
        df['title_match'] = df['title'].str.lower().str.contains(query.lower(), na=False).astype(int)
        df = df.sort_values(['title_match', 'popularity'], ascending=[False, False])
        df = df.drop(columns=['title_match'])
    elif 'popularity' in df.columns:
        df = df.sort_values('popularity', ascending=False)
    
    # Pagination
    if offset > 0:
        df = df.iloc[offset:]
    if limit:
        df = df.head(limit)
    
    return df.reset_index(drop=True)


def get_movie_details(movie_id: str) -> dict:
    """
    Get detailed information for a specific movie
    
    Args:
        movie_id: Movie ID
        
    Returns:
        Dictionary with movie details or None if not found
    """
    df = load_movie_data()
    
    if df.empty:
        return None
    
    # Try to find movie by ID
    movie = df[df['movie_id'].astype(str) == str(movie_id)]
    
    if movie.empty:
        return None
    
    movie_row = movie.iloc[0]
    
    # Convert to dictionary
    details = {
        'movie_id': str(movie_row.get('movie_id', '')),
        'title': movie_row.get('title', 'Unknown'),
        'genres': movie_row.get('genres', ''),
        'overview': movie_row.get('overview', ''),
        'release_date': movie_row.get('release_date', ''),
        'popularity': movie_row.get('popularity', 0),
        'vote_average': movie_row.get('vote_average', 0),
        'vote_count': movie_row.get('vote_count', 0),
        'original_language': movie_row.get('original_language', ''),
        'source': movie_row.get('source', ''),
    }
    
    return details

