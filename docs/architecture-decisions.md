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

---

## ADR-007: Embedding-Based Personalized Recommendations

**Date:** 2026-02-01
**Status:** Proposed

### Context

The current recommendation system uses genre-based similarity, which:
- Returns the same recommendations for all users viewing a movie
- Doesn't leverage the rich user interaction data we collect
- Doesn't use the existing movie embeddings infrastructure

We have significant infrastructure already in place:
- **Movie embeddings**: 384-dim vectors via `all-MiniLM-L6-v2` (pgvector)
- **User interactions**: Ratings (1-10), favorites, watchlist, comments
- **Analytics events**: Movie views, rating actions (via PostHog)
- **Rich metadata**: Genres, cast, keywords, overview text

### Goals

1. Personalized recommendations based on user taste profile
2. Efficient computation (avoid real-time heavy processing)
3. Graceful degradation for new/anonymous users
4. Explainable recommendations ("Because you liked X")

### Decision: Hybrid Recommendation Strategy

#### Phase 1: User Preference Vectors (Low Compute)

**Approach**: Compute a single 384-dim "taste vector" per user by aggregating movie embeddings they've interacted with.

**Signal Weighting** (explicit signals only - no new tracking needed):

| Signal | Weight | Rationale |
|--------|--------|-----------|
| Rating 9-10 | 1.0 | Strong positive signal |
| Rating 7-8 | 0.7 | Moderate positive |
| Rating 5-6 | 0.3 | Weak positive |
| Rating 1-4 | -0.5 | Negative signal (avoid similar) |
| Favorite | 0.8 | Strong intent signal |
| Watchlist | 0.4 | Interest but not confirmed like |

**User Taste Vector Formula**:
```
user_vector = normalize(Σ (weight_i × movie_embedding_i))
```

**Computation Strategy**:
- Compute on first request, cache in Redis (TTL: 1 hour)
- Invalidate on rating/favorite/watchlist change
- Store in `user_preference_vectors` table for persistence

**New Table**:
```sql
CREATE TABLE user_preference_vectors (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    preference_vector VECTOR(384),
    interaction_count INTEGER,
    last_computed_at TIMESTAMP,
    version INTEGER DEFAULT 1
);
```

#### Phase 2: Recommendation Generation

**For Authenticated Users**:
1. Get user's preference vector (from cache or compute)
2. Query movies using pgvector similarity:
   ```sql
   SELECT m.*, 1 - (e.embedding <=> $user_vector) as similarity
   FROM movies m
   JOIN movie_embeddings e ON e.movie_id = m.id
   WHERE m.id NOT IN (SELECT movie_id FROM user_ratings WHERE user_id = $user_id)
     AND m.id NOT IN (SELECT movie_id FROM user_watchlist WHERE user_id = $user_id)
   ORDER BY similarity DESC
   LIMIT 20;
   ```
3. Cache results (TTL: 30 min)

**For Anonymous/New Users** (fallback):
- Use current genre-based recommendations
- Or show "Popular in [detected genre preference]"

#### Phase 3: Contextual Recommendations (Future)

Add context-aware recommendations:
- "Because you rated X highly" → Similar to X
- "Trending in genres you like"
- "New releases matching your taste"

### Data Strategy: What Helps vs What Overcomputes

#### HIGH VALUE, LOW COMPUTE (Implement First)

| Data | Why Valuable | Compute Cost |
|------|--------------|--------------|
| **Existing ratings** | Strongest explicit signal | Already have |
| **Existing favorites** | Clear positive intent | Already have |
| **Movie embeddings** | Pre-computed, stored | One-time batch |
| **User preference vector** | Single vector per user | Compute once, cache |

#### MODERATE VALUE, MODERATE COMPUTE (Phase 2)

| Data | Why Valuable | Compute Cost |
|------|--------------|--------------|
| **Watchlist items** | Shows interest | Already have |
| **Rating timestamp** | Recent = more relevant | Simple decay function |
| **Genre affinity scores** | Explainable preferences | Aggregate from ratings |

#### LOW VALUE OR HIGH COMPUTE (Avoid/Defer)

| Data | Why Problematic | Alternative |
|------|-----------------|-------------|
| **View duration** | Requires new tracking, privacy concerns | Use explicit signals |
| **Real-time embedding search** | Expensive per request | Pre-compute, cache |
| **User-user similarity matrix** | O(n²) computation | Content-based only |
| **Full collaborative filtering** | Needs significant data | Start with content-based |
| **Comment sentiment analysis** | Complex NLP, sparse data | Use rating instead |

### API Design

**New Endpoints**:

```
GET /recommendations/personalized
  - Returns: Top 20 movies matching user taste
  - Auth: Required
  - Cache: 30 min per user
  - Fallback: Genre-based if no interactions

GET /recommendations/similar/{movie_id}
  - Returns: Movies with similar embeddings
  - Auth: Optional (personalizes if authenticated)
  - Cache: 30 min per movie

GET /users/me/taste-profile
  - Returns: User's top genres, avg rating, preference summary
  - Auth: Required
  - Cache: 1 hour
```

