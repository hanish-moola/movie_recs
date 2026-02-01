"""Comment service using async PostgreSQL."""
from sqlalchemy import select, func, delete, and_
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import UserComment, User


async def create_comment(
    db: AsyncSession,
    user_id: int,
    movie_id: str,
    text: str,
    is_public: bool = True,
) -> dict | None:
    """Create a new comment."""
    # Insert comment
    comment = UserComment(
        user_id=user_id, movie_id=movie_id, text=text, is_public=is_public
    )
    db.add(comment)
    await db.flush()
    await db.refresh(comment)

    # Get username
    user_query = select(User.username).where(User.id == user_id)
    user_result = await db.execute(user_query)
    username = user_result.scalar_one_or_none() or "Unknown"

    return {
        "id": comment.id,
        "movie_id": comment.movie_id,
        "user_id": comment.user_id,
        "username": username,
        "text": comment.text,
        "is_public": comment.is_public,
        "created_at": comment.created_at.isoformat() if comment.created_at else None,
        "updated_at": comment.updated_at.isoformat() if comment.updated_at else None,
    }


async def update_comment(
    db: AsyncSession,
    user_id: int,
    comment_id: int,
    text: str | None = None,
    is_public: bool | None = None,
) -> dict | None:
    """Update a comment (only by owner)."""
    # Check ownership and get comment
    query = select(UserComment).where(
        UserComment.id == comment_id, UserComment.user_id == user_id
    )
    result = await db.execute(query)
    comment = result.scalar_one_or_none()

    if not comment:
        return None

    # Update fields
    if text is not None:
        comment.text = text
    if is_public is not None:
        comment.is_public = is_public

    await db.flush()
    await db.refresh(comment)

    # Get username
    user_query = select(User.username).where(User.id == user_id)
    user_result = await db.execute(user_query)
    username = user_result.scalar_one_or_none() or "Unknown"

    return {
        "id": comment.id,
        "movie_id": comment.movie_id,
        "user_id": comment.user_id,
        "username": username,
        "text": comment.text,
        "is_public": comment.is_public,
        "created_at": comment.created_at.isoformat() if comment.created_at else None,
        "updated_at": comment.updated_at.isoformat() if comment.updated_at else None,
    }


async def delete_comment(db: AsyncSession, user_id: int, comment_id: int) -> bool:
    """Delete a comment (only by owner)."""
    query = delete(UserComment).where(
        UserComment.id == comment_id, UserComment.user_id == user_id
    )
    result = await db.execute(query)
    return result.rowcount > 0


async def get_movie_comments(
    db: AsyncSession,
    movie_id: str,
    is_public_only: bool = True,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[dict], int]:
    """Get comments for a movie."""
    # Build conditions
    conditions = [UserComment.movie_id == movie_id]
    if is_public_only:
        conditions.append(UserComment.is_public == True)

    # Get total count
    count_query = select(func.count(UserComment.id)).where(and_(*conditions))
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    # Get paginated results with username
    query = (
        select(UserComment, User.username)
        .join(User, UserComment.user_id == User.id)
        .where(and_(*conditions))
        .order_by(UserComment.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(query)
    rows = result.all()

    return [
        {
            "id": comment.id,
            "movie_id": comment.movie_id,
            "user_id": comment.user_id,
            "username": username,
            "text": comment.text,
            "is_public": comment.is_public,
            "created_at": comment.created_at.isoformat() if comment.created_at else None,
            "updated_at": comment.updated_at.isoformat() if comment.updated_at else None,
        }
        for comment, username in rows
    ], total


async def get_user_comments(
    db: AsyncSession, user_id: int, limit: int = 50, offset: int = 0
) -> tuple[list[dict], int]:
    """Get all comments by a user."""
    # Get total count
    count_query = select(func.count(UserComment.id)).where(
        UserComment.user_id == user_id
    )
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    # Get paginated results with username
    query = (
        select(UserComment, User.username)
        .join(User, UserComment.user_id == User.id)
        .where(UserComment.user_id == user_id)
        .order_by(UserComment.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(query)
    rows = result.all()

    return [
        {
            "id": comment.id,
            "movie_id": comment.movie_id,
            "user_id": comment.user_id,
            "username": username,
            "text": comment.text,
            "is_public": comment.is_public,
            "created_at": comment.created_at.isoformat() if comment.created_at else None,
            "updated_at": comment.updated_at.isoformat() if comment.updated_at else None,
        }
        for comment, username in rows
    ], total


async def get_comment_count(
    db: AsyncSession, movie_id: str, is_public_only: bool = True
) -> int:
    """Get count of comments for a movie."""
    conditions = [UserComment.movie_id == movie_id]
    if is_public_only:
        conditions.append(UserComment.is_public == True)

    query = select(func.count(UserComment.id)).where(and_(*conditions))
    result = await db.execute(query)
    return result.scalar() or 0
