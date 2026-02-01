"""Rating service using async PostgreSQL."""
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import UserRating


async def upsert_rating(
    db: AsyncSession, user_id: int, movie_id: str, rating: int
) -> dict | None:
    """Add or update a movie rating."""
    # Check if rating already exists
    query = select(UserRating).where(
        UserRating.user_id == user_id, UserRating.movie_id == movie_id
    )
    result = await db.execute(query)
    existing = result.scalar_one_or_none()

    if existing:
        # Update existing rating
        existing.rating = rating
        await db.flush()
        await db.refresh(existing)
        rating_obj = existing
    else:
        # Add new rating
        rating_obj = UserRating(user_id=user_id, movie_id=movie_id, rating=rating)
        db.add(rating_obj)
        await db.flush()
        await db.refresh(rating_obj)

    return {
        "id": rating_obj.id,
        "movie_id": rating_obj.movie_id,
        "rating": rating_obj.rating,
        "created_at": rating_obj.created_at.isoformat() if rating_obj.created_at else None,
        "updated_at": rating_obj.updated_at.isoformat() if rating_obj.updated_at else None,
    }


async def delete_rating(db: AsyncSession, user_id: int, movie_id: str) -> bool:
    """Remove a rating."""
    query = delete(UserRating).where(
        UserRating.user_id == user_id, UserRating.movie_id == movie_id
    )
    result = await db.execute(query)
    return result.rowcount > 0


async def get_user_ratings(
    db: AsyncSession, user_id: int, limit: int = 50, offset: int = 0
) -> tuple[list[dict], int]:
    """Get all ratings for a user."""
    # Get total count
    count_query = select(func.count(UserRating.id)).where(UserRating.user_id == user_id)
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    # Get paginated results
    query = (
        select(UserRating)
        .where(UserRating.user_id == user_id)
        .order_by(UserRating.updated_at.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(query)
    ratings = result.scalars().all()

    return [
        {
            "id": r.id,
            "movie_id": r.movie_id,
            "rating": r.rating,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "updated_at": r.updated_at.isoformat() if r.updated_at else None,
        }
        for r in ratings
    ], total


async def get_user_rating_for_movie(
    db: AsyncSession, user_id: int, movie_id: str
) -> dict | None:
    """Get user's rating for a specific movie."""
    query = select(UserRating).where(
        UserRating.user_id == user_id, UserRating.movie_id == movie_id
    )
    result = await db.execute(query)
    rating = result.scalar_one_or_none()

    if rating:
        return {
            "id": rating.id,
            "movie_id": rating.movie_id,
            "rating": rating.rating,
            "created_at": rating.created_at.isoformat() if rating.created_at else None,
            "updated_at": rating.updated_at.isoformat() if rating.updated_at else None,
        }
    return None


async def get_movie_rating_stats(db: AsyncSession, movie_id: str) -> dict:
    """Get aggregate rating stats for a movie."""
    query = select(
        func.avg(UserRating.rating), func.count(UserRating.id)
    ).where(UserRating.movie_id == movie_id)
    result = await db.execute(query)
    row = result.one()

    return {
        "avg_rating": round(float(row[0]), 1) if row[0] else None,
        "rating_count": row[1] or 0,
    }


async def get_rating_ids(db: AsyncSession, user_id: int) -> dict[str, int]:
    """Get dict of movie_id -> rating for a user (for bulk UI state)."""
    query = select(UserRating.movie_id, UserRating.rating).where(
        UserRating.user_id == user_id
    )
    result = await db.execute(query)
    return {row[0]: row[1] for row in result}
