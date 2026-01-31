"""Authentication service - ported from Streamlit utils/auth.py"""
import bcrypt
import secrets
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from api.config import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRATION_HOURS
from api.database import get_db
from api.models.auth import UserResponse, TokenData


def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against a hash"""
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))


def create_access_token(user_id: int, username: str, email: str) -> str:
    """Create JWT access token"""
    expire = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    payload = {
        "sub": str(user_id),
        "username": username,
        "email": email,
        "exp": expire,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> TokenData | None:
    """Decode and validate JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return TokenData(
            user_id=int(payload["sub"]),
            username=payload["username"],
            email=payload["email"],
        )
    except JWTError:
        return None


def get_user_by_username(username: str) -> dict | None:
    """Get user by username"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, email, password_hash, created_at FROM users WHERE username = ?",
            (username,)
        )
        row = cursor.fetchone()
        if row:
            return dict(row)
    return None


def get_user_by_email(email: str) -> dict | None:
    """Get user by email"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, email, password_hash, created_at FROM users WHERE email = ?",
            (email,)
        )
        row = cursor.fetchone()
        if row:
            return dict(row)
    return None


def get_user_by_id(user_id: int) -> dict | None:
    """Get user by ID"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, email, password_hash, created_at FROM users WHERE id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
        if row:
            return dict(row)
    return None


def create_user(username: str, email: str, password: str) -> UserResponse:
    """Create a new user"""
    password_hash = hash_password(password)

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash)
        )
        conn.commit()
        user_id = cursor.lastrowid

        cursor.execute(
            "SELECT id, username, email, created_at FROM users WHERE id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
        return UserResponse(
            id=row['id'],
            username=row['username'],
            email=row['email'],
            created_at=row['created_at'],
        )


def authenticate_user(username_or_email: str, password: str) -> dict | None:
    """Authenticate user by username or email"""
    # Try username first
    user = get_user_by_username(username_or_email)
    if not user:
        # Try email
        user = get_user_by_email(username_or_email)

    if not user:
        return None

    if not verify_password(password, user['password_hash']):
        return None

    return user


def create_password_reset_token(email: str) -> str | None:
    """Create a password reset token for a user by email.
    Returns the token if user exists, None otherwise.
    """
    user = get_user_by_email(email)
    if not user:
        return None

    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=1)

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO password_reset_tokens (user_id, token, expires_at)
               VALUES (?, ?, ?)""",
            (user['id'], token, expires_at.isoformat())
        )
        conn.commit()

    return token


def validate_reset_token(token: str) -> dict | None:
    """Validate a password reset token.
    Returns user info if token is valid, None otherwise.
    """
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """SELECT prt.user_id, prt.expires_at, prt.used, u.username, u.email
               FROM password_reset_tokens prt
               JOIN users u ON prt.user_id = u.id
               WHERE prt.token = ?""",
            (token,)
        )
        row = cursor.fetchone()

        if not row:
            return None

        # Check if token is used
        if row['used']:
            return None

        # Check if token is expired
        expires_at = datetime.fromisoformat(row['expires_at'])
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) > expires_at:
            return None

        return {
            'user_id': row['user_id'],
            'username': row['username'],
            'email': row['email']
        }


def reset_password(token: str, new_password: str) -> bool:
    """Reset a user's password using a valid reset token.
    Returns True if successful, False otherwise.
    """
    token_data = validate_reset_token(token)
    if not token_data:
        return False

    password_hash = hash_password(new_password)

    with get_db() as conn:
        cursor = conn.cursor()

        # Update user's password
        cursor.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (password_hash, token_data['user_id'])
        )

        # Mark token as used
        cursor.execute(
            "UPDATE password_reset_tokens SET used = 1 WHERE token = ?",
            (token,)
        )

        conn.commit()

    return True
