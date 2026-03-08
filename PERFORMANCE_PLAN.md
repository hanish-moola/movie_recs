# Performance Optimization Plan

This document outlines frontend and backend performance improvements for the Movie Recommender app. Each task is independent and can be worked on in parallel.

---

## Goals

1. **Reduce unnecessary React re-renders** - Memoize components and callbacks to prevent wasted render cycles
2. **Minimize API calls** - Combine related endpoints and add caching
3. **Speed up database queries** - Add indexes and batch related data fetching
4. **Improve perceived performance** - Ensure the UI feels snappy for users

---

## Style Guide

### General Principles

- **One task, one commit** - Each numbered task should be a single commit
- **Test your changes** - Run the app and verify the fix works before committing
- **Don't over-engineer** - Implement exactly what's described, nothing more
- **Keep diffs small** - If a task feels too big, it should be split

### Frontend (React/TypeScript)

- Use `React.memo()` for components that receive stable props
- Use `useCallback()` for functions passed to child components
- Use `useMemo()` for expensive calculations
- Avoid adding dependencies that change on every render

### Backend (Python/FastAPI)

- Use `selectinload()` for eager loading relationships
- Add indexes via SQLAlchemy `Index()` in models.py
- Use `asyncio.gather()` to parallelize independent async calls
- Cache with the existing Redis pattern (see `recommendations_service.py`)

---

## Tasks

### Frontend Tasks

#### Task 1: Memoize MovieCard Component

**File:** `web/src/components/MovieCard.tsx`

**Problem:** MovieCard re-renders whenever any parent re-renders, even if its props haven't changed.

**Solution:**
1. Import `memo` from React
2. Wrap the component export with `React.memo()`
3. Ensure callback props use stable references

**Example pattern:**
```tsx
import { memo } from 'react';

function MovieCard({ movie, onFavoriteToggle }: Props) {
  // component body
}

export default memo(MovieCard);
```

**Verification:** Open React DevTools Profiler, toggle a favorite, confirm only that card re-renders.

---

#### Task 2: Memoize RecommendationZone Component

**File:** `web/src/components/RecommendationZone.tsx`

**Problem:** The `dailySeed` calculation runs on every render.

**Solution:**
1. Wrap `dailySeed` calculation in `useMemo()` with empty dependency array
2. Wrap the component export with `React.memo()`

**Example pattern:**
```tsx
const dailySeed = useMemo(() => {
  return Math.floor(Date.now() / (1000 * 60 * 60 * 24));
}, []);
```

**Verification:** Add a console.log before the seed calculation, confirm it only logs once per mount.

---

#### Task 3: Fix RatingsContext Callback Dependencies

**File:** `web/src/context/RatingsContext.tsx`

**Problem:** `setRating` and `removeRating` callbacks include `ratings` in their dependency array, causing new function instances on every state change.

**Solution:**
1. Use the functional form of setState: `setRatings(prev => ...)`
2. Remove `ratings` from the dependency arrays of `useCallback`

**Before:**
```tsx
const setRating = useCallback(async (movieId, rating) => {
  // uses ratings directly
  setRatings({ ...ratings, [movieId]: rating });
}, [ratings]); // BAD: recreates on every ratings change
```

**After:**
```tsx
const setRating = useCallback(async (movieId, rating) => {
  setRatings(prev => ({ ...prev, [movieId]: rating }));
}, []); // GOOD: stable reference
```

**Verification:** In React DevTools, confirm the context value reference stays stable between renders.

---

#### Task 4: Fix WatchlistContext Callback Dependencies

**File:** `web/src/context/WatchlistContext.tsx`

**Problem:** Same issue as RatingsContext - callbacks recreated on every state change.

**Solution:** Same pattern as Task 3 - use functional setState and remove state from dependencies.

---

#### Task 5: Fix FavoritesContext Callback Dependencies

**File:** `web/src/context/FavoritesContext.tsx`

