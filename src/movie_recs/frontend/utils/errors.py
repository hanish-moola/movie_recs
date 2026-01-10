"""Error handling utilities"""
import streamlit as st
import traceback


class MovieRecommenderError(Exception):
    """Base exception for Movie Recommender"""
    pass


class AuthenticationError(MovieRecommenderError):
    """Authentication related errors"""
    pass


class DatabaseError(MovieRecommenderError):
    """Database related errors"""
    pass


class ValidationError(MovieRecommenderError):
    """Validation errors"""
    pass


def handle_error(error: Exception, user_message: str = None):
    """
    Handle and display errors to the user
    
    Args:
        error: Exception that occurred
        user_message: User-friendly error message
    """
    if user_message:
        st.error(user_message)
    else:
        st.error(f"An error occurred: {str(error)}")
    
    # Log error for debugging (in production, use proper logging)
    print(f"Error: {error}")
    print(traceback.format_exc())


def handle_database_error(error: Exception):
    """Handle database errors specifically"""
    handle_error(error, "Database error. Please try again later.")


def handle_authentication_error(error: Exception):
    """Handle authentication errors specifically"""
    handle_error(error, "Authentication failed. Please check your credentials.")


def handle_validation_error(error: Exception):
    """Handle validation errors specifically"""
    handle_error(error, f"Validation error: {str(error)}")

