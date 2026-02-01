"""Watchlist API endpoints - all protected."""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.connection import get_db
from api.models.watchlist import (
    WatchlistCreate,
    WatchlistItemResponse,
    WatchlistListResponse,
)
from api.models.auth import TokenData
from api.dependencies import get_current_user
from api.services.watchlist_service import (
    add_to_watchlist,
    remove_from_watchlist,
    get_watchlist,
    is_in_watchlist,
    get_watchlist_ids,
    get_watchlist_count,
)

router = APIRouter(prefix="/watchlist", tags=["watchlist"])


@router.get("", response_model=WatchlistListResponse)
async def list_watchlist(
    limit: int = 50,
    offset: int = 0,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current user's watchlist."""
    items, total = await get_watchlist(db, current_user.user_id, limit, offset)
    return WatchlistListResponse(
        items=[
            WatchlistItemResponse(
                id=item["id"],
                movie_id=item["movie_id"],
                added_at=item["added_at"],
            )
            for item in items
        ],
        total=total,
    )


@router.post("", response_model=WatchlistItemResponse, status_code=status.HTTP_201_CREATED)
async def add_watchlist_item(
    data: WatchlistCreate,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a movie to watchlist."""
    item = await add_to_watchlist(
        db,
        user_id=current_user.user_id,
        movie_id=data.movie_id,
    )

    if not item:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Movie already in watchlist"
        )

    return WatchlistItemResponse(
        id=item["id"],
        movie_id=item["movie_id"],
        added_at=item["added_at"],
    )


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_watchlist_item(
    movie_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove a movie from watchlist."""
    removed = await remove_from_watchlist(db, current_user.user_id, movie_id)
    if not removed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Movie not in watchlist"
        )


@router.get("/ids", response_model=list[str])
async def list_watchlist_ids(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get list of all watchlist movie IDs for bulk UI state."""
    return await get_watchlist_ids(db, current_user.user_id)


@router.get("/check/{movie_id}", response_model=bool)
async def check_watchlist(
    movie_id: str,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Check if a movie is in watchlist."""
    return await is_in_watchlist(db, current_user.user_id, movie_id)


@router.get("/count", response_model=int)
async def watchlist_count(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get count of watchlist items."""
    return await get_watchlist_count(db, current_user.user_id)
