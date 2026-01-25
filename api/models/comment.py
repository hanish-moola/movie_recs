"""Comment models"""
from datetime import datetime
from pydantic import BaseModel, field_validator


class CommentCreate(BaseModel):
    movie_id: str
    text: str
    is_public: bool = True

    @field_validator('text')
    @classmethod
    def validate_text(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError('Comment text cannot be empty')
        if len(v) > 2000:
            raise ValueError('Comment text cannot exceed 2000 characters')
        return v


class CommentUpdate(BaseModel):
    text: str | None = None
    is_public: bool | None = None

    @field_validator('text')
    @classmethod
    def validate_text(cls, v: str | None) -> str | None:
        if v is None:
            return v
        v = v.strip()
        if not v:
            raise ValueError('Comment text cannot be empty')
        if len(v) > 2000:
            raise ValueError('Comment text cannot exceed 2000 characters')
        return v


class CommentResponse(BaseModel):
    id: int
    movie_id: str
    user_id: int
    username: str
    text: str
    is_public: bool
    created_at: datetime
    updated_at: datetime


class CommentListResponse(BaseModel):
    items: list[CommentResponse]
    total: int
