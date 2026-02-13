# Architecture Decision Records (ADR)

This is the single source of truth for architecture decisions in this repo.
Each entry is back‑dated to when the decision first appeared in the codebase.

---

## ADR-001: React + Vite + TypeScript Frontend

**Date:** 2026-01-25
**Status:** Implemented

**Context:** We needed a modern, fast frontend with strong type safety and a clean dev workflow.

**Decision:** Use React with Vite and TypeScript for the web app in `web/`.

**Consequences:**
- Fast builds and hot reload.
- Typed UI contracts and safer refactors.
- Clear separation from backend services.

---

## ADR-002: React Router for Client Routing

**Date:** 2026-01-25
**Status:** Implemented

**Context:** The SPA needs multiple screens (home, browse, detail, profile, auth).

**Decision:** Use `react-router-dom` for routing.

**Consequences:**
- Standardized route structure and navigation.
- Enables code splitting by route later.

---

## ADR-003: React Query for Server State

**Date:** 2026-01-31
**Status:** Implemented

**Context:** We needed caching, pagination, and stable loading states in the frontend.

**Decision:** Use `@tanstack/react-query` for server state management.

**Consequences:**
- Consistent caching and refetch behavior.
- Simpler API usage across pages.

---

## ADR-004: PostHog for Analytics (Optional)

**Date:** 2026-01-25
**Status:** Implemented

**Context:** We want basic product analytics without tight coupling to one vendor.

**Decision:** Use PostHog JS when `VITE_POSTHOG_KEY` is configured, otherwise no‑op.

**Consequences:**
- Lightweight analytics that can be toggled by env.
- Local dev still logs events for debugging.

---

## ADR-005: FastAPI Backend

**Date:** 2026-01-31
**Status:** Implemented

**Context:** The system needs a production‑grade API for movies, users, and recommendations.

**Decision:** Use FastAPI as the backend framework.

**Consequences:**
- Typed request/response models with Pydantic.
- Async support for DB/cache layers.
- Built‑in OpenAPI docs.

---

## ADR-006: JWT Authentication

**Date:** 2026-01-31
**Status:** Implemented

**Context:** User‑specific data (favorites, ratings, watchlist) requires auth.

**Decision:** Use JWT‑based authentication for API access.

**Consequences:**
- Stateless auth for API requests.
- Requires token storage in the client.

---

## ADR-007: PostgreSQL as Primary Database

**Date:** 2026-01-31
**Status:** Implemented

**Context:** The app needs a relational store that can scale and handle search/joins.

**Decision:** Use PostgreSQL for movies and user interaction data.

**Consequences:**
- Strong relational querying and indexing.
- Works with pgvector and Redis caching.

---

## ADR-008: SQLAlchemy Async ORM

**Date:** 2026-01-31
**Status:** Implemented

**Context:** The API is async, and the DB layer should match that model.

**Decision:** Use SQLAlchemy async engine and sessions.

**Consequences:**
- Non‑blocking database access.
- Requires async‑aware patterns in services.

---

## ADR-009: Vector Embeddings in Postgres (pgvector)

**Date:** 2026-01-31
**Status:** Implemented

**Context:** We need semantic similarity for recommendation zones.

**Decision:** Store embeddings in Postgres using pgvector with `all-MiniLM-L6-v2` (384‑dim) as the baseline model.

**Consequences:**
- Embeddings live alongside relational data.
- Enables similarity search directly in SQL.

---

## ADR-010: HNSW Index for Vector Similarity

**Date:** 2026-01-31
**Status:** Implemented

**Context:** Brute‑force vector search is too slow for production use.

**Decision:** Use HNSW index (`vector_cosine_ops`) on embeddings.

**Consequences:**
- Fast approximate nearest‑neighbor search.
- Slightly more complex index setup.

---

## ADR-011: Redis Caching Layer

**Date:** 2026-02-01
**Status:** Implemented

**Context:** Performance bottlenecks existed for static reference data and recommendations.

**Decision:** Add Redis caching for genres, languages, movie details, and recommendations.

**Consequences:**
- 5–10x faster responses on cached endpoints.
- Adds Redis as a required service in dev/prod.

---

## ADR-012: Fix N+1 Query Patterns

**Date:** 2026-02-01
**Status:** Implemented

**Context:** Favorites and user stats were performing O(n) queries.

**Decision:** Batch load related data with `IN (...)` queries and eager loading.

**Consequences:**
- Large performance improvement on profile/favorites.
- Simpler service code paths.

---

## ADR-013: Trigram Indexes for Text Search

**Date:** 2026-02-01
**Status:** Pending

**Context:** ILIKE search was slow on large datasets.

**Decision:** Add `pg_trgm` and GiST trigram indexes on `movies.title` and `movies.overview`.

**Consequences:**
- Expected order‑of‑magnitude faster text search.
- Requires a DB migration and extension enablement.

---

## ADR-014: Frontend Code Splitting

**Date:** 2026-02-01
**Status:** Implemented

**Context:** Initial JS bundle size was larger than necessary.

**Decision:** Use route‑based code splitting with `React.lazy`.

**Consequences:**
- Faster initial load.
- Slightly more complex route setup.

---

## ADR-015: User Feedback Signals in DB

**Date:** 2026-01-25
**Status:** Implemented

**Context:** The recommender needs explicit and implicit feedback signals.

**Decision:** Store ratings (1‑10), watchlist, and comments as first‑class tables with API endpoints.

**Consequences:**
- Supports personalization and future model training.
- Adds more user‑data surfaces to secure and maintain.

---

## ADR-016: Retire Streamlit Frontend

**Date:** 2026-02-12
**Status:** Implemented

**Context:** The React app is now the primary frontend, and Streamlit was redundant.

**Decision:** Remove Streamlit code and focus the repo on FastAPI + React.

**Consequences:**
- Reduced maintenance burden and confusion.
- Streamlit dependencies and docs removed.

---

## Change Log

- 2026-02-12: Consolidated ADRs into this single, complete record.
