"""Movie detail page - Streamlit pages format"""
import streamlit as st
from src.movie_recs.frontend.utils.movie_data import get_movie_details
from src.movie_recs.frontend.components.movie_card import render_movie_card
from src.movie_recs.frontend.database.favorites import add_favorite, remove_favorite, is_favorite
from src.movie_recs.frontend.utils.session import check_authentication


def render():
    """Render movie detail page"""
    # Get movie_id from query params or session state
    try:
        movie_id = st.query_params.get("movie_id") or st.session_state.get("selected_movie_id")
    except:
        movie_id = st.session_state.get("selected_movie_id")
    
    if not movie_id:
        st.error("No movie selected")
        st.info("Please select a movie from the browse page")
        if st.button("Go to Browse"):
            st.switch_page("pages/02_Browse.py")
        return
    
    # Get movie details
    movie = get_movie_details(str(movie_id))
    
    if not movie:
        st.error("Movie not found")
        if st.button("Go to Browse"):
            st.switch_page("pages/02_Browse.py")
        return
    
    # Back button
    if st.button("← Back to Browse"):
        st.switch_page("pages/02_Browse.py")
    
    st.title(movie.get('title', 'Unknown'))
    st.markdown("---")
    
    # Movie details layout
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # Poster placeholder
        st.image("https://via.placeholder.com/300x450?text=No+Poster", width=300)
        
        # Favorite button
        if check_authentication():
            user_id = st.session_state.get('user_id')
            is_fav = is_favorite(user_id, str(movie_id))
            
            if is_fav:
                if st.button("❤️ Remove from Favorites", use_container_width=True):
                    if remove_favorite(user_id, str(movie_id)):
                        st.success("Removed from favorites!")
                        st.rerun()
            else:
                if st.button("🤍 Add to Favorites", use_container_width=True):
                    if add_favorite(user_id, str(movie_id), movie.get('title')):
                        st.success("Added to favorites!")
                        st.rerun()
        else:
            st.info("Log in to add to favorites")
    
    with col2:
        # Basic info
        st.subheader("Movie Information")
        
        col_info1, col_info2 = st.columns(2)
        with col_info1:
            if movie.get('release_date'):
                st.write(f"**Release Date:** {movie.get('release_date')}")
            if movie.get('genres'):
                st.write(f"**Genres:** {movie.get('genres')}")
        
        with col_info2:
            if movie.get('vote_average', 0) > 0:
                st.write(f"**Rating:** ⭐ {movie.get('vote_average'):.1f}/10")
            if movie.get('vote_count', 0) > 0:
                st.write(f"**Votes:** {movie.get('vote_count'):,}")
        
        if movie.get('original_language'):
            st.write(f"**Language:** {movie.get('original_language').upper()}")
        
        st.markdown("---")
        
        # Overview
        if movie.get('overview'):
            st.subheader("Overview")
            st.write(movie.get('overview'))
        
        # Additional info
        if movie.get('popularity'):
            st.markdown("---")
            st.caption(f"Popularity: {movie.get('popularity'):.2f}")

# Render the page
if __name__ == "__main__":
    render()
else:
    render()

