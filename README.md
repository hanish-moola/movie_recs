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
- Docker (for Postgres + Redis)

### Install
```bash
poetry install
cd web && npm install
```

### Infrastructure
```bash
make infra-up
make db-check
make redis-check
```

### Run
```bash
# Terminal 1
make backend

# Terminal 2
make frontend
```

Or run both:
```bash
make dev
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

## License

Apache License 2.0
