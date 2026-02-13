"""Pydantic models for recommendation zones."""
from datetime import datetime
from typing import Optional, Literal

from pydantic import BaseModel

from api.models.movie import Movie


class RecommendationZoneItem(Movie):
    reasons: list[str]
    score: Optional[float] = None


class RecommendationZoneSeedMovie(BaseModel):
    type: Literal["movie"]
    id: str
    title: str


class RecommendationZoneSeedGenres(BaseModel):
    type: Literal["genres"]
    values: list[str]


class RecommendationZone(BaseModel):
    zone_id: str
    zone_title: str
    seed: RecommendationZoneSeedMovie | RecommendationZoneSeedGenres | None
    items: list[RecommendationZoneItem]
    fallback: bool
    reason: Optional[str] = None


class RecommendationZonesResponse(BaseModel):
    zones: list[RecommendationZone]
    generated_at: datetime
