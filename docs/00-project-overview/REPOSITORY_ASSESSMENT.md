# PlateCoach Repository Assessment — Iteration 0

**Inspection date:** 2026-11-19  
**Repository:** `C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach`  
**Branch:** `fresh-main`  
**Remote:** `origin` → `https://github.com/noirwave-void/platecoach.git`

## Classification

**Functional existing application with substantial planned work remaining.** The tracked frontend is a React/Vite app with calorie and macro setup, meal logging, browser-session persistence, and training/recovery summaries. It is not yet the persistent Phase 2 product described in earlier project context.

This is a repository-state classification only. It is not a recommendation to retain the current implementation. The architecture, code quality, functional completeness, technical debt, reusable components, and fit against the owner-approved requirements must be assessed before recommending whether to extend, refactor, or rebuild. The final approach is reserved for G6 approval.

## Technology and current implementation

- Frontend: React 18, Vite 5, JavaScript/JSX, CSS.
- Nutrition calculation and meal nutrition helpers are in `frontend/src/lib/`.
- UI includes profile/activity/goal setup, dashboard, meal editor, custom foods, nutrition totals, feature summaries, and GSAP smooth section navigation.
- Application data is stored in `sessionStorage`; there is no authenticated account or cloud data layer in the tracked frontend.
- `frontend/package.json` defines `npm test` using Node’s built-in test runner and `npm run build` using Vite.
- No backend service or live Supabase client was found in the tracked source inventory.

## Git and working tree

- Branch: `fresh-main`; it tracks `origin/fresh-main`.
- The working tree contains untracked `.vercel-deploy-worktree/`, `status`, `tatus`, and `supabase/` paths. These are preserved and not treated as reviewed deliverables.
- The Supabase migration is under an untracked `supabase/` directory and has not been verified as applied to any live project.
- A separate clean copy exists at `C:\Users\sinha\OneDrive\Desktop\platecoach final`; it has no `.git` directory and is not the planning source of truth.

## Documentation and data gaps

- No SRS or architecture document was found in this checkout.
- No `data/raw/RAW_recipes.csv` or `data/raw/RAW_interactions.csv` was found.
- No EDA notebook, Python baseline pipeline, data card, dataset license record, or ML result file was found.
- No verified user research, competitor research, cost estimate, or approved product scope was found.

## Evidence limits

This assessment is based on the local checkout inventory and source inspection. The current session did not inspect Vercel configuration, run the application, run tests, contact external services, inspect a Supabase project, or perform market research. Earlier reports stated frontend tests/build passed on a copied frontend; those checks were not rerun as part of this Iteration 0 assessment.

## Initial risks

- The exact product audience and MVP boundaries need owner approval.
- Recipe nutrition units must be checked against the actual dataset card before converting `%DV` to grams.
- Dataset metrics must not be claimed until computed from the real Food.com files.
- Untracked repository artifacts need careful preservation.

## G6 source reinspection update — 2026-11-20

This section supersedes time-sensitive implementation observations above where the working tree has since changed. The latest source inspection found the frontend writes app state to browser `localStorage` (with legacy `sessionStorage` migration) and includes profile/goal setup, quantity-based meals, daily diary/totals, weight progress, workout logging/history, and automatic demo recipe combinations/standalone suggestions. The recommendation catalogue is synthetic; ranking is deterministic and explicitly not trained ML. No auth provider client, authenticated API, server database integration, rights-cleared production food catalogue, dataset snapshot, model training/evaluation artifacts or model serving path was found in the inspected frontend package/source. Therefore browser-local persistence is not persistent account data and does not meet real-user requirements.

Source modules are grouped into `components`, `data` and `lib`, with `App.jsx` owning app-wide profile/targets/meals/custom-foods/weights/workouts/navigation state and localStorage synchronization. Reusable candidates include the React views/forms/shell, calculator, food quantity/nutrition aggregation, workout/weight forms and current design system. Technical debt includes implicit JavaScript contracts, central state/orchestration, no repository/API/auth boundary, demo values and a synthetic untrained ranker. The G6 recommendation is focused refactor/extension, preserving the current design and working behavior; no rebuild is recommended without implementation evidence. See `docs/06-architecture/FRONTEND_ARCHITECTURE.md`.

This was a source inspection only; no account isolation, browser journey, backend, RLS, dataset, model or provider runtime was tested. Existing modified/untracked files were preserved.
