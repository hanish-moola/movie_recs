# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Movie Recommender is a personalized movie recommendation system with dual frontends:
- **Streamlit app** (production): Python-based web UI at `streamlit_app.py`
- **React webapp** (in development): TypeScript SPA under `web/`

The project is actively migrating from Streamlit to React. The Streamlit app is fully functional; the React app has core screens with mock data.

## Commands

### Streamlit (Python)
```bash
poetry install                    # Install dependencies
poetry shell                      # Activate venv
streamlit run streamlit_app.py    # Run at http://localhost:8501
```

### React webapp
```bash
cd web
npm install        # Install dependencies
npm run dev        # Dev server at http://localhost:5173
npm run build      # TypeScript check + production build
npm run preview    # Preview production build
```

## Architecture

### Streamlit App
- `streamlit_app.py` - Entry point
- `pages/` - Streamlit multi-page routing (auto-discovered by framework)
- `src/movie_recs/frontend/` - Core logic:
  - `pages/` - Page render functions called by `pages/*.py`
  - `components/` - Reusable UI (movie cards, filters, navigation)
  - `utils/` - Auth, session management, movie data loading, error handling
  - `database/` - SQLite schema and operations

### React App (`web/`)
- `src/pages/` - Route components (Home, Browse, MovieDetail, Favorites, Login)
- `src/components/` - Shared UI components
- `src/api/` - Typed API client with React Query hooks
- `src/data/` - Mock fixtures for offline development
- `src/types.ts` - Shared TypeScript types (Movie, MovieDetail, MovieFilters)

### Data Layer
- Movie data: CSV files in `raw_data/` loaded via pandas
- User data: SQLite at `data/user_data.db` with tables: `users`, `user_favorites`, `user_preferences`
- React uses mock data when `VITE_API_BASE_URL` is unset

## Key Patterns

- **Streamlit pages** in `pages/` are thin wrappers that import render functions from `src/movie_recs/frontend/pages/`
- **React Query** (`@tanstack/react-query`) manages server state with caching
- **React Router** handles client routing (/, /browse, /movies/:movieId, /favorites, /login)
- Password hashing uses bcrypt; sessions timeout after 24 hours
- Analytics events tracked via `trackEvent()` in `web/src/utils/analytics.ts`
