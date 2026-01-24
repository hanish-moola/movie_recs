"""
Main Streamlit application entry point

DEPRECATED: This Streamlit frontend is deprecated. Please use the React webapp instead:
    cd web && VITE_API_BASE_URL=http://localhost:8000 npm run dev

The React app with FastAPI backend provides the same functionality with better UX.
"""
import streamlit as st
from pathlib import Path
from src.movie_recs.frontend.utils.state import init_session_state
from src.movie_recs.frontend.components.auth import render_login_logout_button

# Set page config
st.set_page_config(
    page_title="Movie Recommender (Legacy)",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
css_file = Path(__file__).parent / "src" / "movie_recs" / "frontend" / "styles.css"
if css_file.exists():
    with open(css_file) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Initialize session state
init_session_state()

# Initialize database
from src.movie_recs.frontend.database.schema import init_database
init_database()

# Deprecation warning
st.warning(
    "**This Streamlit app is deprecated.** "
    "Please use the new React webapp with FastAPI backend. "
    "See README.md for setup instructions."
)

# Navigation sidebar
st.sidebar.title("🎬 Movie Recommender")
st.sidebar.markdown("**(Legacy)**")
st.sidebar.markdown("---")

# Render login/logout button
render_login_logout_button()

# Main content - Default to home page
# Streamlit will handle page routing automatically via pages/ directory
# When running streamlit_app.py directly, show home page
from src.movie_recs.frontend.pages import home
home.render()

