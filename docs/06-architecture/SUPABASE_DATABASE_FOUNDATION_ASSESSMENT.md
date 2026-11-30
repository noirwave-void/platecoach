# Supabase Database Foundation Assessment

**Updated:** 2026-11-27  
**Task:** Hosted Supabase development preparation and forward-only database correction  
**Branch/status:** `fresh-main...origin/fresh-main [ahead 1]`, with many modified and untracked files already present. Status was read using a one-command `safe.directory` override; no Git config was changed.  
**Execution boundary:** No hosted SQL, migration, repair, data upload, frontend connection or deployment was performed.

## Remote versus local state

| Surface | Finding | Evidence status |
|---|---|---|
| Repository migrations | `202611050001_phase2_schema.sql` and `202611220001_food_catalog.sql` are present. New corrective draft: `202611270001_secure_database_foundation.sql`. | Direct local file inspection. The original files were not modified. |
| Hosted project candidates | The dashboard organization list showed a lowercase `platecoach` project with a `main PRODUCTION` branch and a title-case `PlateCoach` project that was paused. Neither entry was labeled “Dev.” | Read-only dashboard inspection on 2026-11-27; project identity/target remains ambiguous. No project was resumed or changed. |
| Lowercase `platecoach` migration/schema state | Its migration page displayed “Run your first migration”; the Table Editor showed **0 tables in `public`**. | Direct dashboard observation. It identifies itself as production, so it was not treated as the intended Dev project. This is not evidence about the paused project. |
| Title-case `PlateCoach` migration/schema state | The project was paused; database controls were disabled. | Direct dashboard observation. Migration history and schema could not be opened/read. Do not assume it is the owner-reported Dev project without confirmation. |
| CLI/config | `supabase` command and `supabase/config.toml` are absent. | Local environment inspection. A temporary official npm CLI invocation (`npm exec --yes --package supabase -- supabase --version`) stalled without output and was cancelled; it created no cache/config and did not modify project manifests. No project reference or secret was available in the repository. |
| Existing local Supabase data | No local Supabase database was started or queried. | Docker/WSL remain unavailable and were not installed or started. |

