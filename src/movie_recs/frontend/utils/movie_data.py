"""Movie data loading and search utilities"""
import pandas as pd
import streamlit as st
from pathlib import Path
from sqlalchemy import text
from src.movie_recs.frontend.config import (
    MOVIES_DATASET_PATH,
    TMDB_DATASET_PATH,
    USE_POSTGRES
)
from src.movie_recs.frontend.database.postgres_schema import check_connection, get_session


def _load_from_csv() -> pd.DataFrame:
    """Load movie data from CSV files (fallback method)"""
    movies_list = []
    
    # Load movies_dataset.csv
    if MOVIES_DATASET_PATH.exists():
        try:
            df1 = pd.read_csv(MOVIES_DATASET_PATH)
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
    
    # Handle duplicates
    final_df = final_df.drop_duplicates(subset=['movie_id'], keep='first')
    
    # Fill missing values
    final_df['overview'] = final_df.get('overview', pd.Series()).fillna('')
    final_df['genres'] = final_df.get('genres', pd.Series()).fillna('')
    final_df['title'] = final_df.get('title', pd.Series()).fillna('Unknown')
    
    return final_df


def _load_from_postgres() -> pd.DataFrame:
    """Load movie data from PostgreSQL"""
    try:
        session = get_session()
        sql = text(
            """
            SELECT
                m.id AS movie_id,
                m.title,
                COALESCE(string_agg(DISTINCT g.name, ', ' ORDER BY g.name), '') AS genres,
                COALESCE(m.overview, '') AS overview,
                m.release_date,
                COALESCE(m.popularity, 0) AS popularity,
                COALESCE(m.vote_average, 0) AS vote_average,
                COALESCE(m.vote_count, 0) AS vote_count,
                COALESCE(m.original_language, '') AS original_language
            FROM movies m
            LEFT JOIN movie_genres mg ON mg.movie_id = m.id
            LEFT JOIN genres g ON g.id = mg.genre_id
            GROUP BY m.id
            """
        )
        result = session.execute(sql)
        df = pd.DataFrame(result.fetchall(), columns=result.keys())
        session.close()
        return df
    except Exception as e:
        st.warning(f"Error loading from PostgreSQL: {e}. Falling back to CSV.")
        return pd.DataFrame()


@st.cache_data
def load_movie_data() -> pd.DataFrame:
    """
    Load movie data from PostgreSQL (preferred) or CSV files (fallback)
    
    Returns:
        DataFrame with standardized columns
    """
    # Try PostgreSQL first if enabled
    if USE_POSTGRES and check_connection():
        df = _load_from_postgres()
        if not df.empty:
            return df
    
    # Fallback to CSV
    return _load_from_csv()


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
    # Use PostgreSQL if available, otherwise fall back to in-memory search
    if USE_POSTGRES and check_connection():
        return _search_postgres(query, filters, limit, offset)
    else:
        return _search_csv(query, filters, limit, offset)


