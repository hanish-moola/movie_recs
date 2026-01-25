"""Ratings API endpoints - all protected"""
from fastapi import APIRouter, HTTPException, status, Depends
from api.models.rating import RatingCreate, RatingResponse, RatingListResponse
from api.models.auth import TokenData
from api.dependencies import get_current_user
from api.services.rating_service import (
    upsert_rating,
    delete_rating,
    get_user_ratings,
    get_user_rating_for_movie,
    get_rating_ids,
)

router = APIRouter(prefix="/ratings", tags=["ratings"])


@router.post("", response_model=RatingResponse, status_code=status.HTTP_201_CREATED)
def create_or_update_rating(
    data: RatingCreate,
    current_user: TokenData = Depends(get_current_user),
):
    """Add or update a movie rating (upsert behavior)"""
    rating = upsert_rating(
        user_id=current_user.user_id,
        movie_id=data.movie_id,
        rating=data.rating,
    )

    if not rating:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save rating"
        )

    return RatingResponse(
        id=rating['id'],
        movie_id=rating['movie_id'],
        rating=rating['rating'],
        created_at=rating['created_at'],
        updated_at=rating['updated_at'],
    )


@router.get("", response_model=RatingListResponse)
def list_ratings(
    limit: int = 50,
    offset: int = 0,
    current_user: TokenData = Depends(get_current_user),
):
    """Get current user's ratings"""
    items, total = get_user_ratings(current_user.user_id, limit, offset)
    return RatingListResponse(
        items=[
            RatingResponse(
                id=r['id'],
                movie_id=r['movie_id'],
                rating=r['rating'],
                created_at=r['created_at'],
                updated_at=r['updated_at'],
            )
            for r in items
        ],
        total=total,
    )


@router.get("/ids", response_model=dict[str, int])
def list_rating_ids(current_user: TokenData = Depends(get_current_user)):
    """Get dict of movie_id -> rating for bulk UI state"""
    return get_rating_ids(current_user.user_id)


@router.get("/{movie_id}", response_model=RatingResponse)
def get_rating(
    movie_id: str,
    current_user: TokenData = Depends(get_current_user),
):
    """Get user's rating for a specific movie"""
    rating = get_user_rating_for_movie(current_user.user_id, movie_id)
    if not rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rating not found"
        )
    return RatingResponse(
        id=rating['id'],
        movie_id=rating['movie_id'],
        rating=rating['rating'],
        created_at=rating['created_at'],
        updated_at=rating['updated_at'],
    )


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_rating(
    movie_id: str,
    current_user: TokenData = Depends(get_current_user),
):
    """Remove a movie rating"""
    removed = delete_rating(current_user.user_id, movie_id)
    if not removed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rating not found"
        )
