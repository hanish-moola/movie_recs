# CLAUDE.md

Guidance for working on this repo.

## Project Overview

Movie Recommender is a personalized movie recommendation system with:
- **FastAPI backend** (`api/`)
- **React webapp** (`web/`)

## Common Commands

### Backend
```bash
poetry install
poetry run uvicorn api.main:app --reload --port 8000
```

### Frontend
```bash
cd web
npm install
VITE_API_BASE_URL=http://localhost:8000 npm run dev
```

### Full Stack
```bash
# Terminal 1
poetry run uvicorn api.main:app --reload --port 8000

# Terminal 2
cd web && VITE_API_BASE_URL=http://localhost:8000 npm run dev
```

## Architecture Notes

### Backend (`api/`)
- `main.py` - FastAPI app entry
- `routers/` - routes (movies, auth, favorites, ratings, watchlist, comments)
- `services/` - business logic
- `models/` - Pydantic models
- `db/` - SQLAlchemy models + schema

### Frontend (`web/src/`)
- `pages/` - route components
- `components/` - shared UI
- `api/` - typed API clients
- `context/` - auth, favorites, ratings, watchlist, analytics
- `types.ts` - shared types

## Environment Variables

### Frontend (`web/.env`)
```
VITE_API_BASE_URL=http://localhost:8000
VITE_POSTHOG_KEY=your_posthog_key
VITE_POSTHOG_HOST=https://app.posthog.com
```
