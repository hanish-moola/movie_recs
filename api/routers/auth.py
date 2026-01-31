"""Authentication API endpoints"""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlite3 import IntegrityError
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
def signup(user_data: UserCreate):
    """Register a new user"""
    try:
        user = create_user(
            username=user_data.username,
            email=user_data.email,
            password=user_data.password,
        )
        return user
    except IntegrityError as e:
        error_msg = str(e).lower()
        if "username" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already exists"
            )
        elif "email" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already exists"
            )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists"
        )


@router.post("/login", response_model=Token)
def login(credentials: UserLogin):
    """Authenticate user and return JWT token"""
    user = authenticate_user(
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
        user_id=user['id'],
        username=user['username'],
        email=user['email'],
    )

    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: TokenData = Depends(get_current_user)):
    """Get current authenticated user"""
    user = get_user_by_id(current_user.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return UserResponse(
        id=user['id'],
        username=user['username'],
        email=user['email'],
        created_at=user['created_at'],
    )


@router.post("/forgot-password")
def forgot_password(request: PasswordResetRequest):
    """Request a password reset link.
    Always returns success to prevent email enumeration.
    """
    token = create_password_reset_token(request.email)

    if token:
        # Print reset link to server console
        reset_url = f"http://localhost:5173/reset-password?token={token}"
        print("\n" + "=" * 60)
        print("PASSWORD RESET LINK")
        print("=" * 60)
        print(f"Email: {request.email}")
        print(f"Reset URL: {reset_url}")
        print("=" * 60 + "\n")

    return {"message": "If an account exists with this email, a reset link has been generated."}


@router.post("/reset-password")
def reset_password_endpoint(request: PasswordResetConfirm):
    """Reset password using a valid token."""
    # First validate the token
    token_data = validate_reset_token(request.token)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )

    # Reset the password
    success = reset_password(request.token, request.new_password)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to reset password"
        )

    return {"message": "Password has been reset successfully."}
