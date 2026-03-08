"""Personalized recommendation zones service."""
from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Iterable

from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession

from api.cache.service import cache_service
from api.config import CACHE_TTL_HOME_RECOMMENDATIONS
from api.db.models import (
    Movie as MovieModel,
    MovieEmbedding,
    MovieGenre,
    Genre,
    UserFavorite,
    UserRecommendationFeedback,
    UserRating,
)
from api.models.recommendation_zones import (
    RecommendationZone,
    RecommendationZoneItem,
    RecommendationZoneSeedMovie,
    RecommendationZoneSeedGenres,
    RecommendationZonesResponse,
)
from api.services.movie_service import _model_to_movie


FAVORITE_SEED_LIMIT = 1
RATING_SEED_THRESHOLD = 8
DEFAULT_LIMIT = 8
HIDDEN_GEM_MIN_RATING = 6.5
HIDDEN_GEM_POPULARITY_PERCENTILE = 0.4


async def get_home_recommendations(
    db: AsyncSession,
    user_id: int,
    limit_per_zone: int = DEFAULT_LIMIT,
    seed_movie_id: str | None = None,
) -> RecommendationZonesResponse:
    cache_key = f"home_recs:{user_id}:{limit_per_zone}:{seed_movie_id or 'auto'}"
    cached = await cache_service.get(cache_key)
    if cached is not None:
        return RecommendationZonesResponse(**cached)

    used_ids: set[str] = set()
    downvoted_ids = await _get_downvoted_ids(db, user_id)
    used_ids.update(downvoted_ids)

    base_exclude_ids = set(used_ids)
    because_zone, hidden_zone = await asyncio.gather(
        get_zone_because_you_liked(
            db,
            user_id=user_id,
            limit=limit_per_zone,
            exclude_ids=set(base_exclude_ids),
            seed_movie_id=seed_movie_id,
        ),
        get_zone_hidden_gems(
            db,
            user_id=user_id,
            limit=limit_per_zone,
            exclude_ids=set(base_exclude_ids),
        ),
    )

    because_zone_ids = {item.id for item in because_zone.items}
    filtered_hidden_items = [
        item for item in hidden_zone.items if item.id not in because_zone_ids
    ]
    if len(filtered_hidden_items) < limit_per_zone:
        top_up_zone = await get_zone_hidden_gems(
            db,
            user_id=user_id,
            limit=limit_per_zone,
            exclude_ids=base_exclude_ids | because_zone_ids,
        )
        seen_ids = {item.id for item in filtered_hidden_items}
        for item in top_up_zone.items:
            if item.id in seen_ids:
                continue
            filtered_hidden_items.append(item)
            seen_ids.add(item.id)
            if len(filtered_hidden_items) >= limit_per_zone:
                break

    hidden_zone = hidden_zone.model_copy(
        update={"items": filtered_hidden_items[:limit_per_zone]}
    )

    response = RecommendationZonesResponse(
        zones=[because_zone, hidden_zone],
        generated_at=datetime.utcnow(),
    )

    await cache_service.set(
        cache_key, response.model_dump(), CACHE_TTL_HOME_RECOMMENDATIONS
    )
    return response


async def get_zone_because_you_liked(
    db: AsyncSession,
    user_id: int,
    limit: int,
    exclude_ids: set[str] | None = None,
    seed_movie_id: str | None = None,
) -> RecommendationZone:
    exclude_ids = exclude_ids or set()

    seed = await _get_seed_movie(db, user_id, exclude_ids, seed_movie_id)
    if seed is None:
        items = await _get_popular_movies(db, limit, exclude_ids)
        return RecommendationZone(
            zone_id="because_you_liked",
            zone_title="Because You Liked",
            seed=None,
            items=items,
            fallback=True,
            reason="cold_start",
        )

    seed_id, seed_title = seed

    seed_embedding = await db.execute(
        select(MovieEmbedding.embedding).where(MovieEmbedding.movie_id == seed_id)
    )
    seed_vector = seed_embedding.scalar_one_or_none()
    if seed_vector is None:
        items = await _get_popular_movies(db, limit, exclude_ids)
        return RecommendationZone(
            zone_id="because_you_liked",
            zone_title="Because You Liked",
            seed=RecommendationZoneSeedMovie(type="movie", id=seed_id, title=seed_title),
            items=items,
            fallback=True,
            reason="no_embeddings",
        )

    raw_rows = await db.execute(
        text(
            """
            SELECT movie_id,
                   (embedding <=> (SELECT embedding FROM movie_embeddings WHERE movie_id = :seed_id)) AS distance
            FROM movie_embeddings
            WHERE movie_id != :seed_id
            ORDER BY distance ASC
            LIMIT :limit
            """
        ),
        {"seed_id": seed_id, "limit": limit + len(exclude_ids) + 5},
    )
    rows = raw_rows.fetchall()

    ordered_ids: list[str] = []
    scores: dict[str, float] = {}
    for row in rows:
        movie_id = row[0]
        if movie_id in exclude_ids:
            continue
        if movie_id in ordered_ids:
            continue
        distance = float(row[1]) if row[1] is not None else 1.0
        score = max(0.0, 1.0 - distance)
        ordered_ids.append(movie_id)
        scores[movie_id] = score
        if len(ordered_ids) >= limit:
            break

    items = await _fetch_zone_items(
        db,
        ordered_ids,
        reasons=[
            f"Similar themes to {seed_title}",
            "High similarity in description embeddings",
        ],
        scores=scores,
    )

    return RecommendationZone(
        zone_id="because_you_liked",
        zone_title="Because You Liked",
        seed=RecommendationZoneSeedMovie(type="movie", id=seed_id, title=seed_title),
        items=items,
        fallback=False,
        reason=None,
    )


