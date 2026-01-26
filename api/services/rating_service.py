"""Rating service - CRUD operations for user ratings"""
from api.database import get_db


def upsert_rating(user_id: int, movie_id: str, rating: int) -> dict | None:
    """Add or update a movie rating"""
    with get_db() as conn:
        cursor = conn.cursor()

        # Check if rating already exists
        cursor.execute(
            "SELECT id FROM user_ratings WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        existing = cursor.fetchone()

        if existing:
            # Update existing rating
            cursor.execute(
                """UPDATE user_ratings
                   SET rating = ?, updated_at = CURRENT_TIMESTAMP
                   WHERE user_id = ? AND movie_id = ?""",
                (rating, user_id, str(movie_id))
            )
        else:
            # Add new rating
            cursor.execute(
                "INSERT INTO user_ratings (user_id, movie_id, rating) VALUES (?, ?, ?)",
                (user_id, str(movie_id), rating)
            )

        conn.commit()

        # Fetch the rating record
        cursor.execute(
            "SELECT id, movie_id, rating, created_at, updated_at FROM user_ratings WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def delete_rating(user_id: int, movie_id: str) -> bool:
    """Remove a rating"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM user_ratings WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        conn.commit()
        return cursor.rowcount > 0


def get_user_ratings(user_id: int, limit: int = 50, offset: int = 0) -> tuple[list[dict], int]:
    """Get all ratings for a user"""
    with get_db() as conn:
        cursor = conn.cursor()

        # Get total count
        cursor.execute("SELECT COUNT(*) as count FROM user_ratings WHERE user_id = ?", (user_id,))
        total = cursor.fetchone()['count']

        # Get paginated results
        cursor.execute(
            """SELECT id, movie_id, rating, created_at, updated_at
               FROM user_ratings
               WHERE user_id = ?
               ORDER BY updated_at DESC
               LIMIT ? OFFSET ?""",
            (user_id, limit, offset)
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows], total


def get_user_rating_for_movie(user_id: int, movie_id: str) -> dict | None:
    """Get user's rating for a specific movie"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, movie_id, rating, created_at, updated_at FROM user_ratings WHERE user_id = ? AND movie_id = ?",
            (user_id, str(movie_id))
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def get_movie_rating_stats(movie_id: str) -> dict:
    """Get aggregate rating stats for a movie"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT AVG(rating) as avg_rating, COUNT(*) as rating_count FROM user_ratings WHERE movie_id = ?",
            (str(movie_id),)
        )
        row = cursor.fetchone()
        return {
            'avg_rating': round(row['avg_rating'], 1) if row['avg_rating'] else None,
            'rating_count': row['rating_count'] if row else 0
        }


def get_rating_ids(user_id: int) -> dict[str, int]:
    """Get dict of movie_id -> rating for a user (for bulk UI state)"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT movie_id, rating FROM user_ratings WHERE user_id = ?",
            (user_id,)
        )
        return {row['movie_id']: row['rating'] for row in cursor.fetchall()}
