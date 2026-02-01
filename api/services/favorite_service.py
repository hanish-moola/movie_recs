"""Favorites service using async PostgreSQL."""
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import UserFavorite, Movie as MovieModel, Genre, MovieGenre
from api.services.movie_service import _model_to_movie
from api.cache import cache_service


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

    # Invalidate user stats cache
    await cache_service.invalidate_user_stats(user_id)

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

    # Invalidate user stats cache
    await cache_service.invalidate_user_stats(user_id)

    return result.rowcount > 0


async def _batch_get_movies(db: AsyncSession, movie_ids: list[str]) -> dict[str, dict]:
    """Batch fetch movies by IDs - returns dict mapping movie_id to movie data.

    This avoids N+1 queries by fetching all movies in a single query.
    """
    if not movie_ids:
        return {}

    # Fetch all movies in one query
    movies_query = select(MovieModel).where(MovieModel.id.in_(movie_ids))
    result = await db.execute(movies_query)
    movies = result.scalars().all()

    # Fetch genres for all movies in one query
    genres_query = (
        select(MovieGenre.movie_id, Genre.name)
        .join(Genre, Genre.id == MovieGenre.genre_id)
        .where(MovieGenre.movie_id.in_(movie_ids))
    )
    genres_result = await db.execute(genres_query)
    genres_by_movie: dict[str, list[str]] = {}
    for mid, gname in genres_result:
        if mid not in genres_by_movie:
            genres_by_movie[mid] = []
        genres_by_movie[mid].append(gname)

    # Build response dict
    movies_dict = {}
    for movie in movies:
        genres = genres_by_movie.get(movie.id, [])
        movies_dict[movie.id] = _model_to_movie(movie, genres)

    return movies_dict


async def get_favorites(db: AsyncSession, user_id: int) -> list[dict]:
    """Get all favorites for a user with movie details.

    Uses batch loading to avoid N+1 query problem.
    """
    # Get all favorites
    query = (
        select(UserFavorite)
        .where(UserFavorite.user_id == user_id)
        .order_by(UserFavorite.added_at.desc())
    )
    result = await db.execute(query)
    favorites = result.scalars().all()

    if not favorites:
        return []

    # Batch load all movies (2 queries total instead of N+1)
    movie_ids = [fav.movie_id for fav in favorites]
    movies_dict = await _batch_get_movies(db, movie_ids)

    # Build response
    favorites_list = []
    for fav in favorites:
        movie = movies_dict.get(fav.movie_id)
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
