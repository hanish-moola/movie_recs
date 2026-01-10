"""Configuration management for the Streamlit frontend"""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent.parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = BASE_DIR / "raw_data"  # Original data location

# Database configuration
DATABASE_PATH = DATA_DIR / "user_data.db"

# Movie data paths (check both locations)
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

# Ensure data directory exists
DATA_DIR.mkdir(parents=True, exist_ok=True)
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

