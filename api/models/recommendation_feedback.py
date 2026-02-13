"""Pydantic models for recommendation feedback."""
from typing import Literal

from pydantic import BaseModel


class RecommendationFeedbackCreate(BaseModel):
    movie_id: str
    feedback_type: Literal["downvote"]


class RecommendationFeedbackResponse(BaseModel):
    id: int
    movie_id: str
    feedback_type: str
    created_at: str | None = None
