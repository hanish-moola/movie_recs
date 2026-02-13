# Movie Recommender

A movie discovery app that helps people figure out what to watch next. The backend is FastAPI, the frontend is a React app, and we’re building toward strong, explainable recommendations (content‑based + personalized).

## What’s Here

- FastAPI API for movies, auth, ratings, favorites, watchlist, and comments
- React web app (Vite + TypeScript)
- PostgreSQL schema with pgvector support for embeddings

## Quick Start (Local Dev)

### Prerequisites
- Python 3.11+
- Node.js 18+
- Poetry

### Install
```bash
poetry install
cd web && npm install
```

### Run
```bash
# Terminal 1
poetry run uvicorn api.main:app --reload --port 8000

# Terminal 2
cd web
VITE_API_BASE_URL=http://localhost:8000 npm run dev
```

Open the web app at `http://localhost:5173`.

## Data

Place the dataset in `raw_data/`:
- `10k_tmdb_dataset.csv`

## Useful Docs

- `docs/README.md`
- `docs/POSTGRES_SETUP.md`
- `docs/architecture-decisions.md`
- `docs/REACT_WEBAPP_PLAN.md`
- `docs/REACT_MIGRATION_AUDIT.md`

## License

Apache License 2.0
