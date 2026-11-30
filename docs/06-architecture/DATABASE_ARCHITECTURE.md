# PlateCoach — Database Architecture Proposal

**Status:** G6 owner-approved platform direction: Supabase PostgreSQL/Auth with RLS, plus Supabase Storage only for permitted assets where needed; FastAPI owns authoritative nutrition calculations and recommendation APIs. No project has been provisioned and remote/provider/region use remains subject to its documented gates and owner authorization. Requirements source: `docs/04-requirements/DATABASE_SCHEMA_PROPOSAL.md`, DATA requirements and approved OD-18 semantics.

## Data store decision

Use Supabase PostgreSQL as the canonical application database for user records, the rights-cleared food/recipe catalogue and provenance, target versions, dated nutrition history, weight and workouts. Supabase Auth is the identity authority; account-owned rows reference its user subject and are protected by grants and RLS. Keep shared licensed catalogue records separate from private per-user records and user-entered custom foods. Supabase Storage may hold food images or other assets only when needed and permitted; PostgreSQL stores their metadata, source rights and provenance. Do not create another authoritative application database. Synthetic fixtures belong only in isolated development/testing and must never be promoted as production catalogue records.

## Logical entities

| Entity | Purpose and keys | Ownership / important rules |
|---|---|---|
| `profiles` | one account profile per `auth_user_id`; units, locale, current timezone, 18+ eligibility result/status (minimal) | unique user ID; no unnecessary DOB/document; age mechanism under RG-06 |
| `goal_versions` | versioned goal/formula and target outputs, source input snapshot, `effective_from`, optional `effective_to`, local zone context | account owned; immutable historical version; corrections append/audit; not retroactively rewrite meal history |
| `food_sources` / `data_manifests` | source, version, source URL, license/use rights by purpose, acquired time, checksum, review status | operator-controlled; only rights-cleared status may supply release candidate data |
| `foods` / `nutrient_observations` | stable source food IDs, locale/names, preparation state, nutrient value/unit/basis/provenance/version | shared licensed data; store nutrient basis (e.g. per 100g/per serving), preparation, transform and quality status; unknown remains unknown |
| `recipes` / `recipe_ingredients` | source recipe, occasion/cuisine tags, ingredient references and quantities/yield | immutable/versioned source row; recipe/ingredient rights separately cleared; missing yield or conversion uncertainty disclosed/excludes strict budget claims |
| `custom_foods` | user-created value/serving and origin/source info | owner-private; entered values never appear verified; each row has user ID |
| `meal_entries` / `meal_items` | user meal occasion, saved local date, optional UTC instant/zone/offset/local wall time, item quantity/unit and nutrient snapshot | owner-private; child FK includes owner key to prevent cross-owner parent attachment; actual day totals use saved `local_date`; entries counted exactly once |
| `weight_logs` | local date and kg/unit, audit timestamps | unique `(user_id, logged_date)` current value; explicit edit/replace; optional cadence; no app-access gate |
| `workout_sessions` / `workout_exercises` / `workout_sets` | workout date/optional time, exercise, ordered set/reps/load/drop flag, optional duration/RPE | owner-private with composite owner/parent FKs; available CRUD/history/export/delete; no check-in table in R1 |
| `occasion_allocations` | optional per-occasion user kcal distribution | distinct from target; can decline; sum cannot exceed daily target; unallocated allowance remains unassigned |
| `recommendation_feedback` | optional explicit useful/skip feedback linked to recommendation exposure | owner-private, purpose/consent aware, retained/deleted by lifecycle; not shared-model training input in Release 1 |
| `model_versions` | model ID, artifact hash/version, input feature schema, non-personal training manifest, metrics, acceptance/promotion/rollback state | system-controlled, no user-identifying lineage; only accepted version can serve |
| `deletion_jobs` / lifecycle outbox | idempotent export/delete state and stale-job suppression | minimal owner reference, state, retries, tombstone; never become recommender features |

