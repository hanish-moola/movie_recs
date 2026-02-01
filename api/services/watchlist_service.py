"""Watchlist service using async PostgreSQL."""
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import UserWatchlist


async def add_to_watchlist(db: AsyncSession, user_id: int, movie_id: str) -> dict | None:
    """Add a movie to user's watchlist."""
    # Check if already in watchlist
    query = select(UserWatchlist).where(
        UserWatchlist.user_id == user_id, UserWatchlist.movie_id == movie_id
    )
    result = await db.execute(query)
    if result.scalar_one_or_none():
        return None  # Already in watchlist

    # Add to watchlist
    item = UserWatchlist(user_id=user_id, movie_id=movie_id)
    db.add(item)
    await db.flush()
    await db.refresh(item)

    return {
        "id": item.id,
        "movie_id": item.movie_id,
        "added_at": item.added_at.isoformat() if item.added_at else None,
    }


async def remove_from_watchlist(db: AsyncSession, user_id: int, movie_id: str) -> bool:
    """Remove a movie from user's watchlist."""
    query = delete(UserWatchlist).where(
        UserWatchlist.user_id == user_id, UserWatchlist.movie_id == movie_id
    )
    result = await db.execute(query)
    return result.rowcount > 0


async def get_watchlist(
    db: AsyncSession, user_id: int, limit: int = 50, offset: int = 0
) -> tuple[list[dict], int]:
    """Get user's watchlist."""
    # Get total count
    count_query = select(func.count(UserWatchlist.id)).where(
        UserWatchlist.user_id == user_id
    )
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    # Get paginated results
    query = (
        select(UserWatchlist)
        .where(UserWatchlist.user_id == user_id)
        .order_by(UserWatchlist.added_at.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(query)
    items = result.scalars().all()

    return [
        {
            "id": item.id,
            "movie_id": item.movie_id,
            "added_at": item.added_at.isoformat() if item.added_at else None,
        }
        for item in items
    ], total


async def is_in_watchlist(db: AsyncSession, user_id: int, movie_id: str) -> bool:
    """Check if a movie is in user's watchlist."""
    query = select(UserWatchlist.id).where(
        UserWatchlist.user_id == user_id, UserWatchlist.movie_id == movie_id
    )
    result = await db.execute(query)
    return result.scalar_one_or_none() is not None


async def get_watchlist_ids(db: AsyncSession, user_id: int) -> list[str]:
    """Get list of all watchlist movie IDs for a user (for bulk UI state)."""
    query = select(UserWatchlist.movie_id).where(UserWatchlist.user_id == user_id)
    result = await db.execute(query)
    return [row[0] for row in result]


async def get_watchlist_count(db: AsyncSession, user_id: int) -> int:
    """Get count of watchlist items for a user."""
    query = select(func.count(UserWatchlist.id)).where(
        UserWatchlist.user_id == user_id
    )
    result = await db.execute(query)
    return result.scalar() or 0
