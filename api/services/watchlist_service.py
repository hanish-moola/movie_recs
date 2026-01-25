"""Watchlist service - CRUD operations for user watchlist"""
from api.database import get_db


def add_to_watchlist(user_id: int, movie_id: str) -> dict | None:
    """Add a movie to user's watchlist"""
    with get_db() as conn:
        cursor = conn.cursor()

        # Check if already in watchlist
        cursor.execute(
            "SELECT id FROM user_watchlist WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        if cursor.fetchone():
            return None  # Already in watchlist

        # Add to watchlist
        cursor.execute(
            "INSERT INTO user_watchlist (user_id, movie_id) VALUES (?, ?)",
            (user_id, str(movie_id))
        )
        conn.commit()
        item_id = cursor.lastrowid

        cursor.execute(
            "SELECT id, movie_id, added_at FROM user_watchlist WHERE id = ?",
            (item_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def remove_from_watchlist(user_id: int, movie_id: str) -> bool:
    """Remove a movie from user's watchlist"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM user_watchlist WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        conn.commit()
        return cursor.rowcount > 0


def get_watchlist(user_id: int, limit: int = 50, offset: int = 0) -> tuple[list[dict], int]:
    """Get user's watchlist"""
    with get_db() as conn:
        cursor = conn.cursor()

        # Get total count
        cursor.execute("SELECT COUNT(*) as count FROM user_watchlist WHERE user_id = ?", (user_id,))
        total = cursor.fetchone()['count']

        # Get paginated results
        cursor.execute(
            """SELECT id, movie_id, added_at
               FROM user_watchlist
               WHERE user_id = ?
               ORDER BY added_at DESC
               LIMIT ? OFFSET ?""",
            (user_id, limit, offset)
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows], total


def is_in_watchlist(user_id: int, movie_id: str) -> bool:
    """Check if a movie is in user's watchlist"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM user_watchlist WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        return cursor.fetchone() is not None


def get_watchlist_ids(user_id: int) -> list[str]:
    """Get list of all watchlist movie IDs for a user (for bulk UI state)"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT movie_id FROM user_watchlist WHERE user_id = ?",
            (user_id,)
        )
        return [row['movie_id'] for row in cursor.fetchall()]


def get_watchlist_count(user_id: int) -> int:
    """Get count of watchlist items for a user"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) as count FROM user_watchlist WHERE user_id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
        return row['count'] if row else 0
