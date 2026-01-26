"""Watchlist models"""
from datetime import datetime
from pydantic import BaseModel


class WatchlistCreate(BaseModel):
    movie_id: str


class WatchlistItemResponse(BaseModel):
    id: int
    movie_id: str
    added_at: datetime


class WatchlistListResponse(BaseModel):
    items: list[WatchlistItemResponse]
    total: int
