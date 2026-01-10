"""PostgreSQL schema for movie metadata"""
from sqlalchemy import create_engine, Column, String, Float, Integer, Text, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from src.movie_recs.frontend.config import POSTGRES_CONNECTION_STRING

Base = declarative_base()


class Movie(Base):
    """Movie metadata table"""
    __tablename__ = "movies"
    
    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    genres = Column(String, index=True)
    overview = Column(Text)
    release_date = Column(String)
    popularity = Column(Float, index=True)
    vote_average = Column(Float, index=True)
    vote_count = Column(Integer)
    original_language = Column(String)
    source = Column(String)  # Which dataset it came from
    
    # Create indexes for common queries
    __table_args__ = (
        Index('idx_movies_title', 'title'),
        Index('idx_movies_genres', 'genres'),
        Index('idx_movies_popularity', 'popularity'),
        Index('idx_movies_vote_average', 'vote_average'),
    )


def get_engine():
    """Get SQLAlchemy engine for PostgreSQL"""
    return create_engine(POSTGRES_CONNECTION_STRING, pool_pre_ping=True)


def get_session():
    """Get database session"""
    engine = get_engine()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()


def init_schema():
    """Initialize database schema (create tables)"""
    engine = get_engine()
    Base.metadata.create_all(bind=engine)


def check_connection():
    """Check if PostgreSQL connection is available"""
    try:
        engine = get_engine()
        with engine.connect() as conn:
            from sqlalchemy import text
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        # Silently fail - connection check shouldn't spam logs
        return False

