"""Rating models"""
from datetime import datetime
from pydantic import BaseModel, field_validator


class RatingCreate(BaseModel):
    movie_id: str
    rating: int

    @field_validator('rating')
    @classmethod
    def validate_rating(cls, v: int) -> int:
        if not (1 <= v <= 10):
            raise ValueError('Rating must be between 1 and 10')
        return v


class RatingUpdate(BaseModel):
    rating: int

    @field_validator('rating')
    @classmethod
    def validate_rating(cls, v: int) -> int:
        if not (1 <= v <= 10):
            raise ValueError('Rating must be between 1 and 10')
        return v


class RatingResponse(BaseModel):
    id: int
    movie_id: str
    rating: int
    created_at: datetime
    updated_at: datetime


class RatingListResponse(BaseModel):
    items: list[RatingResponse]
    total: int


class MovieRatingStats(BaseModel):
    avg_rating: float | None
    rating_count: int
