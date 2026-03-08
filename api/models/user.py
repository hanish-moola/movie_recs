"""User profile models"""
from pydantic import BaseModel, field_validator
import re


class EmailUpdate(BaseModel):
    new_email: str
    password: str

    @field_validator('new_email')
    @classmethod
    def email_valid(cls, v):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, v):
            raise ValueError('Invalid email format')
        return v


class PasswordUpdate(BaseModel):
    current_password: str
    new_password: str

    @field_validator('new_password')
    @classmethod
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not re.search(r'[A-Za-z]', v):
            raise ValueError('Password must contain at least one letter')
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain at least one number')
        return v


class DeleteAccount(BaseModel):
    password: str


class UserStats(BaseModel):
    total_favorites: int
    genre_counts: dict[str, int]
    year_counts: dict[int, int]
    average_rating: float | None
    rating_distribution: dict[str, int]


class UserStateResponse(BaseModel):
    favorite_ids: list[str]
    ratings: dict[str, int]
    watchlist_ids: list[str]
