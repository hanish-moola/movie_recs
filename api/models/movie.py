"""Movie-related Pydantic models - aligned with web/src/types.ts"""
from pydantic import BaseModel
from typing import Optional


class PersonCredit(BaseModel):
    name: str
    role: str


class Recommendation(BaseModel):
    movieId: str
    reason: str
    score: Optional[float] = None


class Movie(BaseModel):
    id: str
    title: str
    overview: str
    genres: list[str]
    releaseYear: Optional[int] = None
    rating: Optional[float] = None
    language: Optional[str] = None
    languageName: Optional[str] = None
    popularity: Optional[float] = None
    posterUrl: Optional[str] = None


class MovieDetail(Movie):
    tagline: Optional[str] = None
    runtime: Optional[int] = None
    cast: list[PersonCredit] = []
    crew: list[PersonCredit] = []
    recommendations: list[Recommendation] = []
    # User-specific fields (only when authenticated)
    user_rating: Optional[int] = None
    in_watchlist: Optional[bool] = None
    # Aggregate stats
    avg_rating: Optional[float] = None
    rating_count: int = 0
    comment_count: int = 0


class MovieFilters(BaseModel):
    query: Optional[str] = None
    genre: Optional[str] = None
    minYear: Optional[int] = None
    maxYear: Optional[int] = None
    minRating: Optional[float] = None
    language: Optional[str] = None


class MovieListResponse(BaseModel):
    items: list[Movie]
    total: int


class Language(BaseModel):
    code: str
    name: str
