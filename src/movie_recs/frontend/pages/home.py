"""Home page"""
import streamlit as st
from src.movie_recs.frontend.utils.movie_data import load_movie_data
from src.movie_recs.frontend.components.movie_card import render_movie_card
from src.movie_recs.frontend.utils.session import check_authentication
from src.movie_recs.frontend.database.favorites import get_favorites


def render():
    """Render the home page"""
    st.title("🎬 Welcome to Movie Recommender")
    st.markdown("Discover your next favorite movie!")
    st.markdown("---")
    
    # Featured movies section
    st.header("🌟 Featured Movies")
    
    df = load_movie_data()
    if not df.empty:
        # Get top rated movies
        if 'vote_average' in df.columns and 'vote_count' in df.columns:
            # Filter movies with at least 100 votes
            top_movies = df[df['vote_count'] >= 100].nlargest(6, 'vote_average')
        elif 'popularity' in df.columns:
            top_movies = df.nlargest(6, 'popularity')
        else:
            top_movies = df.head(6)
        
        # Display featured movies in grid
        cols = st.columns(3)
        for idx, (_, movie) in enumerate(top_movies.iterrows()):
            with cols[idx % 3]:
                movie_dict = movie.to_dict()
                render_movie_card(movie_dict, show_favorite_button=True, card_id=f"featured_{idx}")
    else:
        st.warning("No movie data available. Please check data files.")
    
    # User's recent favorites (if authenticated)
    if check_authentication():
        st.markdown("---")
        st.header("❤️ Your Recent Favorites")
        
        favorites = get_favorites(st.session_state.get('user_id'))
        if favorites:
            # Show last 6 favorites
            recent_favorites = favorites[:6]
            cols = st.columns(3)
            for idx, movie in enumerate(recent_favorites):
                with cols[idx % 3]:
                    render_movie_card(movie, show_favorite_button=True, card_id=f"favorite_{idx}")
        else:
            st.info("You haven't added any favorites yet. Start browsing movies!")
    
    # Quick search section
    st.markdown("---")
    st.header("🔍 Quick Search")
    search_query = st.text_input("Search for movies...", key="home_search")
    
    if search_query:
        st.info(f"Searching for: {search_query}")
        st.info("Navigate to 'Browse Movies' to see search results with filters")

