"""Movie browse page"""
import streamlit as st
import pandas as pd
from src.movie_recs.frontend.utils.movie_data import load_movie_data, search_movies
from src.movie_recs.frontend.components.movie_card import render_movie_card
from src.movie_recs.frontend.config import ITEMS_PER_PAGE


def render():
    """Render the browse page"""
    st.title("🎬 Browse Movies")
    
    # Initialize pagination
    if 'browse_page' not in st.session_state:
        st.session_state.browse_page = 0
    
    # Search bar
    search_query = st.text_input("🔍 Search movies...", key="browse_search", value="")
    
    # Filters in sidebar
    st.sidebar.header("Filters")
    
    # Genre filter (extract unique genres from data)
    df_all = load_movie_data()
    genres_list = []
    if not df_all.empty and 'genres' in df_all.columns:
        all_genres = df_all['genres'].dropna().str.split('-').explode().str.strip()
        genres_list = sorted(all_genres.unique().tolist())
        genres_list = [g for g in genres_list if g and len(g) > 0]
    
    selected_genre = st.sidebar.selectbox("Genre", ["All"] + genres_list[:20], key="filter_genre")
    
    # Year filters
    if not df_all.empty and 'release_date' in df_all.columns:
        # Try multiple date formats to handle different date formats in datasets
        df_all['year'] = pd.to_datetime(df_all['release_date'], errors='coerce', dayfirst=True).dt.year
        years = sorted(df_all['year'].dropna().unique().tolist())
        min_year = int(years[0]) if years else 1900
        max_year = int(years[-1]) if years else 2024
        
        year_range = st.sidebar.slider(
            "Release Year Range",
            min_value=min_year,
            max_value=max_year,
            value=(min_year, max_year),
            key="filter_year"
        )
    else:
        year_range = (1900, 2024)
    
    # Rating filter
    min_rating = st.sidebar.slider(
        "Minimum Rating",
        min_value=0.0,
        max_value=10.0,
        value=0.0,
        step=0.5,
        key="filter_rating"
    )
    
    # Language filter
    languages = []
    if not df_all.empty and 'original_language' in df_all.columns:
        languages = sorted(df_all['original_language'].dropna().unique().tolist())
    
    selected_language = st.sidebar.selectbox(
        "Language",
        ["All"] + languages[:20],
        key="filter_language"
    )
    
    # Build filters dict
    filters = {}
    if selected_genre != "All":
        filters['genre'] = selected_genre
    if year_range[0] > min_year or year_range[1] < max_year:
        filters['min_year'] = year_range[0]
        filters['max_year'] = year_range[1]
    if min_rating > 0:
        filters['min_rating'] = min_rating
    if selected_language != "All":
        filters['language'] = selected_language
    
    # Search movies
    with st.spinner("Searching movies..."):
        results_df = search_movies(
            query=search_query if search_query else None,
            filters=filters if filters else None,
            limit=ITEMS_PER_PAGE,
            offset=st.session_state.browse_page * ITEMS_PER_PAGE
        )
    
    # Display results
    if not results_df.empty:
        st.subheader(f"Found {len(results_df)} movies")
        
        # Display movies in grid
        for idx, (_, movie) in enumerate(results_df.iterrows()):
            movie_dict = movie.to_dict()
            render_movie_card(movie_dict, show_favorite_button=True, card_id=f"browse_{st.session_state.browse_page}_{idx}")
        
        # Pagination
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if st.button("◀ Previous", disabled=st.session_state.browse_page == 0):
                st.session_state.browse_page -= 1
                st.rerun()
        
        with col2:
            st.write(f"Page {st.session_state.browse_page + 1}")
        
        with col3:
            if st.button("Next ▶", disabled=len(results_df) < ITEMS_PER_PAGE):
                st.session_state.browse_page += 1
                st.rerun()
    else:
        st.info("No movies found. Try adjusting your search or filters.")
        if st.button("Clear Filters"):
            st.session_state.browse_page = 0
            st.rerun()

