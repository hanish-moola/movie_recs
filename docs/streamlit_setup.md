# Streamlit Frontend Setup Guide

## Overview

This guide explains how to set up and run the Streamlit movie recommender frontend application.

## Prerequisites

- Python 3.14 or higher
- Poetry (for dependency management)
- Movie data CSV files in `raw_data/` directory

## Installation

1. **Install dependencies using Poetry:**
   ```bash
   poetry install
   ```

   Or if you prefer pip:
   ```bash
   pip install streamlit pandas bcrypt
   ```

2. **Activate the virtual environment:**
   ```bash
   poetry shell
   ```

   Or if using venv:
   ```bash
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

## Running the Application

1. **Start the Streamlit app:**
   ```bash
   streamlit run streamlit_app.py
   ```

2. **The app will open in your browser at:**
   ```
   http://localhost:8501
   ```

## Features

- **User Authentication**: Create accounts, log in, and manage your profile
- **Movie Browsing**: Search and filter movies from the dataset
- **Favorites**: Save movies you like to your favorites list
- **User Profile**: View statistics about your favorite movies
- **Movie Details**: View detailed information about each movie

## Project Structure

```
movie_recs/
├── streamlit_app.py          # Main entry point
├── pages/                    # Streamlit pages (auto-loaded)
│   ├── 01_Home.py
│   ├── 02_Browse.py
│   ├── 03_Favorites.py
│   ├── 04_Profile.py
│   ├── 05_Login.py
│   └── 06_Movie_Detail.py
├── src/movie_recs/frontend/
│   ├── pages/               # Page components
│   ├── components/          # Reusable UI components
│   ├── utils/               # Utility functions
│   ├── database/            # Database operations
│   └── config.py            # Configuration
├── data/
│   ├── raw/                 # Movie CSV files
│   └── user_data.db        # SQLite database (created automatically)
└── .streamlit/
    └── config.toml         # Streamlit configuration
```

## Database

The application uses SQLite for data storage. The database file (`user_data.db`) is automatically created in the `data/` directory on first run.

## Configuration

- Database path: `data/user_data.db`
- Session timeout: 24 hours
- Items per page: 20

These can be modified in `src/movie_recs/frontend/config.py`.

## Troubleshooting

### Database errors
- Ensure the `data/` directory exists and is writable
- Delete `data/user_data.db` to reset the database

### Import errors
- Ensure all dependencies are installed: `poetry install`
- Check that you're in the correct directory
- Verify Python path includes the project root

### Movie data not loading
- Verify CSV files exist in `raw_data/` directory
- Check file names match: `movies_dataset.csv` and `10k_tmdb_dataset.csv`
- Ensure CSV files are properly formatted

## Development

To run in development mode with auto-reload:
```bash
streamlit run streamlit_app.py --server.runOnSave true
```

## Production Deployment

For production deployment, consider:
- Using environment variables for sensitive configuration
- Setting up proper logging
- Using a production-grade database (PostgreSQL)
- Setting up HTTPS
- Configuring proper session management

