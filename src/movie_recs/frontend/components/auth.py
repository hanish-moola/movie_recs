"""Authentication UI components"""
import streamlit as st
from src.movie_recs.frontend.utils.session import logout


def render_login_logout_button():
    """Render login/logout button in sidebar"""
    st.sidebar.markdown("---")
    
    if st.session_state.get('is_authenticated', False):
        username = st.session_state.get('username', 'User')
        st.sidebar.markdown(f"**Logged in as:** {username}")
        
        if st.sidebar.button("Logout", key="logout_button"):
            logout()
            st.sidebar.success("Logged out successfully")
            st.rerun()
    else:
        st.sidebar.info("Please log in to access all features")
        if st.sidebar.button("Go to Login", key="go_to_login"):
            st.switch_page("pages/05_Login.py")

