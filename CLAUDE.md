# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Movie Recommender is a personalized movie recommendation system with:
- **FastAPI backend** (`api/`): REST API serving movie data and handling auth/favorites
- **React webapp** (`web/`): TypeScript SPA - the primary frontend
- **Streamlit app** (deprecated): Legacy Python UI at `streamlit_app.py`

## Commands

### FastAPI Backend
```bash
poetry install                                    # Install dependencies
poetry run uvicorn api.main:app --reload --port 8000  # Run at http://localhost:8000
```

### React Frontend
```bash
cd web
npm install                                       # Install dependencies
VITE_API_BASE_URL=http://localhost:8000 npm run dev   # Dev server at http://localhost:5173
npm run build                                     # TypeScript check + production build
```

### Full Stack Development
```bash
# Terminal 1: Start backend
poetry run uvicorn api.main:app --reload --port 8000

# Terminal 2: Start frontend
cd web && VITE_API_BASE_URL=http://localhost:8000 npm run dev
```

## Architecture

### FastAPI Backend (`api/`)
- `main.py` - App entry point with CORS config
- `routers/` - Endpoint modules: movies, auth, favorites, users
- `services/` - Business logic: movie_service, auth_service, favorite_service, user_service
- `models/` - Pydantic request/response models
- `database.py` - SQLite connection utilities
- `dependencies.py` - FastAPI deps (get_current_user)

### React App (`web/src/`)
- `pages/` - Route components (Home, Browse, MovieDetail, Favorites, Login, Profile)
- `components/` - Shared UI (AppShell, MovieCard, ProtectedRoute, LoadingGrid)
- `api/` - Typed API clients (movies, auth, favorites, profile)
- `context/` - React contexts (AuthContext, FavoritesContext)
- `types.ts` - TypeScript types aligned with backend models

### Data Layer
- Movie data: CSV files in `raw_data/` loaded via pandas in backend
- User data: SQLite at `data/user_data.db`
- Tables: `users`, `user_favorites`, `user_preferences`

## API Endpoints

| Endpoint | Auth | Description |
|----------|------|-------------|
| GET /movies | No | List/search movies with filters |
| GET /movies/{id} | No | Movie detail |
| POST /auth/signup | No | Create account |
| POST /auth/login | No | Get JWT token |
| GET /auth/me | Yes | Current user info |
| GET /favorites | Yes | List favorites |
| POST /favorites | Yes | Add favorite |
| DELETE /favorites/{id} | Yes | Remove favorite |
| GET /users/me/stats | Yes | User statistics |

## Key Patterns

- **JWT Authentication**: 24-hour tokens stored in localStorage
- **React Query**: Server state caching for movies
- **Context Providers**: AuthContext + FavoritesContext wrap the app
- **Protected Routes**: ProtectedRoute component guards /favorites and /profile
- **Optimistic Updates**: Favorites toggle updates UI before API confirms
- Password hashing uses bcrypt; validation enforces 8+ chars with letter + number
