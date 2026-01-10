"""Configuration management for the Streamlit frontend"""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent.parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = BASE_DIR / "raw_data"  # Original data location

# SQLite database configuration (for user data)
DATABASE_PATH = DATA_DIR / "user_data.db"

# PostgreSQL database configuration (for movie metadata)
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "movie_recs")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")

# Build PostgreSQL connection string
POSTGRES_CONNECTION_STRING = (
    f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@"
    f"{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)

# Movie data paths (for initial data loading)
MOVIES_DATASET_PATH = RAW_DATA_DIR / "movies_dataset.csv"
TMDB_DATASET_PATH = RAW_DATA_DIR / "10k_tmdb_dataset.csv"

# Fallback to data/raw if raw_data doesn't exist
if not MOVIES_DATASET_PATH.exists():
    MOVIES_DATASET_PATH = DATA_DIR / "raw" / "movies_dataset.csv"
if not TMDB_DATASET_PATH.exists():
    TMDB_DATASET_PATH = DATA_DIR / "raw" / "10k_tmdb_dataset.csv"

# Session configuration
SESSION_TIMEOUT_HOURS = 24
ITEMS_PER_PAGE = 20

# Data source preference (postgres or csv)
USE_POSTGRES = os.getenv("USE_POSTGRES", "true").lower() == "true"

# Ensure data directory exists
DATA_DIR.mkdir(parents=True, exist_ok=True)
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

