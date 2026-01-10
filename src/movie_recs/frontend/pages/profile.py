"""User profile page"""
import streamlit as st
from datetime import datetime
from src.movie_recs.frontend.utils.session import require_auth
from src.movie_recs.frontend.database.schema import get_connection
from src.movie_recs.frontend.database.favorites import get_favorites, get_favorite_count
from src.movie_recs.frontend.utils.auth import hash_password, verify_password, validate_password_strength
from src.movie_recs.frontend.components.user_stats import render_user_statistics


def render():
    """Render the profile page"""
    if not require_auth():
        return
    
    st.title("👤 My Profile")
    
    user_id = st.session_state.get('user_id')
    
    # Get user info from database
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT username, email, created_at FROM users WHERE id = ?",
        (user_id,)
    )
    user_data = cursor.fetchone()
    conn.close()
    
    if user_data:
        username, email, created_at = user_data
        
        # Display user info
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Username", username)
        with col2:
            st.metric("Email", email)
        
        if created_at:
            st.caption(f"Member since: {created_at}")
        
        st.markdown("---")
        
        # Statistics
        favorite_count = get_favorite_count(user_id)
        st.metric("Total Favorites", favorite_count)
        
        # User statistics component
        if favorite_count > 0:
            st.markdown("---")
            render_user_statistics(user_id)
        
        st.markdown("---")
        
        # Edit profile section
        with st.expander("Edit Profile"):
            tab1, tab2 = st.tabs(["Change Email", "Change Password"])
            
            with tab1:
                st.subheader("Change Email")
                with st.form("change_email_form"):
                    new_email = st.text_input("New Email", value=email, key="new_email")
                    password_confirm = st.text_input("Confirm Password", type="password", key="email_password")
                    submit_email = st.form_submit_button("Update Email")
                    
                    if submit_email:
                        # Verify password
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,))
                        password_hash = cursor.fetchone()[0]
                        conn.close()
                        
                        if verify_password(password_confirm, password_hash):
                            # Check if email already exists
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute("SELECT id FROM users WHERE email = ? AND id != ?", (new_email, user_id))
                            if cursor.fetchone():
                                st.error("Email already registered")
                                conn.close()
                            else:
                                cursor.execute("UPDATE users SET email = ? WHERE id = ?", (new_email, user_id))
                                conn.commit()
                                conn.close()
                                st.session_state.email = new_email
                                st.success("Email updated successfully!")
                                st.rerun()
                        else:
                            st.error("Invalid password")
            
            with tab2:
                st.subheader("Change Password")
                with st.form("change_password_form"):
                    current_password = st.text_input("Current Password", type="password", key="current_password")
                    new_password = st.text_input("New Password", type="password", key="new_password")
                    confirm_new_password = st.text_input("Confirm New Password", type="password", key="confirm_new_password")
                    submit_password = st.form_submit_button("Update Password")
                    
                    if submit_password:
                        # Validate inputs
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,))
                        password_hash = cursor.fetchone()[0]
                        conn.close()
                        
                        if not verify_password(current_password, password_hash):
                            st.error("Current password is incorrect")
                        elif new_password != confirm_new_password:
                            st.error("New passwords do not match")
                        else:
                            is_valid, error_msg = validate_password_strength(new_password)
                            if not is_valid:
                                st.error(error_msg)
                            else:
                                # Update password
                                new_password_hash = hash_password(new_password)
                                conn = get_connection()
                                cursor = conn.cursor()
                                cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_password_hash, user_id))
                                conn.commit()
                                conn.close()
                                st.success("Password updated successfully!")
        
        st.markdown("---")
        
        # Delete account section
        with st.expander("⚠️ Delete Account", expanded=False):
            st.warning("This action cannot be undone. All your data will be permanently deleted.")
            password_confirm_delete = st.text_input("Enter your password to confirm", type="password", key="delete_password")
            
            if st.button("Delete Account", type="primary"):
                if password_confirm_delete:
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,))
                    password_hash = cursor.fetchone()[0]
                    conn.close()
                    
                    if verify_password(password_confirm_delete, password_hash):
                        # Delete user (cascade will delete favorites and preferences)
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
                        conn.commit()
                        conn.close()
                        
                        # Clear session
                        from src.movie_recs.frontend.utils.session import logout
                        logout()
                        st.success("Account deleted successfully")
                        st.info("Redirecting to home page...")
                        st.rerun()
                    else:
                        st.error("Invalid password")
                else:
                    st.error("Please enter your password")

