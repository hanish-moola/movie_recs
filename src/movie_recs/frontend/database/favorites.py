"""Database operations for user favorites"""
from src.movie_recs.frontend.database.schema import get_connection
from src.movie_recs.frontend.utils.movie_data import get_movie_details


def add_favorite(user_id: int, movie_id: str, movie_title: str = None) -> bool:
    """
    Add a movie to user's favorites
    
    Args:
        user_id: User ID
        movie_id: Movie ID
        movie_title: Movie title (optional, will be fetched if not provided)
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Get movie title if not provided
        if not movie_title:
            movie_details = get_movie_details(movie_id)
            if movie_details:
                movie_title = movie_details.get('title', 'Unknown')
            else:
                movie_title = 'Unknown'
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if already favorited
        cursor.execute(
            "SELECT id FROM user_favorites WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        if cursor.fetchone():
            conn.close()
            return False  # Already favorited
        
        # Add favorite
        cursor.execute(
            "INSERT INTO user_favorites (user_id, movie_id, movie_title) VALUES (?, ?, ?)",
            (user_id, str(movie_id), movie_title)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error adding favorite: {e}")
        return False


def remove_favorite(user_id: int, movie_id: str) -> bool:
    """
    Remove a movie from user's favorites
    
    Args:
        user_id: User ID
        movie_id: Movie ID
        
    Returns:
        True if successful, False otherwise
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "DELETE FROM user_favorites WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        conn.commit()
        deleted = cursor.rowcount > 0
        conn.close()
        return deleted
    except Exception as e:
        print(f"Error removing favorite: {e}")
        return False


def get_favorites(user_id: int) -> list:
    """
    Get all favorites for a user
    
    Args:
        user_id: User ID
        
    Returns:
        List of favorite movie dictionaries
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT movie_id, movie_title, added_at FROM user_favorites WHERE user_id = ? ORDER BY added_at DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        
        favorites = []
        for row in rows:
            movie_id, movie_title, added_at = row
            # Get full movie details
            movie_details = get_movie_details(movie_id)
            if movie_details:
                favorites.append(movie_details)
            else:
                # Fallback to basic info
                favorites.append({
                    'movie_id': movie_id,
                    'title': movie_title,
                    'added_at': added_at
                })
        
        return favorites
    except Exception as e:
        print(f"Error getting favorites: {e}")
        return []


def is_favorite(user_id: int, movie_id: str) -> bool:
    """
    Check if a movie is in user's favorites
    
    Args:
        user_id: User ID
        movie_id: Movie ID
        
    Returns:
        True if favorited, False otherwise
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id FROM user_favorites WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        result = cursor.fetchone() is not None
        conn.close()
        return result
    except Exception as e:
        print(f"Error checking favorite: {e}")
        return False


def get_favorite_count(user_id: int) -> int:
    """
    Get count of favorites for a user
    
    Args:
        user_id: User ID
        
    Returns:
        Number of favorites
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT COUNT(*) FROM user_favorites WHERE user_id = ?",
            (user_id,)
        )
        count = cursor.fetchone()[0]
        conn.close()
        return count
    except Exception as e:
        print(f"Error getting favorite count: {e}")
        return 0

