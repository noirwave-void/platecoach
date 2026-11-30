# Supabase Development Project Preparation

**Reviewed:** 2026-11-27  
**Scope:** Local connection preparation and migration review only. No project URL/key was copied into the repository; no hosted project was queried or modified; no migration or data was applied.

## Current integration state

- The React app has no `@supabase/supabase-js` dependency, auth provider, Supabase client or data repository. `frontend/src/api/http.ts` is a generic authenticated FastAPI client; no current frontend code reads `VITE_*` variables.
- FastAPI verifies Supabase JWTs using `SUPABASE_JWT_ISSUER` and `SUPABASE_JWKS_URL`. `SUPABASE_URL` plus `SUPABASE_PUBLISHABLE_KEY` are used only by the optional legacy-token Auth `/user` fallback. The recommendation route is still a 503 and performs no database query.
- The current app reads process environment variables directly. `backend/.env.example` is a reference template; current startup code does not load an `.env` file automatically.
- No `supabase/config.toml` exists and the Supabase CLI is not installed. The remote migration history and schema state are unknown.

## Migration review

### `202611050001_phase2_schema.sql`

This file depends on Supabase-provided `auth.users`, `auth.uid()`, and Supabase roles (`authenticated`). It creates profiles, user foods, JSONB meals, weight logs, and workout session/exercise/set tables with per-row `auth.uid() = user_id` RLS. The date-based weight unique key is present.

Do **not** apply this migration as the current product schema without a corrective migration/design review:

- `profiles.age > 0` does not enforce the approved 18+ eligibility rule.
- `meals.items` is arbitrary JSONB with no food FK, quantity contract, nutrient snapshot or array validation; authenticated users receive direct CRUD. This conflicts with server-authoritative calculation/validation and normalized meal persistence in the approved architecture.
- Workout child rows have separate `user_id` checks, but their FKs only reference `session_id` or `exercise_id`, not `(parent_id, user_id)`. A user could attempt to attach their own child row to another user's parent ID; the FKs do not enforce owner consistency.
- Historical target versions and explicit timezone/meal-local-date semantics are missing. `meal_date default current_date` uses database date rather than a submitted, user-resolved local meal date.
- `CREATE TABLE IF NOT EXISTS` can silently retain an incompatible pre-existing table. Migration history/schema drift must be inspected before any migration action.

### `202611220001_food_catalog.sql`

This depends on Supabase roles (`anon`, `authenticated`, `service_role`) and an environment permitted to create roles/extensions. Its version/source/catalogue relations and authenticated read-only grants are a useful additive draft. `platecoach_catalog_ingest` is created `NOLOGIN`, `NOINHERIT`, `NOSUPERUSER`, and `NOBYPASSRLS`, with staged-only insert policies.

Do **not** publish or use catalogue rows under the current policies without correction:

- The `catalog_foods`, nutrient, portion, recipe and recipe-ingredient policies check `published` version state but do not repeat the parent source's `rights_status = 'approved'` predicate. The current `food_catalog_versions` RLS policy filters its own `EXISTS` query through the approved-source policy for ordinary authenticated users, so a direct bypass is not established by static reading. Still, each child policy should explicitly carry the source-rights condition and be verified under actual Supabase roles rather than depending on nested RLS behavior.
- The ingest role checks role attributes but not existing membership edges, object ownership, or effective privileges if the role already exists. It has no login and no ingestion client exists, so the pipeline cannot use it as configured. The current M0 recommender-role audit is separate and remains unexecuted.
- Policies are plain `CREATE POLICY` statements and the role block checks an existing role rather than making all role state idempotent. Treat the file as a one-shot draft, not as safe to re-run or push before remote migration history and schema are known.

Neither migration has been executed against a local or hosted database in this task. Both are local repository artifacts, not verified hosted state.

## Local environment templates

Created `frontend/.env.example` and revised `backend/.env.example` with placeholders only. Added ignore rules for `.env` and `.env.*`, retaining `.env.example` files. The templates use Supabase's current publishable-key naming. `VITE_*` values are compiled into browser code and must contain only the project URL, publishable key, and local FastAPI URL; never put an `sb_secret_*` key or legacy `service_role` key in frontend variables.

