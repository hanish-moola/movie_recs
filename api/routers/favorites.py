"""Favorites API endpoints - all protected."""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.connection import get_db
from api.models.favorite import (
    FavoriteCreate,
    FavoriteResponse,
    FavoriteWithMovie,
    FavoriteListResponse,
)
from api.models.auth import TokenData
from api.dependencies import get_current_user
from api.services.favorite_service import (
    add_favorite,
    remove_favorite,
    get_favorites,
    is_favorite,
    get_favorite_count,
    get_favorite_ids,
)

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("", response_model=FavoriteListResponse)
async def list_favorites(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current user's favorites with movie details."""
    favorites = await get_favorites(db, current_user.user_id)
    return FavoriteListResponse(
        items=[
            FavoriteWithMovie(
                id=f["id"],
                movie_id=f["movie_id"],
                movie_title=f["movie_title"],
                added_at=f["added_at"],
                movie=f["movie"],
            )
            for f in favorites
        ],
        total=len(favorites),
    )


@router.post("", response_model=FavoriteResponse, status_code=status.HTTP_201_CREATED)
async def create_favorite(
    data: FavoriteCreate,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a movie to favorites."""
    favorite = await add_favorite(
        db,
        user_id=current_user.user_id,
        movie_id=data.movie_id,
    )

    if not favorite:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Movie already in favorites"
        )

    return FavoriteResponse(
        id=favorite["id"],
        movie_id=favorite["movie_id"],
        movie_title=data.movie_title or "Unknown",
        added_at=favorite["added_at"],
    )


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_favorite(
    movie_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove a movie from favorites."""
    removed = await remove_favorite(db, current_user.user_id, movie_id)
    if not removed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Favorite not found"
        )


@router.get("/ids", response_model=list[str])
async def list_favorite_ids(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get list of all favorited movie IDs for bulk UI state."""
    return await get_favorite_ids(db, current_user.user_id)


@router.get("/check/{movie_id}", response_model=bool)
async def check_favorite(
    movie_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Check if a movie is in favorites."""
    return await is_favorite(db, current_user.user_id, movie_id)


@router.get("/count", response_model=int)
async def favorites_count(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get count of favorites."""
    return await get_favorite_count(db, current_user.user_id)