**Problem:** Check if `toggleFavorite` and other callbacks have the same dependency issue.

**Solution:** Apply the same functional setState pattern if needed.

---

### Backend Tasks

#### Task 6: Add Database Indexes for User Lookups

**File:** `api/db/models.py`

**Problem:** Queries filtering by `user_id` and `movie_id` together are slow without composite indexes.

**Solution:** Add composite indexes to user-related tables.

**Example pattern:**
```python
from sqlalchemy import Index

class UserFavorite(Base):
    __tablename__ = "user_favorites"
    # ... existing columns ...

# Add at module level after class definition:
Index("idx_user_favorites_user_movie", UserFavorite.user_id, UserFavorite.movie_id)
```

**Tables to index:**
- `UserFavorite` - `(user_id, movie_id)`
- `UserRating` - `(user_id, movie_id)`
- `UserWatchlist` - `(user_id, movie_id)`
- `UserComment` - `(user_id, movie_id)`
- `UserRecommendationFeedback` - `(user_id, movie_id)`

**Verification:** Run `poetry run alembic revision --autogenerate -m "Add composite indexes"` and verify the migration looks correct.

---

#### Task 7: Create Combined User State Endpoint

**File:** Create `api/routers/users.py` (new file)

**Problem:** On login, the frontend makes 3 separate API calls to fetch favorite IDs, rating IDs, and watchlist IDs.

**Solution:** Create a single endpoint that returns all user state at once.

**Endpoint:** `GET /users/me/state`

**Response shape:**
```json
{
  "favorite_ids": [1, 2, 3],
  "ratings": {"1": 4.5, "2": 3.0},
  "watchlist_ids": [4, 5, 6]
}
```

**Steps:**
1. Create `api/routers/users.py` with the new endpoint
2. Add router to `api/main.py`
3. Reuse existing service functions from favorites, ratings, watchlist services

**Verification:** Call the endpoint with curl and verify it returns combined data.

---

#### Task 8: Parallelize Recommendation Zone Queries

**File:** `api/services/recommendations_service.py`

**Problem:** `get_home_recommendations()` fetches zones sequentially.

**Current code (lines ~50-67):**
```python
because_you_liked = await get_zone_because_you_liked(...)
hidden_gems = await get_zone_hidden_gems(...)
```

**Solution:** Use `asyncio.gather()` to fetch both zones in parallel.

```python
import asyncio

because_you_liked, hidden_gems = await asyncio.gather(
    get_zone_because_you_liked(...),
    get_zone_hidden_gems(...)
)
```

**Verification:** Add timing logs before/after and confirm total time is reduced.

---

#### Task 9: Reduce Queries in get_movie_by_id

**File:** `api/services/movie_service.py`

**Problem:** `get_movie_by_id()` (lines 336-429) executes 6+ separate database queries.

**Solution:** Use SQLAlchemy `selectinload()` to eager-load related data in fewer queries.

**Example pattern:**
```python
from sqlalchemy.orm import selectinload

query = (
    select(Movie)
    .options(selectinload(Movie.genres))
    .options(selectinload(Movie.credits))
    .where(Movie.id == movie_id)
)
```

**Note:** This task is more complex. Read the existing code carefully before changing.

---

## Task Assignment for Multi-Agent Work

Agents can work on these tasks in parallel:

| Agent | Tasks | Focus Area |
|-------|-------|------------|
| Agent A | 1, 2 | Component memoization |
| Agent B | 3, 4, 5 | Context optimization |
| Agent C | 6, 7 | Backend API/DB |
| Agent D | 8, 9 | Backend query optimization |

---

## Verification Checklist

Before merging, verify:

- [ ] Frontend builds without errors: `cd web && npm run build`
- [ ] Backend starts without errors: `poetry run uvicorn api.main:app`
- [ ] React DevTools shows fewer re-renders on interactions
- [ ] Network tab shows fewer API calls on page load (after Task 7)
- [ ] No new TypeScript or Python linting errors
