# PlateCoach — Backend and API Architecture Proposal

**Status:** G6 design recommendation, not approved for implementation. API contracts remain anchored to `docs/04-requirements/API_CONTRACT_DRAFT.md`.

## Service boundaries

### Supabase platform surface (conditional recommendation)

- Auth: sign-up/login/reset/session/logout. Client keys are public identifiers only; secrets/signing keys stay server-side.
- Data API: profile, user food, weight and workout CRUD with the user's JWT and RLS; only narrowly required operations/grants exposed. Goal and meal writes are initiated by FastAPI after validation/calculation and forwarded to narrowly scoped `SECURITY INVOKER` RPCs using the same verified user's JWT, so RLS still enforces the actor.
- Postgres invoker RPC: atomic multi-row save for meals/workouts/sets; account export query assembly and deletion initiation; operations must be individually authorized and integration tested. No arbitrary SQL endpoint.

### FastAPI authentication and recommendation data access

- Require `Authorization: Bearer <Supabase access JWT>`. For asymmetric signing keys, verify signature against the configured project's `/.well-known/jwks.json`, selecting by `kid`, allow-listing supported algorithms and refreshing keys safely during rotation. Verify exact configured issuer, `aud` includes `authenticated`, `exp` (and `nbf` when present), `sub` is a valid user UUID, and role is authenticated. Fail closed with 401 on any failure; no body, query, path or header `user_id` is trusted. Supabase recommends asymmetric signing/JWKS; if legacy HS256 is still configured, validate with Supabase Auth's `/auth/v1/user` endpoint rather than distributing the legacy secret. Never decode without verification.
- After verification, create a request-scoped DB transaction using a dedicated `platecoach_recommendation_reader` role. The FastAPI server sets transaction-local verified JWT claims (including `sub`) and applies RLS; claims are parameterized, transaction-local, and cleared on commit/rollback before a pooled connection is reused. `auth.uid()`/RLS policies determine row visibility. Role is not table owner, has no `BYPASSRLS` and no membership allowing role escalation. FastAPI is the trusted identity broker for this role, so its credential and process require strict secret isolation and hardening.
- This DB role can `SELECT` only the allow-listed, `security_invoker` nutrition context views and minimal required underlying nutrition tables. It has no `USAGE`/`SELECT` grants on workout/recovery schemas, workout/weight/recovery tables or views, and cannot execute functions that read them. Default privileges are revoked and new tables/functions require explicit review. It has no write, schema-create, auth-admin, service-role or unrestricted credential. Keep its connection secret only in FastAPI server configuration; never expose it to the browser.
- FastAPI sends no client `user_id` into the DB query: it binds the verified JWT subject as RLS identity and derives the user-scoped rows through `auth.uid()`. RLS is defense-in-depth, not an application `WHERE user_id` substitute. A narrow nutrition view is `security_invoker=true`, not a privileged owner-executed view.

### FastAPI nutrition and meal application services

- `platecoach_domain` (Python package used by API/job code) is the single authoritative implementation of versioned goal-calorie/macro calculations, nutrient basis conversion and portion scaling, daily totals, and budget computations. The database stores source nutrient values with units/basis/provenance, and persisted goal versions and meal nutrient snapshots.
- Goal changes and meal create/edit/delete are submitted through authenticated FastAPI endpoints. The service derives owner from the verified JWT; validates request fields and current food-source eligibility; calculates nutrient snapshots and day totals; then writes the parent/item rows atomically through a constrained transaction/RPC. Database constraints enforce ownership links, numeric ranges, units/enums, local-date semantics, and immutable target history. Client preview values are never accepted as authoritative persisted values.
- For these writes FastAPI calls Supabase Data API using the verified user's JWT plus only the publishable API key, then invokes an allow-listed `SECURITY INVOKER` RPC. PostgreSQL executes as the authenticated user and enforces grants/RLS. No service-role credential is used for ordinary account-scoped writes or reads.
- Weight mutations go through the centralized weight service to Data API/RLS; database constraints enforce positivity, unit and one-row-per-user/local-date semantics. Workout aggregate saves go through the centralized workout service and a constrained invoker RPC with the user's JWT for atomic session/exercise/set writes; DB check/FK/RLS constraints independently reject invalid values or cross-owner child rows.
- User goals/target versions and canonical food/nutrient records live in PostgreSQL; meal logs and the per-meal nutrient snapshots also live there. Weight and workout records live in PostgreSQL and are accessed through their separate Supabase Data API/RLS surface (or corresponding scoped services). Database constraints and RLS enforce row ownership; workout-specific validation remains in the workout domain/API and DB constraints.
- The frontend uses centralized typed service/repository modules only. UI components do not instantiate database clients, issue SQL or call arbitrary tables. OpenAPI-derived TypeScript DTOs are incrementally added and paired with server runtime validation.

### FastAPI recommendation API

