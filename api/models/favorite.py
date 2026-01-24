"""Favorite models"""
from datetime import datetime
from pydantic import BaseModel
from api.models.movie import Movie


class FavoriteCreate(BaseModel):
    movie_id: str
    movie_title: str | None = None


class FavoriteResponse(BaseModel):
    id: int
    movie_id: str
    movie_title: str
    added_at: datetime


class FavoriteWithMovie(BaseModel):
    id: int
    movie_id: str
    movie_title: str
    added_at: datetime
    movie: Movie | None = None


class FavoriteListResponse(BaseModel):
    items: list[FavoriteWithMovie]
    total: int
