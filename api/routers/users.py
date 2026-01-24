"""User profile API endpoints"""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlite3 import IntegrityError
from api.models.user import EmailUpdate, PasswordUpdate, DeleteAccount, UserStats
from api.models.auth import TokenData, UserResponse
from api.dependencies import get_current_user
from api.services.user_service import (
    update_email,
    update_password,
    delete_account,
    get_user_stats,
)
from api.services.auth_service import get_user_by_id

router = APIRouter(prefix="/users", tags=["users"])


@router.put("/me/email", response_model=UserResponse)
def change_email(
    data: EmailUpdate,
    current_user: TokenData = Depends(get_current_user),
):
    """Update current user's email"""
    try:
        success = update_email(current_user.user_id, data.new_email, data.password)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid password or update failed"
            )

        user = get_user_by_id(current_user.user_id)
        return UserResponse(
            id=user['id'],
            username=user['username'],
            email=user['email'],
            created_at=user['created_at'],
        )
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already in use"
        )


@router.put("/me/password")
def change_password(
    data: PasswordUpdate,
    current_user: TokenData = Depends(get_current_user),
):
    """Update current user's password"""
    success = update_password(
        current_user.user_id,
        data.current_password,
        data.new_password,
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid current password"
        )
    return {"message": "Password updated successfully"}


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def remove_account(
    data: DeleteAccount,
    current_user: TokenData = Depends(get_current_user),
):
    """Delete current user's account"""
    success = delete_account(current_user.user_id, data.password)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid password"
        )


@router.get("/me/stats", response_model=UserStats)
def get_stats(current_user: TokenData = Depends(get_current_user)):
    """Get user's favorites statistics"""
    return get_user_stats(current_user.user_id)
