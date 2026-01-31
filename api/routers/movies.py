"""Movies API endpoints"""
from fastapi import APIRouter, Query, HTTPException, Depends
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
from api.services.rating_service import get_user_rating_for_movie, get_movie_rating_stats
from api.services.watchlist_service import is_in_watchlist
from api.services.comment_service import get_comment_count

router = APIRouter(prefix="/movies", tags=["movies"])


@router.get("", response_model=MovieListResponse)
def list_movies(
    query: str | None = Query(None, description="Search query"),
    genre: str | None = Query(None, description="Filter by genre"),
    minYear: int | None = Query(None, description="Minimum release year"),
    maxYear: int | None = Query(None, description="Maximum release year"),
    minRating: float | None = Query(None, description="Minimum rating"),
    language: str | None = Query(None, description="Filter by language code"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    limit: int = Query(20, ge=1, le=100, description="Results per page"),
):
    """List movies with optional filters and pagination"""
    filters = MovieFilters(
        query=query,
        genre=genre,
        minYear=minYear,
        maxYear=maxYear,
        minRating=minRating,
        language=language,
    )
    movies, total = search_movies(filters, limit=limit, offset=offset)
    return MovieListResponse(items=movies, total=total)


@router.get("/genres", response_model=list[str])
def list_genres():
    """Get all unique genres"""
    return get_unique_genres()


@router.get("/languages", response_model=list[Language])
def list_languages():
    """Get all unique languages with code and display name"""
    return get_unique_languages()


@router.get("/{movie_id}", response_model=MovieDetail)
def get_movie(
    movie_id: str,
    current_user: TokenData | None = Depends(get_current_user_optional),
):
    """Get movie details by ID with user-specific data and aggregate stats"""
    movie = get_movie_by_id(movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    # Get aggregate stats (always included)
    rating_stats = get_movie_rating_stats(movie_id)
    movie.avg_rating = rating_stats['avg_rating']
    movie.rating_count = rating_stats['rating_count']
    movie.comment_count = get_comment_count(movie_id)

    # Get user-specific data if authenticated
    if current_user:
        user_rating = get_user_rating_for_movie(current_user.user_id, movie_id)
        movie.user_rating = user_rating['rating'] if user_rating else None
        movie.in_watchlist = is_in_watchlist(current_user.user_id, movie_id)

    return movie


@router.get("/{movie_id}/recommendations", response_model=list[Movie])
def get_movie_recommendations(movie_id: str, limit: int = Query(6, ge=1, le=20)):
    """Get movie recommendations"""
    movie = get_movie_by_id(movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return get_recommendations(movie_id, limit=limit)
