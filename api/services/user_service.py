"""User profile service using async PostgreSQL."""
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import User
from api.services.auth_service import hash_password, verify_password, get_user_by_id
from api.services.favorite_service import get_favorites
from api.cache import cache_service


async def update_email(
    db: AsyncSession, user_id: int, new_email: str, password: str
) -> bool:
    """Update user email after password verification."""
    user_data = await get_user_by_id(db, user_id)
    if not user_data:
        return False

    if not verify_password(password, user_data["password_hash"]):
        return False

    query = select(User).where(User.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    if user:
        user.email = new_email
        await db.flush()
        return True
    return False


async def update_password(
    db: AsyncSession, user_id: int, current_password: str, new_password: str
) -> bool:
    """Update user password after verification."""
    user_data = await get_user_by_id(db, user_id)
    if not user_data:
        return False

    if not verify_password(current_password, user_data["password_hash"]):
        return False

    new_hash = hash_password(new_password)

    query = select(User).where(User.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    if user:
        user.password_hash = new_hash
        await db.flush()
        return True
    return False


async def delete_account(db: AsyncSession, user_id: int, password: str) -> bool:
    """Delete user account after password verification."""
    user_data = await get_user_by_id(db, user_id)
    if not user_data:
        return False

    if not verify_password(password, user_data["password_hash"]):
        return False

    # CASCADE will handle favorites and preferences
    query = delete(User).where(User.id == user_id)
    result = await db.execute(query)
    return result.rowcount > 0


async def get_user_stats(db: AsyncSession, user_id: int) -> dict:
    """Get aggregated stats for user's favorites (cached 5 min)."""
    # Try cache first
    cached = await cache_service.get_user_stats(user_id)
    if cached is not None:
        return cached

    favorites = await get_favorites(db, user_id)

    if not favorites:
        return {
            "total_favorites": 0,
            "genre_counts": {},
            "year_counts": {},
            "average_rating": None,
            "rating_distribution": {"0-2": 0, "2-4": 0, "4-6": 0, "6-8": 0, "8-10": 0},
        }

    genre_counts: dict[str, int] = {}
    year_counts: dict[int, int] = {}
    ratings: list[float] = []
    rating_dist = {"0-2": 0, "2-4": 0, "4-6": 0, "6-8": 0, "8-10": 0}

    for fav in favorites:
        movie = fav.get("movie")
        if not movie:
            continue

        # Genre counts
        for genre in movie.genres:
            genre_counts[genre] = genre_counts.get(genre, 0) + 1

        # Year counts
        if movie.releaseYear:
            year_counts[movie.releaseYear] = year_counts.get(movie.releaseYear, 0) + 1

        # Rating stats
        if movie.rating:
            ratings.append(movie.rating)
            if movie.rating < 2:
                rating_dist["0-2"] += 1
            elif movie.rating < 4:
                rating_dist["2-4"] += 1
            elif movie.rating < 6:
                rating_dist["4-6"] += 1
            elif movie.rating < 8:
                rating_dist["6-8"] += 1
            else:
                rating_dist["8-10"] += 1

    avg_rating = sum(ratings) / len(ratings) if ratings else None

    stats = {
        "total_favorites": len(favorites),
        "genre_counts": dict(
            sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        ),
        "year_counts": dict(sorted(year_counts.items())),
        "average_rating": round(avg_rating, 2) if avg_rating else None,
        "rating_distribution": rating_dist,
    }

    # Cache the result
    await cache_service.set_user_stats(user_id, stats)

    return stats
