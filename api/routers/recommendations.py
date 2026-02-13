"""Recommendation zones endpoints."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.connection import get_db
from api.dependencies import get_current_user
from api.models.auth import TokenData
from api.models.recommendation_feedback import (
    RecommendationFeedbackCreate,
    RecommendationFeedbackResponse,
)
from api.models.recommendation_zones import RecommendationZonesResponse
from api.services.recommendation_feedback_service import add_feedback
from api.services.recommendations_service import get_home_recommendations

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/home", response_model=RecommendationZonesResponse)
async def home_recommendations(
    limit_per_zone: int = Query(8, ge=1, le=20),
    seed_movie_id: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    """Get personalized recommendation zones for the home page."""
    return await get_home_recommendations(
        db,
        current_user.user_id,
        limit_per_zone,
        seed_movie_id=seed_movie_id,
    )


@router.post("/feedback", response_model=RecommendationFeedbackResponse)
async def create_recommendation_feedback(
    payload: RecommendationFeedbackCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    """Record feedback on a recommendation (e.g., downvote)."""
    result = await add_feedback(
        db,
        user_id=current_user.user_id,
        movie_id=payload.movie_id,
        feedback_type=payload.feedback_type,
    )
    return RecommendationFeedbackResponse(**result)
