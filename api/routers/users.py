"""User profile API endpoints."""
import asyncio

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.connection import get_db
from api.models.user import (
    EmailUpdate,
    PasswordUpdate,
    DeleteAccount,
    UserStats,
    UserStateResponse,
)
from api.models.auth import TokenData, UserResponse
from api.dependencies import get_current_user
from api.services.favorite_service import get_favorite_ids
from api.services.rating_service import get_rating_ids
from api.services.user_service import (
    update_email,
    update_password,
    delete_account,
    get_user_stats,
)
from api.services.watchlist_service import get_watchlist_ids
from api.services.auth_service import get_user_by_id

router = APIRouter(prefix="/users", tags=["users"])


@router.put("/me/email", response_model=UserResponse)
async def change_email(
    data: EmailUpdate,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user's email."""
    try:
        success = await update_email(db, current_user.user_id, data.new_email, data.password)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid password or update failed",
            )

        user = await get_user_by_id(db, current_user.user_id)
        return UserResponse(
            id=user["id"],
            username=user["username"],
            email=user["email"],
            created_at=user["created_at"],
        )
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email already in use"
        )


@router.put("/me/password")
async def change_password(
    data: PasswordUpdate,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user's password."""
    success = await update_password(
        db,
        current_user.user_id,
        data.current_password,
        data.new_password,
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid current password"
        )
    return {"message": "Password updated successfully"}


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def remove_account(
    data: DeleteAccount,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete current user's account."""
    success = await delete_account(db, current_user.user_id, data.password)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid password"
        )


@router.get("/me/stats", response_model=UserStats)
async def get_stats(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get user's favorites statistics."""
    return await get_user_stats(db, current_user.user_id)


@router.get("/me/state", response_model=UserStateResponse)
async def get_me_state(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get combined favorite/rating/watchlist state for the current user."""
    favorite_ids, ratings, watchlist_ids = await asyncio.gather(
        get_favorite_ids(db, current_user.user_id),
        get_rating_ids(db, current_user.user_id),
        get_watchlist_ids(db, current_user.user_id),
    )
    return UserStateResponse(
        favorite_ids=favorite_ids,
        ratings=ratings,
        watchlist_ids=watchlist_ids,
    )