The backend template intentionally has no database URL. Do not place a hosted Postgres password, `service_role`, or secret key in it. The recommender database role has not passed R-45 verification and FastAPI has no database pool implementation.

## Safe local setup steps (do not migrate)

1. Confirm in the Supabase Dashboard that the selected project is the intended **development** project and record its project reference locally.
2. In the project's Connect/API Keys page, obtain the Project URL and Publishable key. Do not send them in chat or put them in Git.
3. Copy `frontend/.env.example` to `frontend/.env.local`. Replace only `your-project-ref` and `sb_publishable_replace-with-project-value`. Keep `VITE_API_BASE_URL=http://127.0.0.1:8000` for a local API. Restart Vite after changes. This only prepares values; the React app currently does not consume them until a centralized Supabase client/auth service is implemented.
4. For FastAPI JWT verification, set process-local `SUPABASE_JWT_ISSUER=https://<project-ref>.supabase.co/auth/v1` and `SUPABASE_JWKS_URL=https://<project-ref>.supabase.co/auth/v1/.well-known/jwks.json`. Set `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` only if the legacy `/auth/v1/user` fallback is needed. These are not required to expose a database connection. Do not rely on `backend/.env.example` being loaded automatically.
5. Keep `DATABASE_URL` and `RECOMMENDER_DATABASE_URL` unset for this hosted project. Do not use the dashboard SQL editor/Table Editor or run `supabase db push`, `supabase db reset`, migration repair, or any SQL in the hosted project yet.
6. Before any future migration, establish whether either repository migration was already applied. Supabase documents that `supabase migration list --remote` is a read-only comparison, while `supabase db push --remote` applies pending migrations and remote reset is destructive. This checkout currently lacks `supabase/config.toml` and the CLI, so that comparison has not been run.

## Blockers before application connection or migration

- Confirm remote migration history and actual schema without changing it.
- Correct the owner-consistency FKs, adult constraint, meal normalization/calculation contract, target history, and date/time semantics before adopting the Phase 2 schema.
- Correct every catalogue read policy to enforce source approval, and prove the ingest role's attributes, memberships, ownership and effective access in an isolated Supabase local stack.
- Complete M0 R-45 role audit and denied-query tests. Do not enable recommendation DB reads until the runtime role is verified.
- Add the Supabase JS dependency/client/auth flow and centralized data-service modules; currently there is no React Supabase connection. Implement FastAPI database pooling and claims only after security acceptance.
- Use only the development project's URL and publishable key in the browser; keep all database credentials and secret keys server-side and unset until the dedicated role/path is implemented.

## Sources

- [Supabase React Auth quickstart](https://supabase.com/docs/guides/auth/quickstarts/react) — Vite environment variable names and client setup.
- [Supabase API keys](https://supabase.com/docs/guides/getting-started/api-keys) — publishable versus secret/service-role handling.
- [Supabase database migrations](https://supabase.com/docs/guides/deployment/database-migrations) — migration history, remote push and coordinated migration workflow.
- [Supabase CLI workflows](https://supabase.com/docs/guides/local-development/cli-workflows) — local config and migration command roles.

Sources checked 2026-11-27. No project-specific settings or remote schema were inspected.

## Follow-up: corrected database foundation

The owner subsequently requested a secure, forward-only correction and a read-only remote migration-history check. The new assessment and migration draft are in [SUPABASE_DATABASE_FOUNDATION_ASSESSMENT.md](SUPABASE_DATABASE_FOUNDATION_ASSESSMENT.md). The Phase 2 and catalogue migration files above remain unchanged. The corrective migration is local-only, unapplied, and has static contract tests; hosted migration history is still awaiting read-only confirmation.

## Follow-up: dashboard target ambiguity — 2026-11-27

Read-only Supabase dashboard inspection listed two PlateCoach-named projects. The lowercase `platecoach` project showed `main PRODUCTION`, a first-migration prompt, and zero `public` tables, so it was not treated as Dev. The title-case `PlateCoach` project was paused and its database controls were disabled; its migration history and schema could not be opened. Neither list entry was labeled “Dev.” No project was resumed, no SQL/CLI was run, and no hosted state changed. The owner must identify the Dev target and make it available before remote history/schema verification can continue. See `SUPABASE_DATABASE_FOUNDATION_ASSESSMENT.md`.
