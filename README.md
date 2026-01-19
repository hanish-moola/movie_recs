# Movie Recommender

A personalized movie recommendation system with a Streamlit frontend.

## Features

- 🎬 Browse and search movies from large datasets
- 🔐 User authentication and account management
- ❤️ Save favorite movies
- 📊 View personalized statistics
- 🎯 Get movie recommendations (backend API integration coming soon)

## Quick Start

### Prerequisites

- Python 3.14+
- Poetry (recommended) or pip
- PostgreSQL (optional, for better performance)

### Installation

1. Install dependencies:
   ```bash
   poetry install
   ```

2. **Set up PostgreSQL (recommended):**
   ```bash
   # Install PostgreSQL (macOS)
   brew install postgresql@15
   brew services start postgresql@15
   
   # Create database
   createdb movie_recs
   
   # Apply migrations and load movie data (idempotent)
   export DATABASE_URL=postgres://localhost/movie_recs
   python pipeline/migrate.py
   python pipeline/run_pipeline.py --dataset1 raw_data/movies_dataset.csv --dsn $DATABASE_URL
   ```
   
   See [docs/POSTGRES_SETUP.md](docs/POSTGRES_SETUP.md) for detailed instructions.

3. Activate virtual environment:
   ```bash
   poetry shell
   ```

4. Run the Streamlit app:
   ```bash
   streamlit run streamlit_app.py
   ```

5. Open your browser to `http://localhost:8501`

**Note:** The app works with CSV files if PostgreSQL is not available, but PostgreSQL provides significantly better performance for large datasets.

## Project Structure

- `streamlit_app.py` - Main application entry point
- `pages/` - Streamlit pages (auto-loaded)
- `src/movie_recs/frontend/` - Frontend code
  - `pages/` - Page components
  - `components/` - Reusable UI components
  - `utils/` - Utility functions
  - `database/` - Database operations
- `data/` - Data storage (CSV files and SQLite database)
- `docs/` - Documentation

## Documentation

See [docs/streamlit_setup.md](docs/streamlit_setup.md) for detailed setup instructions.

## Data

Place your movie CSV files in `raw_data/`:
- `movies_dataset.csv`
- `10k_tmdb_dataset.csv`

## Database Migrations and Pipeline

See `migrations/README.md` and `pipeline/README.md` for details.

Run migrations (uses `DATABASE_URL`):
```bash
export DATABASE_URL=postgres://localhost/movie_recs
python pipeline/migrate.py
```

Run the ingestion pipeline (one dataset at a time or both):
```bash
python pipeline/run_pipeline.py \
  --dataset1 raw_data/movies_dataset.csv \
  --dataset2 raw_data/10k_tmdb_dataset.csv \
  --dsn postgres://localhost/movie_recs
```

Load only dataset1:
```bash
python pipeline/run_pipeline.py \
  --dataset1 raw_data/movies_dataset.csv \
  --dsn postgres://localhost/movie_recs
```

Load only dataset2:
```bash
python pipeline/run_pipeline.py \
  --dataset2 raw_data/10k_tmdb_dataset.csv \
  --dsn postgres://localhost/movie_recs
```

## License

Apache License 2.0
