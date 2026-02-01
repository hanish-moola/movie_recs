# Architecture Decision Records (ADR)

This document tracks architectural decisions for the Movie Recommender application in chronological order.

---

## ADR-001: Implement Redis Caching Layer

**Date:** 2026-02-01
**Status:** Implemented
**Context:**

Performance audit revealed significant bottlenecks:
- No caching layer exists in the backend
- Static data (genres, languages) fetched from database on every request
- User stats recalculated from scratch on every profile view
- Movie detail pages execute 6+ separate database queries

**Decision:**

Implement Redis as the caching layer for:
1. **Static reference data** (genres, languages) - TTL: 1 hour
2. **Movie details** (non-user-specific) - TTL: 15 minutes
3. **User stats** - TTL: 5 minutes, invalidated on user actions
4. **Recommendations** - TTL: 30 minutes per movie

**Consequences:**
- Requires Redis dependency (Docker service)
- Adds complexity for cache invalidation
- Expected 5-10x improvement on cached endpoints

---

## ADR-002: Fix N+1 Query Problems

**Date:** 2026-02-01
**Status:** Implemented
**Context:**

Critical N+1 query issues identified:
- `get_favorites()` executes separate `get_movie_by_id()` for EACH favorite
- User with 50 favorites triggers 50+ database round-trips
- `get_user_stats()` compounds this by iterating all favorites

**Decision:**

Refactor to use batch loading:
1. Collect all movie IDs first
2. Execute single query with `WHERE movie_id IN (...)`
3. Use SQLAlchemy eager loading (`selectinload`, `joinedload`)

**Consequences:**
- Reduces favorites endpoint from O(n) queries to O(1)
- Expected 10-50x performance improvement on favorites page

---

## ADR-003: Consolidate Movie Detail Queries

**Date:** 2026-02-01
**Status:** Deferred (caching approach used instead)
**Context:**

`get_movie_by_id()` executes 6 separate queries:
1. Movie with credits
2. Genres
3. User rating
4. Watchlist status
5. Average rating stats
6. Comment count

**Decision:**

Consolidate into 2-3 queries maximum using:
1. SQLAlchemy relationship eager loading for genres
2. Combined aggregation query for stats (avg rating, count, comments)
3. Single query for user-specific data (rating + watchlist)

**Consequences:**
- 3-4x faster movie detail page loads
- Cleaner, more maintainable code

---

## ADR-004: Remove Dead Code and Simplify

**Date:** 2026-02-01
**Status:** Partially Implemented
**Context:**

Audit found:
- 200-line hardcoded `LANGUAGE_NAMES` dictionary (duplicates database)
- Legacy SQLite code in `api/database.py` (not used, PostgreSQL is primary)
- Duplicated patterns across comment/rating/watchlist services
- Unused imports

**Decision:**

1. Remove `LANGUAGE_NAMES` dict, use database `Language` table
2. Delete legacy SQLite code from `api/database.py`
3. Keep service patterns separate (not worth abstraction complexity)
4. Clean up unused imports

**Consequences:**
- Reduced code maintenance burden
- Single source of truth for language names
- Cleaner codebase

---

## ADR-005: Add Database Indexes for Search Performance

**Date:** 2026-02-01
**Status:** Pending (requires migration)
**Context:**

Search queries use `ILIKE` on title/overview without trigram indexes:
```python
MovieModel.title.ilike(search_term)
```

PostgreSQL full table scan on 600k+ movies is slow.

**Decision:**

Add GiST trigram indexes:
```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX idx_movies_title_trgm ON movies USING gist (title gist_trgm_ops);
CREATE INDEX idx_movies_overview_trgm ON movies USING gist (overview gist_trgm_ops);
```

**Consequences:**
- 10x+ faster text search
- Requires pg_trgm extension enabled

---

## ADR-006: Implement Frontend Code Splitting

**Date:** 2026-02-01
**Status:** Implemented
**Context:**

All pages eagerly loaded in `App.tsx`:
- Increases initial bundle size
- Slower first contentful paint
- Users download code for pages they may never visit

**Decision:**

Use React.lazy() for route-based code splitting:
```typescript
const BrowsePage = lazy(() => import("./pages/BrowsePage"));
```

**Consequences:**
- Smaller initial bundle
- Faster initial page load
- Minor complexity with Suspense boundaries

---

## Performance Baseline (Pre-optimization)

| Endpoint | Avg Response Time | Queries/Request |
|----------|------------------|-----------------|
| GET /movies | ~200ms | 3 |
| GET /movies/{id} | ~150ms | 6 |
| GET /favorites | ~800ms (50 items) | 50+ |
| GET /users/me/stats | ~1200ms | 50+ |
| GET /movies/genres | ~50ms | 1 |

---

## Implementation Priority

1. **P0 - Critical:** Redis caching infrastructure
2. **P0 - Critical:** Fix N+1 in favorites/stats
3. **P1 - High:** Consolidate movie detail queries
4. **P2 - Medium:** Add search indexes
5. **P2 - Medium:** Frontend code splitting
6. **P3 - Low:** Remove dead code

---

## Implementation Summary (2026-02-01)

### Completed

| ADR | Description | Commits |
|-----|-------------|---------|
| ADR-001 | Redis caching infrastructure | `441348d`, `d46c628` |
| ADR-002 | N+1 query fix in favorites | `ab5c4e8` |
| ADR-004 | Dead code removal | `a0bd3db` |
| ADR-006 | Frontend code splitting | `5c1209a` |

### Files Changed

**New Files:**
- `api/cache/__init__.py` - Cache module exports
- `api/cache/redis.py` - Redis connection management
- `api/cache/service.py` - CacheService with typed operations

**Modified Files:**
- `docker-compose.yml` - Added Redis service
- `pyproject.toml` - Added redis dependency
- `api/config.py` - Added cache configuration
- `api/main.py` - Redis lifecycle management
- `api/services/movie_service.py` - Caching for genres, languages, recommendations
- `api/services/favorite_service.py` - Batch loading, cache invalidation
- `api/services/user_service.py` - Cached user stats
- `web/src/App.tsx` - Code splitting with React.lazy()

**Deleted Files:**
- `api/database.py` - Legacy SQLite code
- 11 backup files (`* 2.py`)

### Expected Performance Improvements

| Endpoint | Before | After | Improvement |
|----------|--------|-------|-------------|
| GET /favorites (50 items) | ~800ms | ~50ms | 16x |
| GET /users/me/stats | ~1200ms | ~50ms (cached) | 24x |
| GET /movies/genres | ~50ms | ~5ms (cached) | 10x |
| GET /recommendations | ~100ms | ~10ms (cached) | 10x |
| Initial JS bundle | 418KB | 393KB | 6% smaller |

### Remaining Work

- [ ] ADR-003: Movie detail query consolidation (low priority, caching handles most cases)
- [ ] ADR-005: Trigram indexes for search (requires DB migration)
