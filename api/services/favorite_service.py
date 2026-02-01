"""Favorites service using async PostgreSQL."""
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import UserFavorite, Movie as MovieModel, Genre, MovieGenre
from api.services.movie_service import get_movie_by_id, _model_to_movie


async def add_favorite(db: AsyncSession, user_id: int, movie_id: str) -> dict | None:
    """Add a movie to user's favorites."""
    # Check if already favorited
    query = select(UserFavorite).where(
        UserFavorite.user_id == user_id, UserFavorite.movie_id == movie_id
    )
    result = await db.execute(query)
    if result.scalar_one_or_none():
        return None  # Already favorited

    # Add favorite
    favorite = UserFavorite(user_id=user_id, movie_id=movie_id)
    db.add(favorite)
    await db.flush()
    await db.refresh(favorite)

    return {
        "id": favorite.id,
        "movie_id": favorite.movie_id,
        "added_at": favorite.added_at.isoformat() if favorite.added_at else None,
    }


async def remove_favorite(db: AsyncSession, user_id: int, movie_id: str) -> bool:
    """Remove a movie from user's favorites."""
    query = delete(UserFavorite).where(
        UserFavorite.user_id == user_id, UserFavorite.movie_id == movie_id
    )
    result = await db.execute(query)
    return result.rowcount > 0


async def get_favorites(db: AsyncSession, user_id: int) -> list[dict]:
    """Get all favorites for a user with movie details."""
    # Get all favorites
    query = (
        select(UserFavorite)
        .where(UserFavorite.user_id == user_id)
        .order_by(UserFavorite.added_at.desc())
    )
    result = await db.execute(query)
    favorites = result.scalars().all()

    # Get movie details for each favorite
    favorites_list = []
    for fav in favorites:
        movie = await get_movie_by_id(db, fav.movie_id)
        favorites_list.append({
            "id": fav.id,
            "movie_id": fav.movie_id,
            "movie_title": movie.title if movie else "Unknown",
            "added_at": fav.added_at.isoformat() if fav.added_at else None,
            "movie": movie,
        })

    return favorites_list


async def is_favorite(db: AsyncSession, user_id: int, movie_id: str) -> bool:
    """Check if a movie is in user's favorites."""
    query = select(UserFavorite.id).where(
        UserFavorite.user_id == user_id, UserFavorite.movie_id == movie_id
    )
    result = await db.execute(query)
    return result.scalar_one_or_none() is not None


async def get_favorite_count(db: AsyncSession, user_id: int) -> int:
    """Get count of favorites for a user."""
    query = select(func.count(UserFavorite.id)).where(UserFavorite.user_id == user_id)
    result = await db.execute(query)
    return result.scalar() or 0


async def get_favorite_ids(db: AsyncSession, user_id: int) -> list[str]:
    """Get list of all favorited movie IDs for a user."""
    query = select(UserFavorite.movie_id).where(UserFavorite.user_id == user_id)
    result = await db.execute(query)
    return [row[0] for row in result]
