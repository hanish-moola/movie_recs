"""Authentication service using async PostgreSQL."""
import bcrypt
import secrets
from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from api.config import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRATION_HOURS
from api.db.models import User, PasswordResetToken
from api.models.auth import UserResponse, TokenData


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against a hash."""
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_access_token(user_id: int, username: str, email: str) -> str:
    """Create JWT access token."""
    expire = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    payload = {
        "sub": str(user_id),
        "username": username,
        "email": email,
        "exp": expire,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> TokenData | None:
    """Decode and validate JWT token."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return TokenData(
            user_id=int(payload["sub"]),
            username=payload["username"],
            email=payload["email"],
        )
    except JWTError:
        return None


async def get_user_by_username(db: AsyncSession, username: str) -> dict | None:
    """Get user by username."""
    query = select(User).where(User.username == username)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    if user:
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "password_hash": user.password_hash,
            "created_at": user.created_at.isoformat() if user.created_at else None,
        }
    return None


async def get_user_by_email(db: AsyncSession, email: str) -> dict | None:
    """Get user by email."""
    query = select(User).where(User.email == email)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    if user:
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "password_hash": user.password_hash,
            "created_at": user.created_at.isoformat() if user.created_at else None,
        }
    return None


async def get_user_by_id(db: AsyncSession, user_id: int) -> dict | None:
    """Get user by ID."""
    query = select(User).where(User.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    if user:
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "password_hash": user.password_hash,
            "created_at": user.created_at.isoformat() if user.created_at else None,
        }
    return None


async def create_user(
    db: AsyncSession, username: str, email: str, password: str
) -> UserResponse:
    """Create a new user."""
    password_hash = hash_password(password)

    user = User(username=username, email=email, password_hash=password_hash)
    db.add(user)
    await db.flush()
    await db.refresh(user)

    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        created_at=user.created_at.isoformat() if user.created_at else None,
    )


async def authenticate_user(
    db: AsyncSession, username_or_email: str, password: str
) -> dict | None:
    """Authenticate user by username or email."""
    # Try username first
    user = await get_user_by_username(db, username_or_email)
    if not user:
        # Try email
        user = await get_user_by_email(db, username_or_email)

    if not user:
        return None

    if not verify_password(password, user["password_hash"]):
        return None

    return user


async def create_password_reset_token(db: AsyncSession, email: str) -> str | None:
    """Create a password reset token for a user by email.

    Returns the token if user exists, None otherwise.
    """
    user = await get_user_by_email(db, email)
    if not user:
        return None

    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=1)

    reset_token = PasswordResetToken(
        user_id=user["id"],
        token=token,
        expires_at=expires_at,
    )
    db.add(reset_token)
    await db.flush()

    return token


async def validate_reset_token(db: AsyncSession, token: str) -> dict | None:
    """Validate a password reset token.

    Returns user info if token is valid, None otherwise.
    """
    query = (
        select(PasswordResetToken, User)
        .join(User, PasswordResetToken.user_id == User.id)
        .where(PasswordResetToken.token == token)
    )
    result = await db.execute(query)
    row = result.first()

    if not row:
        return None

    reset_token, user = row

    # Check if token is used
    if reset_token.used:
        return None

    # Check if token is expired
    expires_at = reset_token.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) > expires_at:
        return None

    return {
        "user_id": user.id,
        "username": user.username,
        "email": user.email,
    }


async def reset_password(db: AsyncSession, token: str, new_password: str) -> bool:
    """Reset a user's password using a valid reset token.

    Returns True if successful, False otherwise.
    """
    token_data = await validate_reset_token(db, token)
    if not token_data:
        return False

    password_hash = hash_password(new_password)

    # Update user's password
    user_query = select(User).where(User.id == token_data["user_id"])
    user_result = await db.execute(user_query)
    user = user_result.scalar_one_or_none()
    if user:
        user.password_hash = password_hash

    # Mark token as used
    token_query = select(PasswordResetToken).where(PasswordResetToken.token == token)
    token_result = await db.execute(token_query)
    reset_token = token_result.scalar_one_or_none()
    if reset_token:
        reset_token.used = True

    await db.flush()
    return True
