"""Movie card component"""
import streamlit as st
import hashlib
from src.movie_recs.frontend.database.favorites import add_favorite, remove_favorite, is_favorite
from src.movie_recs.frontend.utils.session import check_authentication


def render_movie_card(movie: dict, show_favorite_button: bool = True, card_id: str = None):
    """
    Render a movie card component
    
    Args:
        movie: Dictionary with movie data
        show_favorite_button: Whether to show favorite button
        card_id: Optional unique identifier for this card instance (prevents key collisions)
    """
    # Generate unique card ID if not provided
    if card_id is None:
        # Use movie_id + a hash of the movie dict to ensure uniqueness
        movie_id = str(movie.get('movie_id', ''))
        movie_hash = hashlib.md5(str(movie).encode()).hexdigest()[:8]
        card_id = f"{movie_id}_{movie_hash}"
    
    movie_id = str(movie.get('movie_id', ''))
    col1, col2 = st.columns([1, 3])
    
    with col1:
        # Placeholder for poster image
        st.image("https://via.placeholder.com/150x225?text=No+Poster", width=150)
    
    with col2:
        st.subheader(movie.get('title', 'Unknown'))
        
        # Genres and rating
        col_genre, col_rating = st.columns(2)
        with col_genre:
            genres = movie.get('genres', '')
            if genres:
                st.caption(f"🎭 {genres}")
        
        with col_rating:
            rating = movie.get('vote_average', 0)
            if rating > 0:
                st.caption(f"⭐ {rating:.1f}/10")
        
        # Release date
        release_date = movie.get('release_date', '')
        if release_date:
            st.caption(f"📅 {release_date}")
        
        # Overview (truncated)
        overview = movie.get('overview', '')
        if overview:
            overview_short = overview[:200] + "..." if len(overview) > 200 else overview
            st.write(overview_short)
        
        # Buttons
        col_view, col_fav = st.columns(2)
        
        with col_view:
            if st.button("View Details", key=f"view_{card_id}"):
                st.session_state.selected_movie_id = movie_id
                # Navigate to detail page (movie_id stored in session state)
                st.switch_page("pages/06_Movie_Detail.py")
        
        with col_fav:
            if show_favorite_button:
                if check_authentication():
                    user_id = st.session_state.get('user_id')
                    is_fav = is_favorite(user_id, movie_id)
                    
                    if is_fav:
                        if st.button("❤️ Remove from Favorites", key=f"fav_remove_{card_id}"):
                            if remove_favorite(user_id, movie_id):
                                st.success("Removed from favorites!")
                                st.rerun()
                            else:
                                st.error("Error removing favorite")
                    else:
                        if st.button("🤍 Add to Favorites", key=f"fav_add_{card_id}"):
                            movie_title = movie.get('title', 'Unknown')
                            if add_favorite(user_id, movie_id, movie_title):
                                st.success("Added to favorites!")
                                st.rerun()
                            else:
                                st.error("Error adding favorite or already in favorites")
                else:
                    if st.button("🤍 Add to Favorites", key=f"fav_guest_{card_id}"):
                        st.warning("Please log in to add favorites")
    
    st.markdown("---")

