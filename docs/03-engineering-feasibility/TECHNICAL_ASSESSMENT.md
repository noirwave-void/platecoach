# Iteration 3 — Technical and Product Feasibility

**Research date:** 2026-11-20  
**Status:** Feasibility assessment and proposals only; no implementation or architecture selection  
**Project root:** `C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach`

## Executive summary

The checkout contains a React 18/Vite 5 JavaScript single-page prototype. It has profile/goal setup, deterministic calorie/macronutrient estimates, food-quantity meal entry, a daily nutrition dashboard, and browser-local summaries. It does not currently provide account authentication, durable user-specific storage, a backend/API, usable workout or recovery entry workflows, recommendations, or a trained model. The frontend is useful assessment evidence and a possible component source, but its state and product boundaries make direct release unsuitable without substantial changes.

A modular architecture with a web client, managed relational data/auth candidate, and a small Python model/API boundary is promising. Supabase plus a separately deployable Python service best matches the owner's current preference and Python ML needs; Firebase is a viable alternative with a less natural fit for relational data; a Python API with independent managed PostgreSQL provides more control and portability at higher operations cost. These are proposals, not decisions. Frontend disposition remains reserved for G6; backend, database, provider and dataset choices require owner approval.

An ML food-recommendation MVP is technically plausible only after selecting a rights-cleared interaction dataset with relevant recipe/nutrition coverage. Nutrition reference data alone cannot train personalized preference ranking. Product-collected meal data cannot be assumed available for initial model training. FitRec is expressly academic-use-only absent additional rights. Initial training/recovery suggestions should be transparent decision support based on workout logs and self-reports, not claims of physiological recovery measurement.

## Repository inspection

### Observed inventory

- `frontend/` contains the React/Vite application, `src/`, `dist/`, `node_modules/`, lockfile and package manifest.
- `frontend/src/` is organized into components, data and utility libraries.
- `supabase/migrations/202611050001_phase2_schema.sql` exists. Its application to a live project, tests or deployments was not verified; it is treated only as an unverified design artifact.
- `.vercel-deploy-worktree/` contains a duplicate-looking frontend and installed dependencies. It is preserved and is not treated as source of truth.
- Root `venv/` exists. This checkout has no root `src/`, `tests/`, `app/`, `notebooks/`, or `data/` directory. No Food.com CSVs, Python recommender, EDA notebook or model artifact are present here.
- Root `status` and `tatus` files exist; they do not establish implementation state.
- No README, Python requirements/pyproject, environment example, CI workflow, frontend deployment config, API source, or Supabase client dependency appeared in the inspected inventory.

### Current frontend functionality

`frontend/src/App.jsx` owns profile, target, meal, custom-food, training, recovery, modal and setup-step state. The complete session object is written to `window.sessionStorage`. `lib/calculator.js` implements deterministic targets; `lib/mealNutrition.js` calculates nutrient amounts from item quantity and basis; `lib/wellness.js` computes simple weekly summaries and a duration × session-RPE proxy. Components cover onboarding, meal editing, custom-food entry, dashboard, progress display and section navigation.

**Present UI behavior:** estimate daily targets; search the bundled catalog; add quantities to meal entries; calculate meal/day nutrient totals; create user-entered foods; edit/delete meals; show nutrition target progress; show weekly summary cards/static coaching notes; navigate sections. The bundled `VERIFIED_FOOD_CATALOG` is explicitly empty, so users have no bundled foods until creating custom records.

**Missing against approved product scope:** registration/login/password reset; server-side identity and persistence; dated/history meal workflow; food/recipe recommendation candidates or ranking; recommendation feedback; working workout/exercise/set logging; working recovery check-in; body-weight history/chart; user diet/restriction management; model training/evaluation/serving/versioning/monitoring. `App.jsx` has training/recovery arrays and callbacks, but `Dashboard.jsx` exposes no data-entry controls and does not use those handlers: state presence is not a usable workflow.

### Reuse, quality and technical debt

**Reusable candidates:** React components; profile/goal flow; calculator and per-basis nutrient functions; meal item snapshots; accessible labels/roles and modal patterns; section navigation; CSS conventions; a Node built-in test for meal nutrition. Their reuse should be assessed independently of the eventual frontend choice.

**Debt / release risks:** application-wide state, persistence and orchestration sit in `App.jsx`; no API/data-access boundary; session storage is tab/session scoped, non-durable and not user-isolated; JavaScript data contracts are implicit; coaching signals use fixed heuristics rather than trained personalization; meal objects have no explicit date/time; `weekKey` parses dates locally then converts to UTC ISO, risking week-boundary ambiguity; there is no default verified food catalog. No client authentication, authorization, schema validation, migration automation or integration tests were evidenced. The package contains React, React DOM, GSAP and Vite only; no auth/API client, charting, schema validation or ML packages.

The unverified SQL migration stores meal items as JSONB, lacks food/nutrition provenance, recommendation exposures/feedback and model registry, and duplicates `user_id` on child workout tables independently of the parent foreign key. Constraints/policies must prevent cross-user child/parent references. Its broad `FOR ALL` policies lack explicit role targets. Current Supabase RLS guidance requires grants and policies to be considered together and recommends policy tests. No migration application or account-isolation validation was verified. Do not deploy it as-is based on presence alone.

### Development and deployment constraints

`frontend/package.json` declares Vite dev/build/preview and Node test scripts. Local `node_modules` and Vite command are present; this iteration did not run tests/builds. User-provided Vercel logs showed `vite: Permission denied` after dependency installation. The log alone does not prove the cause. The duplicate deploy worktree with dependencies increases risk of generated/dependency files being pushed. Before development, verify Git status, root-directory/build settings, install/build commands, tracked artifacts and CI on a Git-readable checkout. Exclude `node_modules`, `dist`, `.env`, datasets and generated models from source commits.

Git status could not be read: Git reported “dubious ownership” (path owner Administrators, current account `LAPTOP-S8DFKT32/sinha`). Per owner instruction, global `safe.directory` was not changed. Preserve all pre-existing or untracked work; the active diff is unknown.

## Feasibility conclusion

The calculator and basic meal tracker are feasible foundations, but authenticated durable persistence, date-aware records, provenance and tested authorization are prerequisites for real-user workflows. A coherent first release can pair those basics with one genuinely trained and offline-evaluated food ranking model, contingent on a rights-cleared training source. It cannot be claimed from the empty catalog or absent CSVs. Workout/recovery ML is less feasible initially because no consented longitudinal outcomes or representative sensor/self-report dataset exists in the checkout.

## Evidence limits

Assessment is a bounded source/document inspection, not a runtime code audit, pen test, live provider verification, user study, dataset audit or architecture selection. Prices/quotas are a 2026-11-20 public-page snapshot. The alternatives and proposals are detailed in the companion documents.
