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