Recovery check-in entities are deferred. Recommendation exposures should be minimized, purpose-tagged and only collected after required authorization; no first-party user events/personals are shared-model training data in Release 1.

## Ownership and database security

- Every account-owned row has `user_id NOT NULL`; policy is operation-specific for select/insert/update/delete using authenticated subject. Verify grants and policies together. No anonymous access to private data.
- Ordinary signed-in CRUD uses Supabase Data API with the user's Supabase JWT; PostgreSQL `authenticated` role grants and `(select auth.uid()) = user_id` RLS policies both apply. Index policy filters. Never authorize by client body `user_id`.
- FastAPI first verifies Supabase access JWT signature, issuer, audience, expiry, and subject. It derives the subject only from verified `sub` and begins a transaction using a dedicated `platecoach_recommendation_reader` role. The service passes verified claims as transaction-local RLS context; RLS policies still constrain `user_id` to `auth.uid()`. Claims and transaction state must be cleared on commit/rollback before pooled connection reuse. The DB role credential is held only by FastAPI, is not a Supabase `service_role`/secret key, does not own tables, cannot bypass RLS or escalate roles, and can only select approved nutrition views and required nutrition tables.
- The recommender role has no grants on workout/recovery schemas, workout/weight/recovery tables, or views; cannot execute functions that read them; and has no mutation, auth-admin, schema-create or broad table privileges. Default privileges are revoked and reviewed. The nutrition context view is `security_invoker=true`, contains no workout/weight/recovery relation, and is protected by underlying RLS. Avoid `SECURITY DEFINER` recommender views/functions.
- The API role is a trusted identity broker for its narrowly granted read surface: a compromised FastAPI process/credential could set another user subject, so secret isolation, no public DB access, runtime hardening, query audit and alerting remain security requirements. Database grants still ensure that this trust does not extend to workouts/recovery or unrestricted tables.
- For parent/child records, use composite uniqueness/FKs such as parent `(id,user_id)` and child `(parent_id,user_id)` so a child cannot attach to another account's parent. Avoid mismatched duplicate owner references.
- Use least-privilege database roles; revoke unused defaults. Do not use an unrestricted `service_role`/BYPASSRLS credential for ordinary recommender reads; no service-role credential belongs in the browser or recommender runtime.
- Add pgTAP/API integration tests for synthetic accounts A/B and anon, every CRUD operation, RPC, parent-child attachment, export/delete, invalid/expired/wrong-issuer/wrong-audience JWTs, user_id spoof attempts, denied workout/recovery relations, invoker views and pooled-claim cleanup after success/failure/cancellation. Verify grants as well as policies. These tests are future acceptance and have not been run.

## Authoritative data and calculation ownership

| Domain | Authoritative location and rules |
|---|---|
| Calorie and macro calculations | Versioned deterministic Python domain package used by FastAPI. Inputs, formula version and outputs are validated server-side and saved to immutable/effective-dated `goal_versions`; client values are previews only. RG-02 still blocks production use until review. |
| Food nutrient records | PostgreSQL catalogue tables with source, rights status, units, nutrient basis, preparation/portion and provenance/version. User-created food records are owner-scoped and distinctly marked unverified. |
| Portion scaling | Same Python domain package, using stored source basis/portion definitions and explicit units. FastAPI computes authoritative per-meal nutrient snapshots; database stores snapshots and integrity constraints. |
| Meal logging and validation | Authenticated FastAPI meal application service validates IDs, quantities, units, dates and eligible food provenance, computes nutrient snapshots/totals and persists meal + items atomically through a constrained `SECURITY INVOKER` RPC called with the verified user's JWT. PostgreSQL grants/RLS enforce row/parent ownership plus numeric and structural invariants. Never trust client-supplied nutrition totals. |
| User goals and historical targets | PostgreSQL `goal_versions` is the durable source of truth; FastAPI calculates new versions and stores formula version, inputs, outputs, effective dates and audit correction links. Historical views use the then-effective version. |
| Weight records | PostgreSQL `weight_logs`; centralized weight service uses authenticated Data API/RLS, with DB positivity/unit/date/unique-user-date constraints. UI is not the source of truth. |
| Workout records | PostgreSQL workout tables; separate workout service uses user-JWT/RLS CRUD and constrained invoker RPC for atomic parent/child writes; DB check/FK/ownership constraints independently validate records. Recommender DB role has no grant or view path to these tables. |

