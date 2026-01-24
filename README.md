# Movie Recommender

A personalized movie recommendation system with a React frontend and FastAPI backend.

## Features

- Browse and search movies from large datasets
- User authentication and account management
- Save favorite movies
- View personalized statistics
- Movie recommendations

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Poetry

### Installation

1. Install Python dependencies:
   ```bash
   poetry install
   ```

2. Install React dependencies:
   ```bash
   cd web && npm install
   ```

### Running the Application

**Start the FastAPI backend:**
```bash
poetry run uvicorn api.main:app --reload --port 8000
```

**Start the React frontend (in a separate terminal):**
```bash
cd web
VITE_API_BASE_URL=http://localhost:8000 npm run dev
```

Open your browser to `http://localhost:5173`

## Project Structure

```
movie_recs/
├── api/                    # FastAPI backend
│   ├── main.py            # App entry point
│   ├── routers/           # API endpoints
│   ├── services/          # Business logic
│   └── models/            # Pydantic models
├── web/                    # React frontend
│   └── src/
│       ├── pages/         # Route components
│       ├── components/    # Shared UI
│       ├── api/           # API clients
│       └── context/       # React contexts
├── raw_data/              # Movie CSV datasets
└── data/                  # SQLite database
```

## API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API docs.

## Data

Place movie CSV files in `raw_data/`:
- `10k_tmdb_dataset.csv`

## Legacy Streamlit App

The original Streamlit frontend is deprecated but still available:
```bash
streamlit run streamlit_app.py
```

## License

Apache License 2.0
