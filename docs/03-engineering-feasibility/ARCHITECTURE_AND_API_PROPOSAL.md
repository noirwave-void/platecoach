# Preliminary Architecture, Data Model and API Boundaries

**Status:** alternatives and conceptual proposal only; no schema/API/technology is approved.

## Architecture alternatives

### A — Managed Postgres/Auth with Python recommendation service

Browser client calls a managed Postgres/auth platform for scoped CRUD under database policies. A Python API handles recommendation requests and any privileged/model tasks, validating the session identity and deriving user scope from trusted claims. An offline Python pipeline builds versioned model artifacts. Static frontend, managed data/auth and Python service deploy independently. Add a durable queue only for jobs that need retries or exceed request time.

**Benefits:** relational records and RLS at the data boundary; reduces operational setup; Python remains the model environment. **Trade-offs:** multiple providers/processes; RLS and grants require expertise; platform coupling; separate API secrets/deployment.

### B — Python modular API owns all domain operations

Client talks only to FastAPI or Django API. API validates auth, authorizes every object/action, and accesses managed PostgreSQL. Recommendation module runs within the Python service initially, split later if resource isolation is needed. Background worker/queue is added only when justified.

**Benefits:** explicit domain boundary and Python/ML reuse; portability and easier centralized validation. **Trade-offs:** more auth, API, operations and security responsibility; DB role/pooling and service reliability must be owned by the team.

### C — Firebase client/functions plus separate Python model endpoint

Client uses Firebase Auth/Firestore and Security Rules for common workflows; Cloud Functions/Cloud Run handles privileged work; Python service serves the trained ranker.

**Benefits:** integrated client auth/storage/serverless workflow. **Trade-offs:** document denormalization for relational history, separate rule tests and billing analysis, plus Python model boundary. Evaluate only if owner/team capability favors Firebase.

No alternative is selected. Option A is the current candidate to validate; Option B is the control/portability alternative. The frontend remains undecided at G6.

## Preliminary user journeys

1. Register/verify or sign in; restore session; see loading/error states; log out and request reset.
2. Complete profile, goals, food preferences/restrictions and baseline; revise/export/delete profile.
3. Set nutrition target using the deterministic calculator with units/formula and estimate caveat.
4. Search verified catalog/custom foods; choose quantity; save date/meal; inspect daily and historical intake and source confidence.
5. Ask for next-meal candidates using remaining budget, meal occasion and preferences; inspect reason, portion/nutrient values, uncertainty and alternative; provide feedback.
6. Log workout with exercises/sets/reps/load/duration/RPE and muscle groups; review history/progression.
7. Submit optional self-reported soreness/fatigue/sleep; see bounded recovery/training suggestions and when evidence is insufficient.
8. Review body-weight and nutrition/training trends; correct or delete records.

## Preliminary entities and relationships

| Entity | Key relationships and fields (conceptual, not schema) |
|---|---|
| User/auth identity | Provider identity, account status, consent state; auth system remains undecided. |
| Profile | One per user; units, age/date-based age policy, height, goal, target weight, preferences; minimize sensitive profile collection. |
| Goal/target history | User-owned, effective dates, deterministic formula/version and calculated target; retain recalculation context rather than overwrite history silently. |
| Dietary rule | User-owned allergens, exclusions, preferences and confidence/source; unknown differs from safe. |
| Food/recipe | Source and license lineage, stable IDs, ingredients, serving/portion, cuisine/meal tags, availability/verification state. |
| Nutrient observation | Food/recipe reference, nutrient, value/unit/basis, preparation state, source/version/date, conversion method and confidence. |
| Meal and meal item | User/date/time/occasion; item reference or custom snapshot, amount/unit, nutrient snapshot and source; supports edits and historical totals. |
| Custom food | User-owned source/label entry, per-unit nutrient values, created/updated dates and verification note. |
| Workout session/exercise/set | User-owned session time/duration/notes/RPE; ordered exercise and set children with muscle group, reps, load, duration/drop flag. Parent-child ownership must be enforced in database/API. |
| Check-in / weight log | User/date, weight or self-reported sleep/fatigue/soreness values, units, timestamps and optional notes; avoid collecting more than used. |
| Recommendation request/exposure/feedback | User/context snapshot, eligible-candidate IDs, output/rank/reason codes, model version, timestamp, feedback; retention/consent bound. |
| Model artifact/version | Training-data manifest, license/allowed use, code/feature schema hash, split, metrics, deployment status and rollback reference. |

Avoid copying identity data to every table when ownership can be safely derived; where a `user_id` is duplicated for query/RLS performance, use composite foreign keys/triggers and tests to ensure child and parent belong to the same user.

## Preliminary API boundaries

API shape will be finalized after provider/auth selection. Domain boundary proposals:

- `POST /v1/recommendations/food` — authenticated; accepts current date/context, meal slot and constraints; derives user profile/history server-side; returns ranked eligible items, reason codes, nutrient provenance, model version, fallback status.
- `POST /v1/recommendations/{id}/feedback` — authenticated; feedback belongs to recommendation owner; idempotent event handling.
- `GET/PUT /v1/profile` and `GET/POST/PATCH/DELETE /v1/goals` — identity-scoped, schema-validated; profile sensitive fields excluded from ordinary logs.
- `GET/POST/PATCH/DELETE /v1/meals` and item operations — user/date scoped; server validates amounts and source; deterministic nutrient calculator remains separate from ML.
- `GET/POST/DELETE /v1/foods/custom` — user-owned custom data.
- `GET/POST/PUT/DELETE /v1/workouts`, nested exercises/sets; all parent and child authorization checks enforced.
- `GET/POST/DELETE /v1/check-ins` and `/v1/weight-logs` — date validation, idempotent same-day policy explicitly decided.
- `GET /v1/progress/summary` — derived from authenticated user's records with documented timezone/date window.
- Administrative model publish/retrain endpoints are not client-accessible; use offline trusted deployment/CI, never browser secrets.

If using Supabase CRUD rather than a fully custom API, treat table grants, RLS, RPCs, exposed views and service-role behavior as this API contract and test all access paths. Validate inputs server-side regardless of browser validation.

