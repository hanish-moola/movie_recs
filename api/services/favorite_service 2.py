"""Favorites service - ported from Streamlit database/favorites.py"""
from api.database import get_db
from api.services.movie_service import get_movie_by_id


def add_favorite(user_id: int, movie_id: str, movie_title: str | None = None) -> dict | None:
    """Add a movie to user's favorites"""
    # Get movie title if not provided
    if not movie_title:
        movie = get_movie_by_id(movie_id)
        movie_title = movie.title if movie else "Unknown"

    with get_db() as conn:
        cursor = conn.cursor()

        # Check if already favorited
        cursor.execute(
            "SELECT id FROM user_favorites WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        if cursor.fetchone():
            return None  # Already favorited

        # Add favorite
        cursor.execute(
            "INSERT INTO user_favorites (user_id, movie_id, movie_title) VALUES (?, ?, ?)",
            (user_id, str(movie_id), movie_title)
        )
        conn.commit()
        favorite_id = cursor.lastrowid

        cursor.execute(
            "SELECT id, movie_id, movie_title, added_at FROM user_favorites WHERE id = ?",
            (favorite_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def remove_favorite(user_id: int, movie_id: str) -> bool:
    """Remove a movie from user's favorites"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM user_favorites WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        conn.commit()
        return cursor.rowcount > 0


def get_favorites(user_id: int) -> list[dict]:
    """Get all favorites for a user with movie details"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, movie_id, movie_title, added_at FROM user_favorites WHERE user_id = ? ORDER BY added_at DESC",
            (user_id,)
        )
        rows = cursor.fetchall()

        favorites = []
        for row in rows:
            fav = dict(row)
            # Get full movie details
            movie = get_movie_by_id(fav['movie_id'])
            fav['movie'] = movie
            favorites.append(fav)

        return favorites


def is_favorite(user_id: int, movie_id: str) -> bool:
    """Check if a movie is in user's favorites"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM user_favorites WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        return cursor.fetchone() is not None


def get_favorite_count(user_id: int) -> int:
    """Get count of favorites for a user"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) as count FROM user_favorites WHERE user_id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
        return row['count'] if row else 0


def get_favorite_ids(user_id: int) -> list[str]:
    """Get list of all favorited movie IDs for a user"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT movie_id FROM user_favorites WHERE user_id = ?",
            (user_id,)
        )
        return [row['movie_id'] for row in cursor.fetchall()]
