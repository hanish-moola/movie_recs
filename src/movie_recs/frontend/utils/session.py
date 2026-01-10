"""Session management utilities"""
import streamlit as st
from datetime import datetime, timedelta
from src.movie_recs.frontend.config import SESSION_TIMEOUT_HOURS


def check_authentication() -> bool:
    """
    Check if user is authenticated and session is still valid
    
    Returns:
        True if authenticated and session valid, False otherwise
    """
    if not st.session_state.get('is_authenticated', False):
        return False
    
    # Check session timeout
    login_timestamp = st.session_state.get('login_timestamp')
    if login_timestamp:
        elapsed = datetime.now() - login_timestamp
        if elapsed > timedelta(hours=SESSION_TIMEOUT_HOURS):
            logout()
            return False
    
    return True


def get_current_user() -> dict:
    """
    Get current user info from session
    
    Returns:
        Dictionary with user info or None if not authenticated
    """
    if not check_authentication():
        return None
    
    return {
        'user_id': st.session_state.get('user_id'),
        'username': st.session_state.get('username'),
        'email': st.session_state.get('email'),
    }


def logout():
    """Clear session state and log out user"""
    st.session_state.is_authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.email = None
    st.session_state.login_timestamp = None
    st.session_state.favorites_cache = None


def require_auth():
    """
    Decorator/function to protect pages that require authentication
    
    Returns:
        True if authenticated, False otherwise
    """
    if not check_authentication():
        st.warning("Please log in to access this page.")
        st.info("Redirecting to login page...")
        return False
    return True

