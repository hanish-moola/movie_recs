"""SQLAlchemy ORM models for the movie recommendation database."""
from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    BigInteger,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from pgvector.sqlalchemy import Vector


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


class Language(Base):
    """ISO 639-1 language codes lookup table."""
    __tablename__ = "languages"

    code: Mapped[str] = mapped_column(String(10), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    # Relationship
    movies: Mapped[List["Movie"]] = relationship(back_populates="language")


class Genre(Base):
    """Genre lookup table."""
    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    # Relationship through junction table
    movies: Mapped[List["Movie"]] = relationship(
        secondary="movie_genres", back_populates="genres"
    )


class Movie(Base):
    """Main movies table."""
    __tablename__ = "movies"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    overview: Mapped[Optional[str]] = mapped_column(Text)
    language_code: Mapped[Optional[str]] = mapped_column(
        String(10), ForeignKey("languages.code")
    )
    release_date: Mapped[Optional[datetime]] = mapped_column(Date)
    # release_year is a generated column in PostgreSQL, not mapped here
    popularity: Mapped[Optional[float]] = mapped_column(Numeric(10, 3))
    vote_average: Mapped[Optional[float]] = mapped_column(Numeric(3, 1))
    vote_count: Mapped[Optional[int]] = mapped_column(Integer)
    runtime: Mapped[Optional[int]] = mapped_column(Integer)
    tagline: Mapped[Optional[str]] = mapped_column(Text)
    budget: Mapped[Optional[int]] = mapped_column(BigInteger)
    revenue: Mapped[Optional[int]] = mapped_column(BigInteger)
    keywords: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text))
    production_companies: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text))
    poster_url: Mapped[Optional[str]] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    # Relationships
    language: Mapped[Optional["Language"]] = relationship(back_populates="movies")
    genres: Mapped[List["Genre"]] = relationship(
        secondary="movie_genres", back_populates="movies"
    )
    credits: Mapped[List["MovieCredit"]] = relationship(back_populates="movie")
    embedding: Mapped[Optional["MovieEmbedding"]] = relationship(back_populates="movie")
    favorites: Mapped[List["UserFavorite"]] = relationship(back_populates="movie")
    ratings: Mapped[List["UserRating"]] = relationship(back_populates="movie")
    watchlist_entries: Mapped[List["UserWatchlist"]] = relationship(back_populates="movie")
    comments: Mapped[List["UserComment"]] = relationship(back_populates="movie")
    recommendation_feedback: Mapped[List["UserRecommendationFeedback"]] = relationship(
        back_populates="movie"
    )


class MovieGenre(Base):
    """Junction table for movie-genre many-to-many relationship."""
    __tablename__ = "movie_genres"

    movie_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True
    )
    genre_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("genres.id", ondelete="CASCADE"), primary_key=True
    )


class MovieCredit(Base):
    """Cast/credits for movies."""
    __tablename__ = "movie_credits"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    movie_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("movies.id", ondelete="CASCADE")
    )
    person_name: Mapped[str] = mapped_column(String(200), nullable=False)
    role: Mapped[str] = mapped_column(String(100), default="Cast")
    credit_order: Mapped[Optional[int]] = mapped_column(Integer)

    __table_args__ = (
        UniqueConstraint("movie_id", "person_name", "role", name="uq_movie_credits"),
    )

    # Relationship
    movie: Mapped["Movie"] = relationship(back_populates="credits")


class MovieEmbedding(Base):
    """Vector embeddings for ML/semantic search."""
    __tablename__ = "movie_embeddings"

    movie_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True
    )
    embedding = mapped_column(Vector(384))  # all-MiniLM-L6-v2 dimension
    embedding_model: Mapped[str] = mapped_column(
        String(100), default="all-MiniLM-L6-v2"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    # Relationship
    movie: Mapped["Movie"] = relationship(back_populates="embedding")


class User(Base):
    """User accounts."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    # Relationships
    favorites: Mapped[List["UserFavorite"]] = relationship(back_populates="user")
    ratings: Mapped[List["UserRating"]] = relationship(back_populates="user")
    watchlist: Mapped[List["UserWatchlist"]] = relationship(back_populates="user")
    comments: Mapped[List["UserComment"]] = relationship(back_populates="user")
    recommendation_feedback: Mapped[List["UserRecommendationFeedback"]] = relationship(
        back_populates="user"
    )
    preferences: Mapped[List["UserPreference"]] = relationship(back_populates="user")
    password_reset_tokens: Mapped[List["PasswordResetToken"]] = relationship(
        back_populates="user"
    )


class UserFavorite(Base):
    """User favorite movies."""
    __tablename__ = "user_favorites"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE")
    )
    movie_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("movies.id", ondelete="CASCADE")
    )
    added_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uq_user_favorites"),
        Index("idx_user_favorites_user_movie", "user_id", "movie_id"),
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="favorites")
    movie: Mapped["Movie"] = relationship(back_populates="favorites")


class UserRating(Base):
    """User movie ratings (1-10 scale)."""
    __tablename__ = "user_ratings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE")
    )
    movie_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("movies.id", ondelete="CASCADE")
    )
    rating: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    __table_args__ = (
        CheckConstraint("rating >= 1 AND rating <= 10", name="chk_rating_range"),
        UniqueConstraint("user_id", "movie_id", name="uq_user_ratings"),
        Index("idx_user_ratings_user_movie", "user_id", "movie_id"),
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="ratings")
    movie: Mapped["Movie"] = relationship(back_populates="ratings")


class UserWatchlist(Base):
    """User movie watchlist."""
    __tablename__ = "user_watchlist"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE")
    )
    movie_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("movies.id", ondelete="CASCADE")
    )
    added_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uq_user_watchlist"),
        Index("idx_user_watchlist_user_movie", "user_id", "movie_id"),
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="watchlist")
    movie: Mapped["Movie"] = relationship(back_populates="watchlist_entries")


class UserComment(Base):
    """User comments on movies."""
    __tablename__ = "user_comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE")
    )
    movie_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("movies.id", ondelete="CASCADE")
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    __table_args__ = (
        Index("idx_user_comments_user_movie", "user_id", "movie_id"),
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="comments")
    movie: Mapped["Movie"] = relationship(back_populates="comments")


class UserRecommendationFeedback(Base):
    """User feedback on recommendations (e.g., downvotes)."""
    __tablename__ = "user_recommendation_feedback"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE")
    )
    movie_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("movies.id", ondelete="CASCADE")
    )
    feedback_type: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "movie_id",
            "feedback_type",
            name="uq_user_recommendation_feedback",
        ),
        Index("idx_user_recommendation_feedback_user_movie", "user_id", "movie_id"),
    )

    user: Mapped["User"] = relationship(back_populates="recommendation_feedback")
    movie: Mapped["Movie"] = relationship(back_populates="recommendation_feedback")


class UserPreference(Base):
    """User preferences (key-value store)."""
    __tablename__ = "user_preferences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE")
    )
    preference_key: Mapped[str] = mapped_column(String(100), nullable=False)
    preference_value: Mapped[Optional[str]] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    __table_args__ = (
        UniqueConstraint("user_id", "preference_key", name="uq_user_preferences"),
    )

    # Relationship
    user: Mapped["User"] = relationship(back_populates="preferences")


class PasswordResetToken(Base):
    """Password reset tokens."""
    __tablename__ = "password_reset_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE")
    )
    token: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    used: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.current_timestamp()
    )

    # Relationship
    user: Mapped["User"] = relationship(back_populates="password_reset_tokens")
