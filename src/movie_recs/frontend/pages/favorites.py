"""Favorites page"""
import streamlit as st
from src.movie_recs.frontend.utils.session import require_auth
from src.movie_recs.frontend.database.favorites import get_favorites, get_favorite_count
from src.movie_recs.frontend.components.movie_card import render_movie_card
from src.movie_recs.frontend.utils.movie_data import search_movies


def render():
    """Render the favorites page"""
    if not require_auth():
        return
    
    st.title("❤️ My Favorites")
    
    user_id = st.session_state.get('user_id')
    favorite_count = get_favorite_count(user_id)
    
    st.metric("Total Favorites", favorite_count)
    st.markdown("---")
    
    if favorite_count == 0:
        st.info("You haven't added any favorites yet. Start browsing movies and add some favorites!")
        if st.button("Browse Movies"):
            st.switch_page("pages/02_Browse.py")
        return
    
    # Search/filter favorites
    search_query = st.text_input("🔍 Search your favorites...", key="favorites_search")
    
    # Get all favorites
    all_favorites = get_favorites(user_id)
    
    # Filter favorites by search query
    if search_query:
        filtered_favorites = []
        query_lower = search_query.lower()
        for fav in all_favorites:
            title = fav.get('title', '').lower()
            overview = fav.get('overview', '').lower()
            genres = fav.get('genres', '').lower()
            if query_lower in title or query_lower in overview or query_lower in genres:
                filtered_favorites.append(fav)
        favorites_to_show = filtered_favorites
    else:
        favorites_to_show = all_favorites
    
    if not favorites_to_show:
        st.warning("No favorites match your search.")
    else:
        st.subheader(f"Showing {len(favorites_to_show)} favorites")
        
        # Display favorites
        for idx, movie in enumerate(favorites_to_show):
            render_movie_card(movie, show_favorite_button=True, card_id=f"favorites_{idx}")

