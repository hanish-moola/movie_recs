# React Webapp Migration Plan

## Purpose
Create a polished, maintainable React front end that cleanly separates UI, data access, and recommendation logic so we can add features quickly without rewrites.

## Guiding Principles
- Design for extensibility: stable APIs, typed data contracts, and modular UI composition.
- Keep the recommender system observable: surface inputs, outputs, and confidence signals in the UI.
- Favor clarity and performance: predictable data flow, caching, and pagination where needed.
- Ensure portability: minimal coupling to Streamlit assumptions and clear boundaries for future clients.

## Persona Notes
### ML Architect (Recommender Systems)
- Establish a clear contract for recommendation inputs (user context, filters, history) and outputs (ranked items, scores, explanations).
- Preserve model explainability hooks for UI: top features, similarity factors, or content-based tags.
- Instrument data drift signals at the API layer so the UI can reflect freshness and coverage (e.g., last model update, data snapshot).
- Plan for offline evaluation visibility (A/B setup later) by capturing feedback events in a consistent schema.

### SWE Architect (Webapp)
- Build a stable front end architecture with typed API clients, feature-based routing, and a component library.
- Enforce separation of concerns: UI components, API layer, state management, and analytics instrumentation.
- Add a robust local dev workflow (mock server or fixtures) so UI work continues without backend dependencies.
- Plan for testing: unit tests for logic, integration tests for flows, and visual regression for key pages.

## Target Architecture
- Front end: React + TypeScript.
- State/data: React Query for server state; lightweight local state with Zustand or React context.
- Styling: Tailwind or CSS Modules (prefer Tailwind if the app needs rapid iteration).
- Routing: React Router.
- Build: Vite.
- API layer: typed client (OpenAPI if available; otherwise hand-authored types).

## Phased Plan
### Phase 0: Discovery and Parity Audit
- Inventory Streamlit features, screens, and data flows.
- Identify must-have flows for parity (search, details, recommendations, filtering).
- Define v1 UX goals (fast, clean, minimal friction) and non-goals.

### Phase 1: Data Contract and API Layer
- Document endpoints and expected payloads (recommendations, movie details, search).
- Create typed API client and shared data models.
- Add mock fixtures for offline UI development.

### Phase 2: Front End Skeleton
- Set up React app scaffold, routing, and layout shell.
- Establish design tokens, typography scale, and spacing rules.
- Create reusable UI primitives (card, chip, rating, table, pagination).

### Phase 3: Core Screens
- Home: trending or featured recommendations.
- Search and results with filters.
- Movie detail page with metadata, cast, and similar recommendations.
- Recommendation panel with rationale/explanations.

### Phase 4: UX Polish and Performance
- Add loading/empty/error states per view.
- Implement skeletons and pagination/infinite scroll where applicable.
- Optimize images and bundle splitting.

### Phase 5: Observability and Feedback Loop
- Log user actions (views, clicks, filters, saves) via a consistent schema.
- Add a feedback component (like/dislike or “not interested”).
- Connect feedback events to backend for future model training.

## Success Criteria
- Feature parity with Streamlit app for core flows.
- Clear, typed API contracts with reusable models.
- Stable, testable UI architecture with documented conventions.
- Fast initial load and responsive interactions.

## Risks and Mitigations
- API instability: mitigate with versioned endpoints and typed client.
- Data quality gaps: surface data completeness and last-updated metadata in UI.
- Scope creep: enforce phase gates and v1 scope boundaries.

## Deliverables
- `docs/REACT_WEBAPP_PLAN.md` (this plan)
- React app scaffold under a new `web/` or `frontend/` directory.
- Shared API types and a basic UI component library.

