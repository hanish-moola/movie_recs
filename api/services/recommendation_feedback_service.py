"""Service for recommendation feedback (downvotes)."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import UserRecommendationFeedback
from api.cache.service import cache_service


async def add_feedback(
    db: AsyncSession,
    user_id: int,
    movie_id: str,
    feedback_type: str,
) -> dict | None:
    existing_query = select(UserRecommendationFeedback).where(
        UserRecommendationFeedback.user_id == user_id,
        UserRecommendationFeedback.movie_id == movie_id,
        UserRecommendationFeedback.feedback_type == feedback_type,
    )
    existing = (await db.execute(existing_query)).scalar_one_or_none()
    if existing:
        return {
            "id": existing.id,
            "movie_id": existing.movie_id,
            "feedback_type": existing.feedback_type,
            "created_at": existing.created_at.isoformat()
            if existing.created_at
            else None,
        }

    feedback = UserRecommendationFeedback(
        user_id=user_id,
        movie_id=movie_id,
        feedback_type=feedback_type,
    )
    db.add(feedback)
    await db.commit()
    await db.refresh(feedback)

    await cache_service.delete_pattern(f"home_recs:{user_id}:*")

    return {
        "id": feedback.id,
        "movie_id": feedback.movie_id,
        "feedback_type": feedback.feedback_type,
        "created_at": feedback.created_at.isoformat() if feedback.created_at else None,
    }
