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

### Installation

1. Install dependencies:
   ```bash
   poetry install
   ```

2. Activate virtual environment:
   ```bash
   poetry shell
   ```

3. Run the Streamlit app:
   ```bash
   streamlit run streamlit_app.py
   ```

4. Open your browser to `http://localhost:8501`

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

## License

Apache License 2.0
