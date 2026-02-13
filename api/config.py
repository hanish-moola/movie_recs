"""Configuration for the FastAPI backend"""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = BASE_DIR / "raw_data"

# PostgreSQL Database
_raw_database_url = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://movie_recs:movie_recs_dev@localhost:5433/movie_recs"
)
# Ensure async driver is used (env var may omit +asyncpg)
if _raw_database_url.startswith("postgresql://"):
    DATABASE_URL = _raw_database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
else:
    DATABASE_URL = _raw_database_url
# Sync version for migrations and scripts
DATABASE_URL_SYNC = os.getenv(
    "DATABASE_URL_SYNC",
    "postgresql://movie_recs:movie_recs_dev@localhost:5433/movie_recs"
)

# Database pool settings
DB_POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "5"))
DB_MAX_OVERFLOW = int(os.getenv("DB_MAX_OVERFLOW", "10"))
DB_POOL_TIMEOUT = int(os.getenv("DB_POOL_TIMEOUT", "30"))

# Redis cache settings
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"

# Cache TTL settings (in seconds)
CACHE_TTL_GENRES = int(os.getenv("CACHE_TTL_GENRES", "3600"))  # 1 hour
CACHE_TTL_LANGUAGES = int(os.getenv("CACHE_TTL_LANGUAGES", "3600"))  # 1 hour
CACHE_TTL_MOVIE_DETAIL = int(os.getenv("CACHE_TTL_MOVIE_DETAIL", "900"))  # 15 min
CACHE_TTL_RECOMMENDATIONS = int(os.getenv("CACHE_TTL_RECOMMENDATIONS", "1800"))  # 30 min
CACHE_TTL_HOME_RECOMMENDATIONS = int(
    os.getenv("CACHE_TTL_HOME_RECOMMENDATIONS", "300")
)  # 5 min
CACHE_TTL_USER_STATS = int(os.getenv("CACHE_TTL_USER_STATS", "300"))  # 5 min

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