async def get_zone_hidden_gems(
    db: AsyncSession,
    user_id: int,
    limit: int,
    exclude_ids: set[str] | None = None,
) -> RecommendationZone:
    exclude_ids = exclude_ids or set()

    top_genres = await _get_user_top_genres(db, user_id)
    popularity_threshold = await _get_popularity_threshold(db)

    if not top_genres:
        items = await _get_hidden_gems(
            db,
            limit=limit,
            popularity_threshold=popularity_threshold,
            exclude_ids=exclude_ids,
        )
        return RecommendationZone(
            zone_id="hidden_gems",
            zone_title="Hidden Gems",
            seed=None,
            items=items,
            fallback=True,
            reason="no_genres",
        )

    items = await _get_hidden_gems(
        db,
        limit=limit,
        popularity_threshold=popularity_threshold,
        exclude_ids=exclude_ids,
        genres=top_genres,
    )

    return RecommendationZone(
        zone_id="hidden_gems",
        zone_title="Hidden Gems",
        seed=RecommendationZoneSeedGenres(type="genres", values=top_genres),
        items=items,
        fallback=False,
        reason=None,
    )


async def _get_seed_movie(
    db: AsyncSession,
    user_id: int,
    exclude_ids: set[str] | None = None,
    seed_movie_id: str | None = None,
) -> tuple[str, str] | None:
    exclude_ids = exclude_ids or set()
    if seed_movie_id and seed_movie_id not in exclude_ids:
        if await _is_allowed_seed_movie(db, user_id, seed_movie_id):
            title = await _get_movie_title(db, seed_movie_id)
            if title:
                return seed_movie_id, title
    rating_query = (
        select(UserRating.movie_id)
        .where(
            UserRating.user_id == user_id,
            UserRating.rating >= RATING_SEED_THRESHOLD,
        )
        .order_by(UserRating.updated_at.desc())
        .limit(FAVORITE_SEED_LIMIT)
    )
    rating_result = await db.execute(rating_query)
    rated_movie_id = rating_result.scalar_one_or_none()

    if rated_movie_id and rated_movie_id not in exclude_ids:
        title = await _get_movie_title(db, rated_movie_id)
        if title:
            return rated_movie_id, title

    favorite_query = (
        select(UserFavorite.movie_id)
        .where(UserFavorite.user_id == user_id)
        .order_by(UserFavorite.added_at.desc())
        .limit(FAVORITE_SEED_LIMIT)
    )
    favorite_result = await db.execute(favorite_query)
    favorite_movie_id = favorite_result.scalar_one_or_none()

    if favorite_movie_id and favorite_movie_id not in exclude_ids:
        title = await _get_movie_title(db, favorite_movie_id)
        if title:
            return favorite_movie_id, title

    return None


async def _is_allowed_seed_movie(
    db: AsyncSession, user_id: int, movie_id: str
) -> bool:
    rated = await db.execute(
        select(UserRating.movie_id).where(
            UserRating.user_id == user_id,
            UserRating.movie_id == movie_id,
        )
    )
    if rated.scalar_one_or_none():
        return True
    favorited = await db.execute(
        select(UserFavorite.movie_id).where(
            UserFavorite.user_id == user_id,
            UserFavorite.movie_id == movie_id,
        )
    )
    return favorited.scalar_one_or_none() is not None


async def _get_movie_title(db: AsyncSession, movie_id: str) -> str | None:
    result = await db.execute(
        select(MovieModel.title).where(MovieModel.id == movie_id)
    )
    return result.scalar_one_or_none()


async def _fetch_zone_items(
    db: AsyncSession,
    movie_ids: Iterable[str],
    reasons: list[str],
    scores: dict[str, float] | None = None,
) -> list[RecommendationZoneItem]:
    movie_ids = list(movie_ids)
    if not movie_ids:
        return []

    movies_result = await db.execute(
        select(MovieModel).where(MovieModel.id.in_(movie_ids))
    )
    movies = movies_result.scalars().unique().all()

    genres_by_movie = await _get_genres_by_movie(db, movie_ids)
    movie_map = {movie.id: movie for movie in movies}

    items: list[RecommendationZoneItem] = []
    for movie_id in movie_ids:
        movie = movie_map.get(movie_id)
        if not movie:
            continue
        base = _model_to_movie(movie, genres_by_movie.get(movie.id, []))
        items.append(
            RecommendationZoneItem(
                **base.model_dump(),
                reasons=reasons,
                score=scores.get(movie_id) if scores else None,
            )
        )

    return items