Supabase documents `supabase migration list --remote` as the read-only history comparison; it requires a linked project and a database password or connection credentials. Do not run `db push`, `migration repair`, `db reset`, or `db pull` as part of history inspection. See the official [migration list reference](https://supabase.com/docs/reference/cli/supabase-migration-list) and [CLI installation guide](https://supabase.com/docs/guides/local-development/cli/getting-started). A local Supabase stack requires a Docker-compatible runtime on Windows; CLI installation alone does not start it.

## Migration defects and corrective draft

### Existing Phase 2 migration

The original `202611050001_phase2_schema.sql` defines profiles, custom foods, JSONB meals, weight logs, and workout parent/child tables. Its owner policies compare the current JWT subject to each row's `user_id`, but it does not meet the approved database contract:

- `age > 0` does not enforce 18+ eligibility.
- Meal nutrition is an unvalidated JSONB payload that authenticated users can write directly.
- Workout exercise/set foreign keys do not bind the child owner to the parent owner.
- Meal dates default from the database calendar; there are no explicit event-zone or effective-dated target records.
- Owner policies default to `PUBLIC` rather than naming `authenticated` explicitly.

### Existing food catalogue migration

`202611220001_food_catalog.sql` creates source/version/catalogue relations, an approved read policy for source rows, and a `NOLOGIN`/`NOINHERIT`/`NOBYPASSRLS` staging role. Its published child-read policies do not all restate source approval. The role setup does not establish a dedicated login boundary or audit effective grants and object access for pre-existing role state.

### New forward-only migration

`202611270001_secure_database_foundation.sql` is additive/corrective and deliberately leaves both earlier migrations byte-for-byte untouched. It is not applied or runtime-validated.

It currently specifies:

- Validated 18+ profile check requiring a versioned self-attestation timestamp; no date-of-birth field. Each user-owned record also references an eligible profile, so users cannot create tracked rows before profile setup.
- Validated `(session_id, user_id)` and `(exercise_id, user_id)` workout foreign keys, plus profile-owner foreign keys for user tables. Existing mismatched rows make the migration fail closed instead of being grandfathered.
- Normalized `meal_items` linked to meal owner and either a catalog version or custom food, with quantity and nutrient snapshots. The legacy `meals.items` JSON is retained and marked non-authoritative. Authenticated clients cannot write meals/items; the FastAPI nutrition writer is the only application write role.
- Effective-dated target versions with stored formula version, local effective date, IANA timezone, calorie/macro targets, and separately stored sensitive calculation inputs. Application-role permissions allow target/input inserts but not updates or deletes; auth/profile deletion cascades remain available.
- Explicit local meal/workout dates and timezone snapshots, optional exact UTC event instants (`timestamptz`), and offset consistency checks. Legacy rows with unknown zones are preserved without guessing and still require a reviewed backfill before any full constraint validation.
- Explicit `rights_status = 'approved'` in each catalogue read policy.
- A `NOLOGIN` catalogue staging group role plus a separate, non-inheriting login role whose only membership is the staging group. The login must explicitly `SET ROLE` for the staged catalogue operation. No password is embedded or set.
- Role-attribute, membership, ownership, effective table/column grants, RLS-owner predicate, view/materialized-view, SECURITY DEFINER function/trigger, and protected-table access assertions.

### Important service dependency

The migration makes the FastAPI nutrition writer the only application role permitted to persist meal-item nutrient snapshots. It does not independently derive the nutrition values in PostgreSQL. FastAPI must calculate and validate every item from an approved source/portion or user-entered custom-food basis before writing; arbitrary client-provided nutrient totals must never be accepted. The current recommendation API remains a 503 and no meal-write API has been implemented. This is a service implementation dependency, not a verified end-to-end calculation.

Legacy JSON meal items are preserved because their schema is not documented well enough to convert without assumptions. The new service must read normalized `meal_items` only. Existing profiles without a valid 18+ attestation or any user-owned rows without a profile will make the corrective migration fail; do not insert fabricated attestations or silently delete legacy data.

## Tests and actual results

- Added `backend/tests/test_secure_foundation_migration.py`: **10 passed** with `venv/Scripts/python.exe -m pytest -p no:cacheprovider backend/tests/test_secure_foundation_migration.py -q`.
- Added `supabase/tests/secure_foundation_ownership.sql`, a rollback-only, synthetic fixture for a **disposable local Supabase database only**. It covers two-account row isolation, cross-owner workout and meal-item foreign keys, direct-client meal write denial, recommender protected-table denial, catalogue source approval, and transaction-local JWT claim cleanup.
- The SQL integration script was **not executed** because Supabase CLI/local database tooling is unavailable. No RLS, grants, constraints, role flags, or JWT claims have been runtime-verified.
- Full backend test collection was attempted with `venv/Scripts/python.exe -m pytest -p no:cacheprovider backend/tests -q`; collection failed because the existing venv lacks `psycopg` and `jwt`. No packages were installed.

## Remaining blockers and exact next actions

1. Complete the owner-controlled dashboard sign-in handoff and confirm the visible project reference and migration history. The owner-reported “none applied” status is not yet independently verified.
2. Install/use the official Supabase CLI locally (CLI commands do not require Docker unless starting the local stack), then perform only `supabase migration list --remote` after the project is linked. Enter any required access token/database password interactively or through a short-lived process environment; do not paste it in chat, put it in `.env.example`, or commit it. Record the exact output.
3. If the remote history differs from repository history, stop. Do not repair or apply migrations. Reconcile the remote schema/history first through a separate authorized review.
4. Before any future database change, test the migration chain on a disposable local Supabase stack and execute both `supabase/tests/secure_foundation_ownership.sql` and the recommender role/denied-query audit. The local Supabase stack on Windows requires a container runtime; do not install/start Docker or WSL without separate approval.
5. Resolve any migration/runtime failures. In particular, verify Postgres-version support for column-list `ON DELETE SET NULL`, role creation privileges, inherited/public grants, old-row eligibility attestation, legacy timezone handling, and Supabase JWT claim behavior.
6. Implement FastAPI authoritative goal/meal service calculations, transaction-scoped user claims and pool cleanup tests. Do not connect the frontend yet.
7. Keep R-45 open until actual PostgreSQL ownership, role flags/membership, effective grants, RLS, indirect paths, cross-user isolation, denied queries and pooled-connection cleanup all pass. RG-01–RG-07 remain pending.

No hosted database change, production data, paid service, deployment, frontend change, or M1 work occurred.

## Follow-up — database and ML readiness — 2026-11-27

### Read-only remote check

The signed-in Supabase dashboard organization page listed two PlateCoach-named projects. The lowercase `platecoach` project identified its branch as `main PRODUCTION`; its migrations view showed the first-migration prompt and its `public` Table Editor showed zero tables. Because it is explicitly production, it was not treated as the Dev target. The title-case `PlateCoach` project was paused, and the database controls were disabled, so its migration history and schema could not be inspected. Neither project was labeled “Dev.” No SQL editor, CLI command, query, pause/resume action, migration repair, migration, or data upload was used.

**Remote-versus-local conclusion:** the owner-reported Dev project's migration history and schema are still unverified. The earlier owner report of “no migrations applied” remains owner-reported only; the empty production project's state cannot be substituted for it. The exact Dev project must be identified and made available by the owner before continuing read-only inspection. Do not start/resume a project or select the production project on the owner's behalf.

### Added local schema and ML contracts

- Added `supabase/migrations/202611270002_recommendation_events_and_preferences.sql`, a forward-only local draft depending on the 202611270001 draft. It adds owner-scoped food preferences, served-slate impression metadata, per-candidate rank/catalogue source versions, and append-only explicit feedback actions. It records the model version/feature schema/catalogue manifest, uses RLS and composite ownership FKs, and does not make workout/weight/recovery grants to the recommender role.
- Eligibility is derived from the preceding constrained age plus versioned adult-attestation profile data; no DOB or redundant mutable eligibility flag is introduced. Recipes, ingredients, workouts, goals, normalized meal snapshots, catalog provenance, local dates, UTC instants and IANA zones are covered by the existing local migration chain/documentation.
- Added `docs/06-architecture/SUPABASE_SCHEMA_FOUNDATION.md` with the ER diagram, authority boundaries and remote/local assessment; added `RECOMMENDATION_DATA_CONTRACT.md` with nutrition-only features, deterministic pre-ranking eligibility, ranking/request/output contracts, event meanings and no-negative-from-ignoring semantics.
- Audited UCI Recipe Reviews and User Feedback #911 using the official UCI metadata page. UCI reports 18,182 instances, 15 features, CC BY 4.0, explicit 1–5 stars with zero meaning no rating, and review/user/recipe metadata. Its documented schema has no nutritional composition, ingredients or portions and covers a top-100 list; source-provenance, privacy and underlying content rights remain to be reviewed. It is an experimental candidate only, not selected or sufficient alone for PlateCoach's production nutrition ranker. The CSV was not downloaded and no data/model metrics were generated.

### Verification and current blockers

- The rollback-only SQL fixture now covers two-account preference/impression/candidate/feedback isolation in addition to the earlier meal/workout/catalog checks. It is still **not executed**; no PostgreSQL/Supabase runtime test or hosted query occurred.
- Added `backend/tests/test_recommendation_contract_migration.py` and expanded the fixture with synthetic definer-context/nested workout-recovery views and a SECURITY DEFINER RPC that the recommender must be denied. Focused static/adapter contract tests passed **31/31**; full `pytest` collection failed due missing `psycopg`, missing `jwt`, and `platecoach_catalog` not on the root invocation's import path. No packages were installed. The SQL fixture has not been executed and these static tests do not constitute runtime RLS/security proof.
- The prior Python API still returns 503 for recommendations; no meal-write API, database pool or model exists. Dataset rights/label suitability and algorithm remain open. First-party event storage is not authorization to use personal events in shared Release 1 training; it remains prohibited.
- M0/R-45 and RG-01–RG-07 remain open/pending. Migrations are local drafts, unapplied. No provider object or database was changed, no food data was uploaded, no frontend was modified, and no M1 implementation was performed.
