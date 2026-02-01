"""Authentication API endpoints."""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.connection import get_db
from api.models.auth import (
    UserCreate,
    UserLogin,
    UserResponse,
    Token,
    TokenData,
    PasswordResetRequest,
    PasswordResetConfirm,
)
from api.services.auth_service import (
    create_user,
    authenticate_user,
    create_access_token,
    get_user_by_id,
    create_password_reset_token,
    validate_reset_token,
    reset_password,
)
from api.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user."""
    try:
        user = await create_user(
            db,
            username=user_data.username,
            email=user_data.email,
            password=user_data.password,
        )
        return user
    except IntegrityError as e:
        error_msg = str(e).lower()
        if "username" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Username already exists"
            )
        elif "email" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Email already exists"
            )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="User already exists"
        )


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin, db: AsyncSession = Depends(get_db)):
    """Authenticate user and return JWT token."""
    user = await authenticate_user(
        db,
        username_or_email=credentials.username_or_email,
        password=credentials.password,
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username/email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        user_id=user["id"],
        username=user["username"],
        email=user["email"],
    )

    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current authenticated user."""
    user = await get_user_by_id(db, current_user.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    return UserResponse(
        id=user["id"],
        username=user["username"],
        email=user["email"],
        created_at=user["created_at"],
    )


@router.post("/forgot-password")
async def forgot_password(request: PasswordResetRequest, db: AsyncSession = Depends(get_db)):
    """Request a password reset link.

    Always returns success to prevent email enumeration.
    """
    token = await create_password_reset_token(db, request.email)

    if token:
        # Print reset link to server console
        reset_url = f"http://localhost:5173/reset-password?token={token}"
        print("\n" + "=" * 60)
        print("PASSWORD RESET LINK")
        print("=" * 60)
        print(f"Email: {request.email}")
        print(f"Reset URL: {reset_url}")
        print("=" * 60 + "\n")

    return {
        "message": "If an account exists with this email, a reset link has been generated."
    }


@router.post("/reset-password")
async def reset_password_endpoint(
    request: PasswordResetConfirm, db: AsyncSession = Depends(get_db)
):
    """Reset password using a valid token."""
    # First validate the token
    token_data = await validate_reset_token(db, request.token)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )

    # Reset the password
    success = await reset_password(db, request.token, request.new_password)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to reset password"
        )

    return {"message": "Password has been reset successfully."}
