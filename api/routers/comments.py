"""Comments API endpoints."""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.connection import get_db
from api.models.comment import (
    CommentCreate,
    CommentUpdate,
    CommentResponse,
    CommentListResponse,
)
from api.models.auth import TokenData
from api.dependencies import get_current_user
from api.services.comment_service import (
    create_comment,
    update_comment,
    delete_comment,
    get_movie_comments,
    get_user_comments,
)

router = APIRouter(prefix="/comments", tags=["comments"])


@router.get("", response_model=CommentListResponse)
async def list_comments(
    movie_id: str,
    is_public: bool = True,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """Get comments for a movie (public by default, no auth required for public comments)."""
    items, total = await get_movie_comments(
        db, movie_id, is_public_only=is_public, limit=limit, offset=offset
    )
    return CommentListResponse(
        items=[
            CommentResponse(
                id=c["id"],
                movie_id=c["movie_id"],
                user_id=c["user_id"],
                username=c["username"],
                text=c["text"],
                is_public=c["is_public"],
                created_at=c["created_at"],
                updated_at=c["updated_at"],
            )
            for c in items
        ],
        total=total,
    )


@router.get("/mine", response_model=CommentListResponse)
async def list_my_comments(
    limit: int = 50,
    offset: int = 0,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current user's comments."""
    items, total = await get_user_comments(db, current_user.user_id, limit, offset)
    return CommentListResponse(
        items=[
            CommentResponse(
                id=c["id"],
                movie_id=c["movie_id"],
                user_id=c["user_id"],
                username=c["username"],
                text=c["text"],
                is_public=c["is_public"],
                created_at=c["created_at"],
                updated_at=c["updated_at"],
            )
            for c in items
        ],
        total=total,
    )


@router.post("", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
async def add_comment(
    data: CommentCreate,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new comment."""
    comment = await create_comment(
        db,
        user_id=current_user.user_id,
        movie_id=data.movie_id,
        text=data.text,
        is_public=data.is_public,
    )

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create comment",
        )

    return CommentResponse(
        id=comment["id"],
        movie_id=comment["movie_id"],
        user_id=comment["user_id"],
        username=comment["username"],
        text=comment["text"],
        is_public=comment["is_public"],
        created_at=comment["created_at"],
        updated_at=comment["updated_at"],
    )


@router.put("/{comment_id}", response_model=CommentResponse)
async def edit_comment(
    comment_id: int,
    data: CommentUpdate,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a comment (only owner can update)."""
    comment = await update_comment(
        db,
        user_id=current_user.user_id,
        comment_id=comment_id,
        text=data.text,
        is_public=data.is_public,
    )

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found or you don't have permission to edit it",
        )

    return CommentResponse(
        id=comment["id"],
        movie_id=comment["movie_id"],
        user_id=comment["user_id"],
        username=comment["username"],
        text=comment["text"],
        is_public=comment["is_public"],
        created_at=comment["created_at"],
        updated_at=comment["updated_at"],
    )


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_comment(
    comment_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a comment (only owner can delete)."""
    removed = await delete_comment(db, current_user.user_id, comment_id)
    if not removed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found or you don't have permission to delete it",
        )
