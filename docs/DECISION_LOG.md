# PlateCoach Decision Log

## D-0001 — Use `fresh-main` checkout as planning source of truth

- **Status:** Working assumption based on the owner-supplied project path.
- **Context:** `C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach` is the versioned checkout on `fresh-main`; a separate `platecoach final` copy lacks Git metadata.
- **Decision:** Place planning documents in the supplied Git checkout.
- **Consequence:** Planning changes are versioned in this checkout; preserve existing untracked artifacts.

## D-0002 — Existing frontend does not imply implementation commitment

- **Status:** Approved planning constraint, owner-provided 2026-11-19.
- **Decision:** Assess frontend architecture, code quality, functionality, limitations, reusable components, technical debt, and product fit. Compare extending, refactoring, and rebuilding. Document recommendation and trade-offs; reserve owner selection for G6.
- **Consequence:** No approach is preselected and Part 02 follows the approved Project Blueprint.

## D-0003 — Meal context should inform next-meal suggestions

- **Status:** Owner-provided input; detailed requirements remain open.
- **Decision/input:** Suggestions should reflect remaining calorie budget, goals, meal occasion, and time of day. Owner's intended relative guidance: lunch may be more substantial; snacks comparatively smaller; dinner comparatively lighter, avoiding an excessively heavy meal.
- **Open details:** Meal-size definitions, user controls, schedule differences, and interaction with other nutrition priorities must be researched and specified; no fixed thresholds are approved.

## D-0004 — Approve expanded PlateCoach vision and capabilities

- **Status:** Approved by owner 2026-11-19.
- **Decision:** PlateCoach is an intelligent ML-powered fitness/nutrition companion for people lacking affordable personalized guidance. Its central product question is the user's most suitable next action given food intake, nutrition needs, recent training, recovery indicators, and goals. All capability domains A–H in `docs/00-project-overview/PRODUCT_SCOPE.md` are approved.
- **Rationale:** Recommendations and integrated coaching are the primary differentiator; logging/calculation support them.
- **Boundaries:** Approval covers capability, not MVP inclusion/order, detailed requirements, or public deployment/data collection. No public production deployment or real-user data collection is authorized.
- **Consequence:** Proceed with discovery, research and prioritization before implementation. Keep deterministic calculations distinct from ML predictions; avoid claims of direct physiological measurement without appropriate data.

## D-0005 — Dataset selection is open

- **Status:** Approved constraint; selection pending evidence and later owner review.
- **Decision:** Any suitable dataset may be considered; Food.com is not mandatory. Evaluate food/recipe and workout/recovery candidates for coverage, quality, size, licensing/access, suitability, and meaningful combination. Preserve Food.com artifacts until assessment. Never fabricate data or metrics.
- **Consequence:** Define the problem and recommendation tasks before choosing datasets.

## D-0006 — Supabase is preferred but not selected

- **Status:** Preferred candidate; feasibility comparison and final owner approval pending.
- **Decision:** Compare Supabase with relevant alternatives across auth, PostgreSQL/data capabilities, security/isolation, scale, pricing, DX, operations, and vendor lock-in.
- **Consequence:** Do not treat prior Supabase plans or migration files as authorization to implement or use a live service.

## Pending gates

- Define and prioritize the first release boundary after problem/user research.
- Select dataset(s) after evidence-based feasibility analysis.
- Select persistence/auth provider after comparative feasibility and owner approval.
- Select frontend approach at G6 after documented assessment and recommendation.
