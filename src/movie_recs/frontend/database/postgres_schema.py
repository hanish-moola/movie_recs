"""PostgreSQL schema for movie metadata."""
from sqlalchemy import BigInteger, Column, Date, Float, Integer, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from pipeline.migrate import run_migrations
from src.movie_recs.frontend.config import POSTGRES_CONNECTION_STRING

Base = declarative_base()


class Movie(Base):
    """Movie metadata table."""
    __tablename__ = "movies"

    id = Column(BigInteger, primary_key=True)
    tmdb_id = Column(BigInteger, unique=True)
    title = Column(Text, nullable=False)
    original_language = Column(Text)
    release_date = Column(Date)
    overview = Column(Text)
    tagline = Column(Text)
    runtime = Column(Integer)
    budget = Column(BigInteger)
    revenue = Column(BigInteger)
    popularity = Column(Float)
    vote_average = Column(Float)
    vote_count = Column(Integer)


def get_engine():
    """Get SQLAlchemy engine for PostgreSQL."""
    return create_engine(POSTGRES_CONNECTION_STRING, pool_pre_ping=True)


def get_session():
    """Get database session."""
    engine = get_engine()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()


def init_schema():
    """Initialize database schema using migrations."""
    run_migrations(POSTGRES_CONNECTION_STRING, "migrations")


def check_connection():
    """Check if PostgreSQL connection is available."""
    try:
        engine = get_engine()
        with engine.connect() as conn:
            from sqlalchemy import text
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        # Silently fail - connection check shouldn't spam logs
        return False