The frontend must use centralized typed service/repository modules for all remote data access; components cannot query database tables directly. FastAPI runtime schemas validate all writes regardless of TypeScript types. Weight/workout records remain separately accessible and exportable/deletable.

## UTC, IANA zones and historical semantics

- For timed events, persist canonical `occurred_at timestamptz` in UTC, `event_timezone` as an IANA zone, `utc_offset_seconds` resolved at event time, and entered local wall time only if needed for audit/display. Validate offset/zone consistency.
- Meals have a required local calendar date (OD-18: saved `local_date`), which is the date key for daily nutrition. Changing a profile timezone does not rebucket old rows. Date-only entries do not receive fake midnight instants.
- Repeated DST local times require explicit offset/occurrence; nonexistent DST times are rejected. Use timezone database rules, not fixed offsets.
- Weight is date-only by default and unique per user/local date; explicit update/replace controls current value. Workout date-only when no time was recorded; do not fabricate time.
- `goal_versions` are effective-dated; historical summaries use the version effective for the historical date/time and retain the formula/version and target inputs needed to explain outputs. Corrections are explicit and audit logged.

## Deletion, export, retention and model separation

Export is a schema-reviewed per-user snapshot across profile, goal history, meals/items, custom food, preferences/occasion budgets, weight, workouts/exercises/sets, feedback and other applicable accessible personal records. Delete/withdraw operations cover these rows, linked personal features, queued tasks and derived user-linked data; idempotent jobs must suppress re-import/retry after tombstone. Backups are not promised to erase immediately; disclose actual provider expiry only after verification. These behaviors are blocked for real-user production use until RG-04/05/07 and separate owner authorization. Release 1 personal events remain out of shared model training; no retraining is needed to satisfy deletion because those events never entered that model.

## Indexing, scale and migration practice

Index `(user_id, local_date)` on meals; `(user_id, logged_date)` on weight; `(user_id, occurred_at)` when timed history query needs it; and owner/date or owner/parent fields used by policies. Use unique constraints for provider subject and daily weight. Paginate user histories and keep catalogue search separate from user logs. Add indexes only to actual query patterns; capture `EXPLAIN` when catalog size warrants it.

Use ordered, reviewed SQL migrations. Each migration includes schema, constraints, grants and RLS policies; CI creates a clean database, applies all migrations, runs constraints and `supabase test db`/pgTAP, and checks down/restore strategy. The existing migration is unverified and must be reviewed/replaced as needed; do not apply it blindly.

## Provider comparison

- Supabase PostgreSQL: best current fit for SQL/RLS + integrated identity; Free has 500 MB database, pausing and no automatic backup; paid production price/region/terms need RG-07.
- Independent PostgreSQL such as Neon/Render plus API-owned auth: more portable/data-control, but adds auth, authorization and lifecycle operations; free tiers are not automatic backup/production evidence.
- Firebase Firestore: document model can store whole meal/workout aggregates but duplicates relational references, complicates cross-entity integrity/history exports and makes security rules/test discipline crucial. Not preferred for this domain unless owner/team preference or measured workload changes the fit.

Sources: [PostgreSQL RLS/Supabase grants guidance](https://supabase.com/docs/guides/database/postgres/row-level-security); [Supabase backup and free plan limits](https://supabase.com/docs/guides/platform/backups); [Firebase Firestore quotas](https://firebase.google.com/docs/firestore/pricing). Checked 2026-11-20.