async def _get_genres_by_movie(db: AsyncSession, movie_ids: Iterable[str]) -> dict[str, list[str]]:
    movie_ids = list(movie_ids)
    if not movie_ids:
        return {}

    genres_result = await db.execute(
        select(MovieGenre.movie_id, Genre.name)
        .join(Genre, Genre.id == MovieGenre.genre_id)
        .where(MovieGenre.movie_id.in_(movie_ids))
    )
    genres_by_movie: dict[str, list[str]] = {}
    for movie_id, genre_name in genres_result:
        genres_by_movie.setdefault(movie_id, []).append(genre_name)

    return genres_by_movie


async def _get_popular_movies(
    db: AsyncSession,
    limit: int,
    exclude_ids: set[str],
) -> list[RecommendationZoneItem]:
    query = select(MovieModel)
    if exclude_ids:
        query = query.where(~MovieModel.id.in_(exclude_ids))
    query = query.order_by(MovieModel.popularity.desc().nullslast()).limit(limit)
    result = await db.execute(query)
    movies = result.scalars().unique().all()

    genres_by_movie = await _get_genres_by_movie(db, [m.id for m in movies])
    return [
        RecommendationZoneItem(
            **_model_to_movie(movie, genres_by_movie.get(movie.id, [])).model_dump(),
            reasons=["Popular with viewers"],
            score=None,
        )
        for movie in movies
    ]


async def _get_downvoted_ids(db: AsyncSession, user_id: int) -> set[str]:
    result = await db.execute(
        select(UserRecommendationFeedback.movie_id).where(
            UserRecommendationFeedback.user_id == user_id,
            UserRecommendationFeedback.feedback_type == "downvote",
        )
    )
    return set(result.scalars().all())


async def _get_user_top_genres(db: AsyncSession, user_id: int) -> list[str]:
    favorite_ids = select(UserFavorite.movie_id.label("movie_id")).where(
        UserFavorite.user_id == user_id
    )
    rated_ids = select(UserRating.movie_id.label("movie_id")).where(
        UserRating.user_id == user_id
    )
    combined_ids = favorite_ids.union(rated_ids).subquery()

    result = await db.execute(
        select(Genre.name, func.count(Genre.name).label("count"))
        .join(MovieGenre, MovieGenre.genre_id == Genre.id)
        .where(MovieGenre.movie_id.in_(select(combined_ids.c.movie_id)))
        .group_by(Genre.name)
        .order_by(func.count(Genre.name).desc())
        .limit(3)
    )
    return [row[0] for row in result]


async def _get_popularity_threshold(db: AsyncSession) -> float:
    result = await db.execute(
        select(func.percentile_cont(HIDDEN_GEM_POPULARITY_PERCENTILE).within_group(MovieModel.popularity))
        .where(MovieModel.popularity.isnot(None))
    )
    threshold = result.scalar_one_or_none()
    if threshold is None:
        return 10.0
    return float(threshold)


async def _get_hidden_gems(
    db: AsyncSession,
    limit: int,
    popularity_threshold: float,
    exclude_ids: set[str],
    genres: list[str] | None = None,
) -> list[RecommendationZoneItem]:
    query = (
        select(MovieModel)
        .join(MovieGenre, MovieGenre.movie_id == MovieModel.id)
        .join(Genre, Genre.id == MovieGenre.genre_id)
        .where(MovieModel.popularity.isnot(None))
        .where(MovieModel.popularity <= popularity_threshold)
        .where(MovieModel.vote_average.isnot(None))
        .where(MovieModel.vote_average >= HIDDEN_GEM_MIN_RATING)
    )

    if genres:
        query = query.where(Genre.name.in_(genres))

    if exclude_ids:
        query = query.where(~MovieModel.id.in_(exclude_ids))

    query = (
        query.order_by(MovieModel.vote_average.desc().nullslast(), MovieModel.popularity.asc())
        .limit(limit)
    )

    result = await db.execute(query)
    movies = result.scalars().unique().all()

    genres_by_movie = await _get_genres_by_movie(db, [m.id for m in movies])

    items: list[RecommendationZoneItem] = []
    for movie in movies:
        movie_genres = genres_by_movie.get(movie.id, [])
        reason_genre = movie_genres[0] if movie_genres else "your favorites"
        items.append(
            RecommendationZoneItem(
                **_model_to_movie(movie, movie_genres).model_dump(),
                reasons=[
                    f"Hidden gem in your favorite genre: {reason_genre}",
                    "Low popularity, strong ratings",
                ],
                score=None,
            )
        )

    return items