- Recommendation requests use the same verified-token flow and scoped DB role described above. The service derives account identity from verified `sub`; it never accepts caller-supplied identity as authority.
- Request schema allows date/local date, occasion, locale/units, target-ready/no-target state and explicit supported nutrition preferences/portion controls. Strictly reject workout, exercise, load, intensity, fatigue, soreness, recovery, sleep and body-weight fields.
- Fetch minimal nutrition context through the dedicated RLS-protected nutrition-only view: effective target version, logged nutrient totals for saved local date, explicit dietary restrictions/allergen exclusions, allowed preferences and permitted personal recommendation context. The DB role cannot query workouts or recovery tables even if endpoint code is changed accidentally.
- Retrieve only rights-cleared and currently eligible candidates. Apply deterministic hard exclusions, data-quality checks, portion limits approved under RG-01, target/no-target behavior and safe meal occasion constraints before model scoring.
- Call pinned model artifact and return candidate IDs, portion/basis, nutrient provenance, model/version or fallback state, concise reason codes, uncertainty/no-result status. No unsupported health, clinical or physiology inference.
- Log operational metadata without food text, measurements, tokens or direct user ID by default. Product analytics is separate and off by default.

## API surface (proposed, versioned `/v1`)

| Endpoint / operation | Role | Required behavior |
|---|---|---|
| Supabase Auth endpoints | identity | Auth provider owns credentials/session; app never stores raw password. |
| Data API tables/views | user CRUD | JWT subject + RLS, explicit allowlist, RLS tests. Workout data only through this authorized workout application surface. |
| `POST /v1/recommendations` | recommendation | JSON schema excludes workout/recovery; service derives nutrition context and returns ranked alternatives/explanation/version/fallback. |
| `POST /v1/recommendation-feedback` (optional release function) | feedback | Only if collection/purpose passes RG-05/owner authorization; user-owned, export/delete, not shared-model training. |
| invoker RPC `save_meal` / `save_workout` | transactional aggregate save | Atomic parent/child insert/update and owner checks; fail leaves no partial aggregate. Names/arguments finalized against schema. |
| invoker RPC `begin_export` / `begin_deletion` | lifecycle | Scoped, idempotent; export includes applicable records; deletion tombstone blocks stale jobs/reimports. Final contract after privacy review. |
| `GET /health/live`, `GET /health/ready` | operations | No personal data, separate liveness/readiness semantics. |

### Security and account-isolation acceptance tests

Before a provider-backed release, test using two synthetic accounts A and B and the actual grants/policies:

1. Missing, malformed, `alg=none`, bad-signature, unknown-`kid`, expired, not-yet-valid, wrong-issuer, wrong-audience, missing/invalid-sub and non-authenticated-role tokens receive 401 and cause no recommendation DB query.
2. A valid A token returns only A's goals, meal totals, preferences and candidate context. Injecting `user_id=B` in body/query/header is rejected or ignored; A can neither read nor mutate B rows.
3. Repeat as B in reverse, and verify database RLS denies direct select/update/delete and parent-child cross-owner attachment for every nutrition view/table.
4. As `platecoach_recommendation_reader`, query attempts against workout, weight and recovery tables/views fail with permission denied for both A and B identities. Verify role flags, membership, grants, default privileges and `security_invoker` view definition in migration tests.
5. Verify the recommendation endpoint and pipeline reject workout/recovery fields; inspect SQL/query plans and captured test statements to confirm no workout/recovery relation is referenced.
6. Run concurrent A/B requests through the same pooled connections and verify transaction-local identity is reset after success, error and cancellation; no cross-request claim bleed is possible.

Use no real-user records in these tests. Cross-account tests are release acceptance, not performed architecture evidence.

Exact route names, versioning and error envelope remain provisional until OpenAPI/contracts are produced during authorized implementation.

## Deterministic vs learned responsibilities

- Goal calculator (including formula version/decline path), item nutrient scaling, meal/day sum, local-date selection, budget computations and hard filters are deterministic and testable.
- Learned component only orders eligible candidates based on nutrition-related features and a rights-cleared trained model. It cannot create nutrient data, alter portions outside approved deterministic rule, bypass restrictions or change budget math.
- Cold-start/no model/no target/rights-excluded or no-fitting-candidate states are explicit. Deterministic fallback may be offered only with a clear `fallback` state; it is never called trained/personalized ML.

## Errors and reliability

Standard errors distinguish auth, validation, unsupported target, unavailable catalogue/model, no eligible item and upstream transient failure. For model/data failures, return no result or an explicitly labeled approved fallback; never silently send unfiltered results. Use request IDs, bounded timeout, retry only safe/idempotent reads, and do not retry writes without an idempotency key. Model API must be rate limited and reject oversized arrays/strings.

FastAPI's standard type hints support validation and OpenAPI docs ([official docs](https://fastapi.tiangolo.com/python-types/)). Supabase documents JWT signing keys/JWKS and claim verification ([signing keys](https://supabase.com/docs/guides/auth/signing-keys), [JWT verification](https://supabase.com/docs/guides/auth/jwts)), `service_role` bypass behavior and RLS ([RLS](https://supabase.com/docs/guides/database/postgres/row-level-security)), custom Postgres roles ([roles](https://supabase.com/docs/guides/database/postgres/roles)), and `security_invoker` views ([views](https://supabase.com/docs/guides/database/views)). Accessed 2026-11-20. No security implementation or external privacy/security review is claimed.
