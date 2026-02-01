"""Movies API endpoints."""
from fastapi import APIRouter, Query, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.connection import get_db
from api.models.movie import Movie, MovieDetail, MovieFilters, MovieListResponse, Language
from api.models.auth import TokenData
from api.dependencies import get_current_user_optional
from api.services.movie_service import (
    search_movies,
    get_movie_by_id,
    get_recommendations,
    get_unique_genres,
    get_unique_languages,
)

router = APIRouter(prefix="/movies", tags=["movies"])


@router.get("", response_model=MovieListResponse)
async def list_movies(
    query: str | None = Query(None, description="Search query"),
    genre: str | None = Query(None, description="Filter by genre"),
    minYear: int | None = Query(None, description="Minimum release year"),
    maxYear: int | None = Query(None, description="Maximum release year"),
    minRating: float | None = Query(None, description="Minimum rating"),
    language: str | None = Query(None, description="Filter by language code"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    limit: int = Query(20, ge=1, le=100, description="Results per page"),
    db: AsyncSession = Depends(get_db),
):
    """List movies with optional filters and pagination."""
    filters = MovieFilters(
        query=query,
        genre=genre,
        minYear=minYear,
        maxYear=maxYear,
        minRating=minRating,
        language=language,
    )
    movies, total = await search_movies(db, filters, limit=limit, offset=offset)
    return MovieListResponse(items=movies, total=total)


@router.get("/genres", response_model=list[str])
async def list_genres(db: AsyncSession = Depends(get_db)):
    """Get all unique genres."""
    return await get_unique_genres(db)


@router.get("/languages", response_model=list[Language])
async def list_languages(db: AsyncSession = Depends(get_db)):
    """Get all unique languages with code and display name."""
    return await get_unique_languages(db)


@router.get("/{movie_id}", response_model=MovieDetail)
async def get_movie(
    movie_id: str,
    current_user: TokenData | None = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db),
):
    """Get movie details by ID with user-specific data and aggregate stats."""
    user_id = current_user.user_id if current_user else None
    movie = await get_movie_by_id(db, movie_id, user_id=user_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie


@router.get("/{movie_id}/recommendations", response_model=list[Movie])
async def get_movie_recommendations(
    movie_id: str,
    limit: int = Query(6, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    """Get movie recommendations."""
    movie = await get_movie_by_id(db, movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return await get_recommendations(db, movie_id, limit=limit)