def _search_postgres(query: str, filters: dict = None, limit: int = None, offset: int = 0) -> pd.DataFrame:
    """Search movies using PostgreSQL queries"""
    try:
        session = get_session()
        conditions = []
        params = {}

        if query:
            params["q"] = f"%{query.lower()}%"
            conditions.append(
                "(LOWER(m.title) LIKE :q OR LOWER(m.overview) LIKE :q OR LOWER(g.name) LIKE :q)"
            )

        if filters:
            genre = filters.get("genre") if filters else None
            if genre:
                params["genre"] = f"%{genre.lower()}%"
                conditions.append("LOWER(g.name) LIKE :genre")

            min_year = filters.get("min_year") if filters else None
            if min_year:
                params["min_date"] = f\"{min_year}-01-01\"
                conditions.append("m.release_date >= :min_date")

            max_year = filters.get("max_year") if filters else None
            if max_year:
                params["max_date"] = f\"{max_year}-12-31\"
                conditions.append("m.release_date <= :max_date")

            min_rating = filters.get("min_rating") if filters else None
            if min_rating is not None:
                params["min_rating"] = min_rating
                conditions.append("m.vote_average >= :min_rating")

            language = filters.get("language") if filters else None
            if language:
                params["language"] = language
                conditions.append("m.original_language = :language")

        where_clause = f\"WHERE {' AND '.join(conditions)}\" if conditions else \"\"
        order_clause = \"ORDER BY m.popularity DESC\"
        if query:
            order_clause = (
                \"ORDER BY CASE WHEN LOWER(m.title) LIKE :q THEN 1 ELSE 0 END DESC, \"
                \"m.popularity DESC\"
            )

        limit_clause = \"\"
        if limit:
            params[\"limit\"] = limit
            limit_clause += \" LIMIT :limit\"
        if offset:
            params[\"offset\"] = offset
            limit_clause += \" OFFSET :offset\"

        sql = text(
            f\"\"\"\n            SELECT\n                m.id AS movie_id,\n                m.title,\n                COALESCE(string_agg(DISTINCT g.name, ', ' ORDER BY g.name), '') AS genres,\n                COALESCE(m.overview, '') AS overview,\n                m.release_date,\n                COALESCE(m.popularity, 0) AS popularity,\n                COALESCE(m.vote_average, 0) AS vote_average,\n                COALESCE(m.vote_count, 0) AS vote_count,\n                COALESCE(m.original_language, '') AS original_language\n            FROM movies m\n            LEFT JOIN movie_genres mg ON mg.movie_id = m.id\n            LEFT JOIN genres g ON g.id = mg.genre_id\n            {where_clause}\n            GROUP BY m.id\n            {order_clause}\n            {limit_clause}\n            \"\"\"\n        )

        result = session.execute(sql, params)
        df = pd.DataFrame(result.fetchall(), columns=result.keys())
        session.close()
        return df
    except Exception as e:
        st.warning(f"PostgreSQL search error: {e}. Falling back to CSV search.")
        return _search_csv(query, filters, limit, offset)


def _search_csv(query: str, filters: dict = None, limit: int = None, offset: int = 0) -> pd.DataFrame:
    """Search movies using in-memory DataFrame (CSV fallback)"""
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
        if 'genre' in filters and filters['genre']:
            genre_mask = df.get('genres', pd.Series()).str.lower().str.contains(
                filters['genre'].lower(), na=False
            )
            df = df[genre_mask]
        
        if 'min_year' in filters and filters['min_year']:
            if 'release_date' in df.columns:
                df['year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year
                df = df[df['year'] >= filters['min_year']]
        
        if 'max_year' in filters and filters['max_year']:
            if 'year' not in df.columns and 'release_date' in df.columns:
                df['year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year
            if 'year' in df.columns:
                df = df[df['year'] <= filters['max_year']]
        
        if 'min_rating' in filters and filters['min_rating']:
            if 'vote_average' in df.columns:
                df = df[df['vote_average'] >= filters['min_rating']]
        
        if 'language' in filters and filters['language']:
            if 'original_language' in df.columns:
                df = df[df['original_language'] == filters['language']]
    
    # Sort by relevance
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
    # Try PostgreSQL first
    if USE_POSTGRES and check_connection():
        try:
            session = get_session()
            sql = text(
                """
                SELECT
                    m.id AS movie_id,
                    m.title,
                    COALESCE(string_agg(DISTINCT g.name, ', ' ORDER BY g.name), '') AS genres,
                    COALESCE(m.overview, '') AS overview,
                    m.release_date,
                    COALESCE(m.popularity, 0) AS popularity,
                    COALESCE(m.vote_average, 0) AS vote_average,
                    COALESCE(m.vote_count, 0) AS vote_count,
                    COALESCE(m.original_language, '') AS original_language
                FROM movies m
                LEFT JOIN movie_genres mg ON mg.movie_id = m.id
                LEFT JOIN genres g ON g.id = mg.genre_id
                WHERE m.id = :movie_id
                GROUP BY m.id
                """
            )
            result = session.execute(sql, {"movie_id": movie_id}).mappings().first()
            session.close()

            if result:
                return dict(result)
        except Exception:
            pass  # Fall back to CSV
    
    # Fallback to CSV
    df = load_movie_data()
    if df.empty:
        return None
    
    movie = df[df['movie_id'].astype(str) == str(movie_id)]
    if movie.empty:
        return None
    
    movie_row = movie.iloc[0]
    return {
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
