"""Authentication API endpoints"""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlite3 import IntegrityError
from api.models.auth import UserCreate, UserLogin, UserResponse, Token
from api.services.auth_service import (
    create_user,
    authenticate_user,
    create_access_token,
    get_user_by_id,
)
from api.dependencies import get_current_user
from api.models.auth import TokenData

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
