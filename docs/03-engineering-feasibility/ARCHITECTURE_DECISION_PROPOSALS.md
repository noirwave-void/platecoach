# Architecture Decision Proposals (Pending Owner Approval)

## ADP-01 — Frontend strategy (G6)

- **Choices:** extend as-is; focused refactor then extend; rebuild.
- **Evidence:** current app has useful calculator/meal UI and modular components, but top-level session state, no auth/API boundary, empty verified catalog, nonfunctional workout/recovery input, absent recommendation and no durable persistence.
- **Provisional recommendation:** focused refactor then extend, retaining components/functions that pass behavioral review. Full rebuild is not justified by current bounded evidence; direct as-is extension is risky for security and state ownership.
- **Approval:** owner at G6 after full frontend assessment and requirements traceability. This is not a selection.

## ADP-02 — Data/auth/API architecture

- **Choices:** Supabase-managed PostgreSQL/Auth + tested RLS + separate Python recommendation API; explicit FastAPI/Django API + independent managed PostgreSQL/auth provider; Firebase Auth/Firestore/functions plus separate Python model host.
- **Provisional recommendation:** investigate Supabase + Python API first, and compare with backend-owned access/managed PostgreSQL. It meets relational data and Python ML needs with less platform setup; separate model service avoids relying on Deno edge runtime for sklearn work. Firebase remains viable but requires a stronger case for document modeling and analytics.
- **Approval:** owner before environment provisioning or schema/migration implementation. Supabase is still preferred, not selected.

## ADP-03 — Dataset and model strategy

- **Choices:** licensed interaction dataset; content-only data with permitted rights; consented product interactions after a separately authorized pilot; or defer recommender launch.
- **Provisional recommendation:** build evaluation plan around an actual rights-cleared recipe/item interaction source plus separately sourced nutrient references. Food.com is a benchmark candidate only: local files are absent and public Kaggle listing indicates `UNSPECIFIED` license. USDA FDC supports nutrient facts but not personalization labels. Open Food Facts is ODbL and packaged-food oriented. FitRec is academic-use-only. RecipeNLG rights require review.
- **Approval:** owner after direct terms/licensing and data-field/coverage audit. Do not combine sources or train for deployment before that review.

## ADP-04 — Initial release boundary

- **Proposal:** persistent profile, meal/nutrition history, workout logging, self-reported check-ins, weight trends, account controls and one real trained/evaluated food ranker with contextual hard filters, explanations, feedback and fallback.
- **Exclude:** trained recovery claims, wearable/medical diagnosis, image recognition, generative plans and public launch until their evidence/security gates are met.
- **Approval:** owner after requirements and success criteria are drafted. Every approved product capability need not ship in MVP.

## Decision controls

No ADP is an approved architecture, provider, dataset, model or MVP decision. Update `docs/DECISION_LOG.md` only when the owner explicitly decides. G6 remains reserved for frontend architecture review.

