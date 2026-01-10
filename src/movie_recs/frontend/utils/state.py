"""Session state management utilities"""
import streamlit as st


def init_session_state():
    """Initialize all session state variables"""
    defaults = {
        'is_authenticated': False,
        'user_id': None,
        'username': None,
        'email': None,
        'login_timestamp': None,
        'current_page': 'Home',
        'search_query': '',
        'filters': {},
        'favorites_cache': None,
        'browse_page': 0,
        'selected_movie_id': None,
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_state(key: str, default=None):
    """Get a session state value"""
    return st.session_state.get(key, default)


def set_state(key: str, value):
    """Set a session state value"""
    st.session_state[key] = value


def clear_state():
    """Clear all session state (except authentication)"""
    # Keep authentication-related state
    auth_state = {
        'is_authenticated': st.session_state.get('is_authenticated', False),
        'user_id': st.session_state.get('user_id'),
        'username': st.session_state.get('username'),
        'email': st.session_state.get('email'),
        'login_timestamp': st.session_state.get('login_timestamp'),
    }
    
    # Clear all state
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    
    # Restore authentication state
    st.session_state.update(auth_state)