### Caching Strategy

```
┌─────────────────────────────────────────────────────────────┐
│                     CACHE HIERARCHY                          │
├─────────────────────────────────────────────────────────────┤
│ L1: Redis (hot data)                                        │
│   - user_pref:{user_id} → preference vector (TTL: 1hr)      │
│   - recs:personal:{user_id} → recommendations (TTL: 30min)  │
│   - recs:similar:{movie_id} → similar movies (TTL: 30min)   │
├─────────────────────────────────────────────────────────────┤
│ L2: PostgreSQL (warm data)                                  │
│   - user_preference_vectors table (persistent)              │
│   - movie_embeddings table (persistent)                     │
├─────────────────────────────────────────────────────────────┤
│ L3: Batch Jobs (cold compute)                               │
│   - Nightly: Recompute stale user vectors (>24hr old)       │
│   - Weekly: Refresh all embeddings if model changes         │
└─────────────────────────────────────────────────────────────┘
```

### Invalidation Rules

| Event | Invalidate |
|-------|------------|
| User rates movie | `user_pref:{user_id}`, `recs:personal:{user_id}` |
| User favorites movie | `user_pref:{user_id}`, `recs:personal:{user_id}` |
| User adds to watchlist | `recs:personal:{user_id}` |
| New movie added | Nothing (new movies get picked up naturally) |
| Embedding model change | All `user_pref:*`, all `recs:*` |

### Implementation Phases

**Phase 1 (MVP)** - 2-3 days
- [ ] Create `user_preference_vectors` table
- [ ] Implement preference vector computation
- [ ] Add `/recommendations/personalized` endpoint
- [ ] Add Redis caching with invalidation
- [ ] Fallback to genre-based for new users

**Phase 2 (Enhancement)** - 2-3 days
- [ ] Add `/recommendations/similar/{movie_id}` endpoint
- [ ] Add `/users/me/taste-profile` endpoint
- [ ] Implement "Because you liked X" explanations
- [ ] Add batch job for stale vector recomputation

**Phase 3 (Optimization)** - Future
- [ ] Add approximate nearest neighbor index (IVFFlat or HNSW)
- [ ] Implement A/B testing for recommendation quality
- [ ] Add feedback loop (did user engage with recommendation?)

### Consequences

**Positive**:
- Personalized experience without heavy computation
- Leverages existing infrastructure (embeddings, pgvector)
- Graceful degradation for edge cases
- Explainable recommendations

**Negative**:
- New table and cache keys to manage
- Cold start problem for new users (mitigated by fallback)
- Preference vector may not capture nuanced tastes

**Risks**:
- Embedding quality depends on movie overview text
- Users with few interactions get poor recommendations
- Cache invalidation complexity

### Metrics to Track

| Metric | Target | Measurement |
|--------|--------|-------------|
| Recommendation CTR | >5% | Clicks / impressions |
| Time to generate recs | <100ms | P95 latency |
| Cache hit rate | >80% | Redis stats |
| User satisfaction | Survey | Periodic feedback |

### Not Doing (Explicitly Deferred)

1. **Collaborative filtering** - Requires more user data, complex to scale
2. **Real-time learning** - Over-engineering for current scale
3. **Deep learning models** - Embedding model sufficient for now
4. **Implicit signal tracking** - Privacy concerns, explicit signals sufficient
5. **Social features** - "Friends also liked" requires social graph

---

## ADR-008: User Preference Vector Schema

**Date:** 2026-02-01
**Status:** Proposed
**Related:** ADR-007

### Context

To support ADR-007's personalized recommendations, we need to store computed user preference vectors efficiently.

### Decision

Add new table for user preference vectors:

```sql
CREATE TABLE user_preference_vectors (
    user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    preference_vector VECTOR(384) NOT NULL,
    interaction_count INTEGER NOT NULL DEFAULT 0,
    positive_count INTEGER NOT NULL DEFAULT 0,
    negative_count INTEGER NOT NULL DEFAULT 0,
    top_genres TEXT[], -- ['Action', 'Sci-Fi', 'Drama']
    avg_rating NUMERIC(3,2),
    last_interaction_at TIMESTAMP,
    computed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    version INTEGER NOT NULL DEFAULT 1
);

-- Index for checking staleness
CREATE INDEX idx_user_pref_computed_at ON user_preference_vectors(computed_at);
```

### Rationale

- **preference_vector**: Core embedding for similarity search
- **interaction_count**: Confidence indicator (more = better vector)
- **positive/negative_count**: Balance indicator
- **top_genres**: Explainability without recomputing
- **avg_rating**: User's rating tendency (harsh vs generous)
- **last_interaction_at**: Freshness check
- **computed_at**: Cache invalidation trigger
- **version**: Schema migration support

### Consequences

- Single row per user (efficient storage)
- Can compute taste profile without re-aggregating
- Supports "minimum interactions" threshold for quality
