# PlateCoach — Frontend Architecture Proposal

**Recommendation:** focused refactor of the existing React/Vite app, preserving the current visual language, flows and functioning calculation/meal/workout components. Do not rebuild without implementation evidence that a refactor cannot satisfy the approved scope.

## Current assessment

`frontend/` is a React 18.3/Vite 5 app with functional onboarding/goal calculations, food quantity and nutrient aggregation, diary, recommendation-demo, progress/weight/workout UI, responsive CSS and Node unit tests. The state in `App.jsx` is persisted to browser `localStorage` (with legacy session-storage migration); this is browser-local, not authenticated, user-specific server persistence. The bundled recommender catalogue/values are explicitly synthetic and ranking is deterministic demo logic, not a trained model. There is no Supabase client, API repository, auth gate, backend integration, schema validation layer or generated API contract in the package. The UI and helper modules are reusable, but this is not release-ready for real users.

This updates the earlier repository assessment: the earlier Iteration 3 inventory predates the present localStorage, workout/weight UI and demo recommendation functionality. It remains correct about absence of authentication, server persistence, rights-cleared catalogue, data/model artifacts and trained recommendation model.

## Proposed application layers

```text
src/
  app/              router, auth boundary, app shell and error handling
  features/
    profile-goals/  setup, target history, deterministic target display
    nutrition/      food search, quantity, meal edit, diary, totals
    recommendations/ request/result schemas, explanation and feedback
    workouts/       session/exercise/set CRUD and history, isolated from ranker
    progress/       weight and nutrition history
    account/        export, delete, consent/notices
  data/             API repositories and DTO mapping; no component SQL/client
  domain/           pure validated calculations and shared date semantics
  components/       retained accessible design-system UI
```

Keep the approved current visual identity. Move application orchestration and persistence out of the monolithic `App.jsx` incrementally. Route/auth state is separate from domain records. Components show loading, empty, validation, offline and save-failure states; optimistic changes must roll back on failed writes. Local storage is limited to non-sensitive UI preferences/cache and drafts with explicit expiry; never treat it as canonical account data or store credentials/tokens unsafely.

### Client data-access boundary and TypeScript

- Every remote operation goes through feature service modules (for example `goalService`, `mealService`, `weightService`, `workoutService`, `recommendationService`, `accountService`). Components call these typed functions and do not import Supabase clients, address table names, write SQL or build authorization rules.
- Adopt TypeScript incrementally for new/refactored services, domain DTOs, validation schemas and API contracts. Generate API DTO types from FastAPI OpenAPI where practical. Existing JavaScript components remain until touched by scoped refactoring; no whole-app language conversion is required.
- TypeScript improves compile-time consistency only. Server runtime validation, verified identity, database constraints and RLS remain authoritative.

## Data and privacy behavior

- Auth-gate every signed-in application screen. On session load, hydrate user-owned profile/goals/meal/custom-food/weight/workout data, and scope fetches to the verified subject (with RLS as boundary). Clear account-specific memory/cache on logout/account switch.
- API/Data API repositories use typed request/response contracts. Service response is canonical for nutrition totals, target version, meal local date and recommendation metadata. Client-side calculations can give immediate preview but reconcile to canonical service output.
- Workout CRUD is a distinct feature repository and UI. The recommendation feature contract has no workout/recovery types/imports.
- Date widgets preserve local date; when a time is actually captured, carry IANA zone/offset metadata. Historical target version is displayed with historical charts.
- Privacy and consent controls are not implied by UI code. RG-04/05/06 approvals and separate real-user authorization govern activation.

## Extend/refactor/rebuild comparison

| Path | Benefit | Risk/cost | Recommendation |
|---|---|---|---|
| Direct extension | Lowest initial code churn | Keeps monolithic state and implicit contracts; auth/API and date semantics become entangled | Reject as final approach; use only incremental delivery steps |
| Focused refactor | Reuses functioning UI and calculations, establishes feature/data/auth boundary, preserves design | Requires migration tests and some structural work before integrating persistence | **Recommended** |
| Full rebuild | Fresh architecture and potentially clean typed flows | Rebuilds known working behavior, expands scope and regression risk; no evidence UI itself blocks requirements | Not recommended absent a specific blocking finding |

## Typed contracts decision

Use generated TypeScript API types from FastAPI OpenAPI for service boundaries, introduced incrementally. Keep existing JavaScript until a module is refactored; do not convert the UI wholesale. Require runtime server validation regardless of TypeScript; TypeScript is not a security boundary and cannot replace database/RLS validation.

## Accessibility and UI verification

Preserve keyboard/focus/modal behavior and responsive design. Future acceptance includes desktop/mobile viewports, horizontal overflow, safe-area bottom navigation, zoom, keyboard-only operation, error announcement and accessible names. Use Playwright for user journeys only after implementation authorization; no new visual redesign is proposed here.
