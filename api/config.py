"""Configuration for the FastAPI backend"""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = BASE_DIR / "raw_data"

# SQLite Database (legacy, kept for migration)
DATABASE_PATH = DATA_DIR / "user_data.db"

# PostgreSQL Database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://movie_recs:movie_recs_dev@localhost:5433/movie_recs"
)
# Sync version for migrations and scripts
DATABASE_URL_SYNC = os.getenv(
    "DATABASE_URL_SYNC",
    "postgresql://movie_recs:movie_recs_dev@localhost:5433/movie_recs"
)

# Database pool settings
DB_POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "5"))
DB_MAX_OVERFLOW = int(os.getenv("DB_MAX_OVERFLOW", "10"))
DB_POOL_TIMEOUT = int(os.getenv("DB_POOL_TIMEOUT", "30"))

# Movie data paths
MOVIES_DATASET_PATH = RAW_DATA_DIR / "movies_dataset.csv"
TMDB_DATASET_PATH = RAW_DATA_DIR / "10k_tmdb_dataset.csv"

# Fallback paths
if not MOVIES_DATASET_PATH.exists():
    MOVIES_DATASET_PATH = DATA_DIR / "raw" / "movies_dataset.csv"
if not TMDB_DATASET_PATH.exists():
    TMDB_DATASET_PATH = DATA_DIR / "raw" / "10k_tmdb_dataset.csv"

# JWT settings
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# CORS
CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

# Ensure directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
