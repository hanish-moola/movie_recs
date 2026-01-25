"""Comment service - CRUD operations for user comments"""
from api.database import get_db


def create_comment(user_id: int, movie_id: str, text: str, is_public: bool = True) -> dict | None:
    """Create a new comment"""
    with get_db() as conn:
        cursor = conn.cursor()

        # Insert comment
        cursor.execute(
            "INSERT INTO user_comments (user_id, movie_id, text, is_public) VALUES (?, ?, ?, ?)",
            (user_id, str(movie_id), text, is_public)
        )
        conn.commit()
        comment_id = cursor.lastrowid

        # Fetch the comment with username
        cursor.execute(
            """SELECT c.id, c.movie_id, c.user_id, u.username, c.text, c.is_public, c.created_at, c.updated_at
               FROM user_comments c
               JOIN users u ON c.user_id = u.id
               WHERE c.id = ?""",
            (comment_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def update_comment(user_id: int, comment_id: int, text: str | None = None, is_public: bool | None = None) -> dict | None:
    """Update a comment (only by owner)"""
    with get_db() as conn:
        cursor = conn.cursor()

        # Check ownership
        cursor.execute(
            "SELECT id FROM user_comments WHERE id = ? AND user_id = ?",
            (comment_id, user_id)
        )
        if not cursor.fetchone():
            return None

        # Build update query
        updates = []
        params = []
        if text is not None:
            updates.append("text = ?")
            params.append(text)
        if is_public is not None:
            updates.append("is_public = ?")
            params.append(is_public)

        if updates:
            updates.append("updated_at = CURRENT_TIMESTAMP")
            query = f"UPDATE user_comments SET {', '.join(updates)} WHERE id = ?"
            params.append(comment_id)
            cursor.execute(query, params)
            conn.commit()

        # Fetch updated comment
        cursor.execute(
            """SELECT c.id, c.movie_id, c.user_id, u.username, c.text, c.is_public, c.created_at, c.updated_at
               FROM user_comments c
               JOIN users u ON c.user_id = u.id
               WHERE c.id = ?""",
            (comment_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def delete_comment(user_id: int, comment_id: int) -> bool:
    """Delete a comment (only by owner)"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM user_comments WHERE id = ? AND user_id = ?",
            (comment_id, user_id)
        )
        conn.commit()
        return cursor.rowcount > 0


def get_movie_comments(movie_id: str, is_public_only: bool = True, limit: int = 50, offset: int = 0) -> tuple[list[dict], int]:
    """Get comments for a movie"""
    with get_db() as conn:
        cursor = conn.cursor()

        # Build query based on visibility filter
        if is_public_only:
            count_query = "SELECT COUNT(*) as count FROM user_comments WHERE movie_id = ? AND is_public = 1"
            select_query = """SELECT c.id, c.movie_id, c.user_id, u.username, c.text, c.is_public, c.created_at, c.updated_at
                              FROM user_comments c
                              JOIN users u ON c.user_id = u.id
                              WHERE c.movie_id = ? AND c.is_public = 1
                              ORDER BY c.created_at DESC
                              LIMIT ? OFFSET ?"""
            count_params = (str(movie_id),)
            select_params = (str(movie_id), limit, offset)
        else:
            count_query = "SELECT COUNT(*) as count FROM user_comments WHERE movie_id = ?"
            select_query = """SELECT c.id, c.movie_id, c.user_id, u.username, c.text, c.is_public, c.created_at, c.updated_at
                              FROM user_comments c
                              JOIN users u ON c.user_id = u.id
                              WHERE c.movie_id = ?
                              ORDER BY c.created_at DESC
                              LIMIT ? OFFSET ?"""
            count_params = (str(movie_id),)
            select_params = (str(movie_id), limit, offset)

        cursor.execute(count_query, count_params)
        total = cursor.fetchone()['count']

        cursor.execute(select_query, select_params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows], total


def get_user_comments(user_id: int, limit: int = 50, offset: int = 0) -> tuple[list[dict], int]:
    """Get all comments by a user"""
    with get_db() as conn:
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) as count FROM user_comments WHERE user_id = ?", (user_id,))
        total = cursor.fetchone()['count']

        cursor.execute(
            """SELECT c.id, c.movie_id, c.user_id, u.username, c.text, c.is_public, c.created_at, c.updated_at
               FROM user_comments c
               JOIN users u ON c.user_id = u.id
               WHERE c.user_id = ?
               ORDER BY c.created_at DESC
               LIMIT ? OFFSET ?""",
            (user_id, limit, offset)
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows], total


def get_comment_count(movie_id: str, is_public_only: bool = True) -> int:
    """Get count of comments for a movie"""
    with get_db() as conn:
        cursor = conn.cursor()
        if is_public_only:
            cursor.execute(
                "SELECT COUNT(*) as count FROM user_comments WHERE movie_id = ? AND is_public = 1",
                (str(movie_id),)
            )
        else:
            cursor.execute(
                "SELECT COUNT(*) as count FROM user_comments WHERE movie_id = ?",
                (str(movie_id),)
            )
        row = cursor.fetchone()
        return row['count'] if row else 0
