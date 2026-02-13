# Recommendation Zones Plan (Because You Liked + Hidden Gems)

This plan is written for junior engineers to implement two personalized home page zones in parallel.

Zones:
- Because You Liked (embedding similarity to a user seed movie)
- Hidden Gems (user-genre affinity + low popularity)

---

## Project Goals
- Add two personalized zones that show explainable recommendations.
- Keep a clear API contract and typed frontend integration.
- Enable parallel work with minimal cross‑team blocking.

---

## Best Practices (Follow These)
- Keep API contract stable and versioned in this doc.
- Always include `zone_id`, `zone_title`, and `reasons[]` for explainability.
- Avoid duplicates across zones in a single response.
- Respect empty/cold‑start behavior (fallback to trending or genre picks).
- Implement caching for zone responses (same TTL for both zones).
- Include a `seed` object in responses to make debugging reproducible.

---

## Shared Contract (Read First)
See: `/Users/hanish/Desktop/workspace/movie_recs/docs/recommendation_zones_contract.md`

---

## Task Lists (Parallel Workstreams)

### Track A: Backend - Because You Liked (Embeddings)
Owner: Backend Agent A

1. Data + Query
1. Confirm `movie_embeddings` table exists and populated.
1. Add SQL query to compute vector similarity for a given `movie_id`.
1. Ensure results exclude the seed movie and respect `limit`.

2. Service Implementation
1. Add `get_zone_because_you_liked(user_id, limit)` in `/Users/hanish/Desktop/workspace/movie_recs/api/services/recommendations_service.py` (new file if needed).
1. Pick seed movie:
   - Use last high rating or last favorite (highest priority).
   - If none, return `fallback` zone with `reason="cold_start"`.
1. Return a list of movies + `reasons[]` that references the seed title.

3. Endpoint
1. Add `/recommendations/home` endpoint in `/Users/hanish/Desktop/workspace/movie_recs/api/routers/recommendations.py`.
1. Make sure it can return multiple zones in one response.
1. Add caching (e.g., 15–30 minutes) keyed by user_id.

4. Tests
1. Unit test for “no seed data” path.
1. Unit test for “seed chosen from favorite”.
1. Integration test for `/recommendations/home` response schema.

Status updates: Use the template in the bottom of this doc.

---

### Track B: Backend - Hidden Gems
Owner: Backend Agent B

1. Data + Query
1. Define “Hidden Gem” criteria:
   - Popularity threshold (e.g., bottom 40% percentile).
   - Minimum quality threshold (e.g., rating >= 6.5 if available).
1. Compute user top genres based on:
   - Favorites and ratings.
   - Weight recent actions more if timestamps exist.
1. Query movies matching these genres with low popularity.

2. Service Implementation
1. Add `get_zone_hidden_gems(user_id, limit)` in `/Users/hanish/Desktop/workspace/movie_recs/api/services/recommendations_service.py`.
1. Include explainability:
   - “Hidden gem in your favorite genre: {genre}”
1. If no user genres, fall back to global hidden gems.

3. Endpoint Integration
1. Wire into `/recommendations/home` with `zone_id="hidden_gems"`.
1. Respect global de‑duplication across zones.

4. Tests
1. Unit test: no favorites/ratings -> fallback list.
1. Unit test: user with clear top genre returns that genre.

Status updates: Use the template in the bottom of this doc.

---

### Track C: Frontend - Zones UI + API
Owner: Frontend Agent C

1. API Client
1. Add `getHomeRecommendations()` in `/Users/hanish/Desktop/workspace/movie_recs/web/src/api/movies.ts`.
1. Define types for `RecommendationZoneResponse` in `/Users/hanish/Desktop/workspace/movie_recs/web/src/types.ts`.

2. UI
1. Create `HomeRecommendations` component to render zone sections.
1. Render title + reason chips under each movie card (use `reasons[]`).
1. Handle empty/cold‑start states (show fallback message).

3. Integration
1. Replace static zones in `/Users/hanish/Desktop/workspace/movie_recs/web/src/pages/HomePage.tsx` with dynamic zones.
1. Ensure loading states match existing visual style.

4. Tests
1. Add simple UI test for rendering zones and reasons (if test framework present).

Status updates: Use the template in the bottom of this doc.

---

## Coordination Notes
- Backend agents must agree on the final response schema in the contract doc.
- Frontend should block on contract only, not on backend implementation.
- Use de‑duplication across zones in the backend (avoid repeated movies).
- Explicitly log `zone_id`, `seed`, and `reason` fields for debugging.

---

## Status Update Template (Post Daily)
Copy/paste in PRs or team channel:

```
Agent:
Track:
Status: (Not Started | In Progress | Blocked | Done)
What I did:
- 
What I need:
- 
Risks:
- 
Next:
- 
```

