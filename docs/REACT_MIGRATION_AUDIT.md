# React Migration Audit

## Streamlit Surface Area
- Home: featured movies, recent favorites, quick search prompt.
- Browse: search bar, filters (genre, year range, min rating, language), pagination.
- Movie Detail: metadata, overview, favorites toggle, back navigation.
- Favorites: list, search, totals, link to browse.
- Profile: user stats, update email/password, delete account.
- Login: login/signup flows with session state updates.

## Data Sources (Current)
- `raw_data/movies_dataset.csv` and `raw_data/10k_tmdb_dataset.csv` loaded client-side.
- Favorites/users stored via `src/movie_recs/frontend/database` (SQLite/PG depending on config).
- Search/filter logic is in `src/movie_recs/frontend/utils/movie_data.py`.

## UI Components (Current)
- Movie card component with favorites action.
- Auth widget for login/logout in sidebar.
- User stats component (charts).

## API/Contract Assumptions for React
- `/movies`: list with filters, pagination.
- `/movies/:id`: detail with metadata, cast/crew, recommendations.
- `/recommendations`: list of movie ids with scores and rationale (optional).
- `/auth/login`, `/auth/signup`, `/auth/logout`.
- `/users/:id/favorites`: list + add/remove.

## v1 Scope Proposal
- Must-have: Home, Browse, Movie Detail, Login, Favorites.
- Optional for v1: Profile edit, analytics charts.
- Non-goals: full auth security and A/B experimentation UI.

