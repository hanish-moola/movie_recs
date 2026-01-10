"""Login and registration page"""
import streamlit as st
from datetime import datetime
from src.movie_recs.frontend.database.schema import get_connection
from src.movie_recs.frontend.utils.auth import (
    hash_password, verify_password, validate_password_strength, validate_email
)


def render():
    """Render the login/registration page"""
    st.title("🔐 Login / Sign Up")
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        render_login()
    
    with tab2:
        render_signup()


def render_login():
    """Render login form"""
    st.subheader("Login to your account")
    
    with st.form("login_form"):
        username_or_email = st.text_input("Username or Email", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        remember_me = st.checkbox("Remember me", key="login_remember")
        submit_button = st.form_submit_button("Login")
        
        if submit_button:
            if not username_or_email or not password:
                st.error("Please fill in all fields")
            else:
                # Try to find user by username or email
                conn = get_connection()
                cursor = conn.cursor()
                
                cursor.execute(
                    "SELECT id, username, email, password_hash FROM users WHERE username = ? OR email = ?",
                    (username_or_email, username_or_email)
                )
                user = cursor.fetchone()
                conn.close()
                
                if user:
                    user_id, username, email, password_hash = user
                    if verify_password(password, password_hash):
                        # Login successful
                        st.session_state.is_authenticated = True
                        st.session_state.user_id = user_id
                        st.session_state.username = username
                        st.session_state.email = email
                        st.session_state.login_timestamp = datetime.now()
                        
                        st.success(f"Welcome back, {username}!")
                        st.rerun()
                    else:
                        st.error("Invalid password")
                else:
                    st.error("User not found")


def render_signup():
    """Render registration form"""
    st.subheader("Create a new account")
    
    with st.form("signup_form"):
        username = st.text_input("Username", key="signup_username")
        email = st.text_input("Email", key="signup_email")
        password = st.text_input("Password", type="password", key="signup_password")
        confirm_password = st.text_input("Confirm Password", type="password", key="signup_confirm")
        submit_button = st.form_submit_button("Sign Up")
        
        if submit_button:
            # Validate inputs
            errors = []
            
            if not username:
                errors.append("Username is required")
            elif len(username) < 3:
                errors.append("Username must be at least 3 characters")
            
            if not email:
                errors.append("Email is required")
            elif not validate_email(email):
                errors.append("Invalid email format")
            
            if not password:
                errors.append("Password is required")
            else:
                is_valid, error_msg = validate_password_strength(password)
                if not is_valid:
                    errors.append(error_msg)
            
            if password != confirm_password:
                errors.append("Passwords do not match")
            
            if errors:
                for error in errors:
                    st.error(error)
            else:
                # Check for duplicate username/email
                conn = get_connection()
                cursor = conn.cursor()
                
                cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
                if cursor.fetchone():
                    st.error("Username already exists")
                    conn.close()
                    return
                
                cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
                if cursor.fetchone():
                    st.error("Email already registered")
                    conn.close()
                    return
                
                # Create new user
                password_hash = hash_password(password)
                try:
                    cursor.execute(
                        "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                        (username, email, password_hash)
                    )
                    conn.commit()
                    user_id = cursor.lastrowid
                    conn.close()
                    
                    st.success("Account created successfully! Please log in.")
                    st.info("Switching to login tab...")
                except Exception as e:
                    conn.close()
                    st.error(f"Error creating account: {e}")

