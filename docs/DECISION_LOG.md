# PlateCoach Decision Log

## DB committed-setup resume - 2026-11-29

Owner directs resuming the seven committed migrations' catalogue setup within existing authorization. No redeployment, reset, arbitrary hash adoption or unrelated hosted changes are authorized. --resume-setup therefore requires committed history/pins and exact fingerprint proof and skips repeat confirmation. Runtime-password provisioning remains outside the completed setup preparation.

## DB fast-track scope and pending revised approval — 2026-11-29

Owner requests one guarded workflow reusing the existing project and implementations, with explicit authorization required before revised migrations, catalogue ingestion or publication. This authorizes local preparation/testing, not execution of baseline `20261129-pg17-role-creator` or compact release publication. Prior `20261129-pg17-monitoring` authorization does not extend automatically to the revised two hashes or catalogue operations. Current credential is unavailable to agent; original hosted P0001 and rollback are not independently verified. [Concrete approval scope/command](06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md). No paid/new hosted infrastructure, resets, persistent users, fabricated nutrition or release-gate waiver.

## Owner authorizes revised schema baseline deployment — 2026-11-29

Owner explicitly authorizes controlled schema deployment to `platecoach` / `ublmaovyouwryajqrnwx`, baseline `20261129-pg17-monitoring`, foundation SHA-256 `1dc3139fe3860c5a608eb1a4e6b22652646a3c7f6eef6783e7428d950221c4cc`, reporting hosted consolidated preflight ready=true. Execution is owner-run from PowerShell; agent must not deploy independently or modify validated migrations. This supersedes authorization-pending statements for this exact schema baseline only. Catalogue ingestion/publication, persistent test-user creation, unrelated hosted changes and costs remain excluded; no R-45/release closure. [Handoff and local checks](06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md).

## 2026-11-29 — Owner-authorized local correction of the unapplied DB baseline

Owner explicitly authorized preserving the original foundation migration/checksum, correcting the monitoring definition comparator and foundation audit, and revalidating all seven migrations on native PostgreSQL 17. Hosted writes remain excluded. This supersedes the prior requirement to keep the unapplied foundation bytes unchanged for this local revision only; it grants no hosted deployment, managed-permission change, catalogue ingestion/publication, spend or release-gate waiver. Original SHA-256 `8599c2723f25bf1433f6991261b3633fb2baec20615637f2b143a54b04c35760` retained; revised `1dc3139fe3860c5a608eb1a4e6b22652646a3c7f6eef6783e7428d950221c4cc`, six others unchanged. Actual PG17.12/extension1.11 chain and 203 tests passed; local Auth/HTTP fixtures do not establish hosted security. [Execution evidence](06-architecture/PG17_BASELINE_CORRECTION_RESULTS.md).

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

## Iteration 2A — Secondary market research record (no new owner decision)

- **Date:** 2026-11-20.
- **Evidence record:** Public official product/help/pricing pages and peer-reviewed/institutional sources are summarized with access dates in `docs/02-market-user-research/`.
- **Finding for claim control:** Public offers overlap with integrated nutrition/training and AI-assisted guidance, so “first all-in-one AI fitness/nutrition coach” is not supported as a differentiation claim by this review.
- **No decision made:** No target segment, product positioning, dataset, architecture, pricing, model or implementation was selected. All segment hypotheses remain open pending primary research and owner review.

## Iteration 2A Revision 1 — Research correction record (no new owner decision)

- **Date:** 2026-11-20.
- **Evidence record:** The targeted correction added current official product sources, expanded competitor coverage, clarified separate recommendation categories, corrected the historical/method scope of the India app studies, and documented price offers by format without inferring affordability. See `docs/02-market-user-research/REVISION_RECORD.md` and revised reports.
- **Research interpretation:** Public product capability, user awareness, use, successful task completion and recurring friction are separate evidence levels. O1 must be tested through recent behavior and counterexamples; market pages alone neither validate nor falsify it.
- **Audience sampling interpretation:** The three owner-specified hypotheses remain the primary comparison groups. Returning/restarting is an exploratory screening flag; goal/diet and routine tracking are cross-cutting characteristics unless later evidence justifies separate sampling.
- **No decision made:** No target segment, product positioning, price, dataset, architecture, provider, model, or implementation was approved. Primary participant research remains unauthorized and unperformed.

## Iteration 3 — Technical and product feasibility (proposals only)

- **Date:** 2026-11-20.
- **Evidence record:** Repository/frontend inspection, supplied Vercel deployment logs, official provider documentation/pricing, USDA/Open Food Facts/CDC/UCI/UCSD dataset terms and source descriptions are summarized in `docs/03-engineering-feasibility/` with direct links and access-date limits.
- **Repository finding:** Current React/Vite frontend supports goal calculation and session-local meals; no auth/backend/ML/data CSV/recommender is present in this checkout. The Supabase migration is unverified and was not tested/applied.
- **Proposals (not owner decisions):** validate Supabase + separate Python model API against API-owned managed PostgreSQL and Firebase; assess focused frontend refactor at G6; prioritize persistent core workflows plus one genuinely trained/evaluated food recommender; defer trained recovery intelligence pending appropriate longitudinal evidence.
- **Data note:** Food.com is an academic benchmark candidate only pending direct rights audit; FDC is nutrient reference data without interaction labels; Open Food Facts has ODbL obligations; RecipeNLG rights need review; FitRec is explicitly academic-use-only.
- **No decision made:** No technology, provider, frontend, dataset, model, MVP, budget, public deployment or implementation was approved. Owner review is required before Iteration 4/architecture work proceeds.

## Iteration 4 — Requirements and Project Blueprint draft (pending G4/G5)

- **Date:** 2026-11-20.
- **Owner-provided planning assumptions at that iteration:** India-first, initial eligibility 18+, real-world product, no fixed presentation date, cost-conscious, no paid third-party spend without approval, full-stack persistent workflows, and a genuinely trained/evaluated food recommender in first usable release. Age/spend/priority/weight specifics were subsequently clarified by the owner decision recorded below; At that time India-first and dates remained open; OD-01 was later approved on 2026-11-20 as recorded below.
- **Draft deliverables:** SRS and functional/non-functional requirements; ten journeys; data, ML, privacy/safety requirements; technology-neutral conceptual domain/database/API/ML-pipeline/deployment designs; P0/P1/P2 scope; acceptance criteria; traceability and open-decision register under `docs/04-requirements/`.
- **Proposals, not decisions:** P0 includes persisted user nutrition/workout context, basic weight history and a real food ranker. The model's release is blocked without rights-cleared interaction data, an actual leakage-safe evaluation and an owner-approved metric threshold. Meal-size guidance follows the owner's qualitative lunch/snack/dinner direction; exact bands remain open.
- **At Iteration 4 drafting time (historical; OD-01/04 later approved 2026-11-20):** Age/region assumptions, priorities, SLO numbers, meal thresholds, success metric threshold, dataset, database/provider, frontend, spend, deployment or public collection remained unapproved. Current owner decisions are recorded below; G5 and G6 remain pending.

## G4 scope decision — first-release nutrition-only food recommender (approved)

- **Date:** 2026-11-20.
- **Owner decision:** First usable release includes persistent profiles/goals, nutrition and meal tracking, deterministic calorie/macronutrient calculations, persistent workout tracking, and a genuinely trained/evaluated nutrition-focused food/recipe recommender with personalized ranking, explanations and feedback.
- **Explicit boundary:** The first-release food ranker must not consume workout history, intensity/RPE, soreness, fatigue, sleep, recovery measurements or derived training/recovery signals. Workout tracking remains P0 independently. Recording data does not authorize model training on it.
- **Deferred:** Training-aware food recommendations; integrated nutrition/training ranking; trained recovery intelligence; learned workout-to-food relationships.
- **Future gate:** Suitable data; established rights and applicable consent/privacy/governance; defensible features/labels; leakage-safe evaluation; measurable improvement against the nutrition-only baseline; and explicit model acceptance review.
- **Effect:** Updated requirements and acceptance criteria AC-45/AC-46; stable FR IDs retained. This approval covers this scope decision only; it does not approve all G4/G5, dataset/provider/architecture, paid services, deployment, data collection or implementation.

## G4/G5 owner decisions — eligibility, weight, spend and priority (approved)

- **Date:** 2026-11-20.
- **Owner decisions:** Minimum eligibility is 18+; weight tracking is required P0 with no daily/recent-entry gate; initial development spend is ₹0; delivery priority is balanced.
- **Constraints:** Self-attestation without stored DOB/identity documents is a proposed mechanism only pending privacy/legal review. No paid service is authorized without explicit approval. Balanced is a sequencing principle, not approval of every draft requirement or a date.
- **Effect:** Reconciled the first-release scope, SRS/requirements, project plan, user actions and tracking records. G4 remains open and G5 remains a draft pending the other decisions and owner approval.

## G4 owner decisions — OD-05, OD-13, OD-14, OD-15 and OD-21 (directions approved; external gates pending)

- **Date:** 2026-11-20.
- **OD-05 owner direction:** Retain configurable or declined per-occasion kcal allocations; no universal meal schedule; do not impose unreviewed numeric meal-size guardrails or describe allocations as clinically validated. **Qualified nutrition review and owner approval of numeric safety criteria remain pending.**
- **OD-13 owner direction:** Use synthetic/local data initially and set deletion objectives before any real-user production collection. Export covers accessible records; deletion objectives cover profile, meals, weight, workouts, preferences, feedback, user-linked derived features and relevant queued processing; prevent stale-job/re-import restoration; retain only necessary/legitimately retainable data with documented purpose/access/retention; separate non-personal model metadata; do not promise immediate backup deletion. **Privacy/legal review and provider capability verification remain pending; no periods, region, support access or provider guarantees are approved.**
- **OD-14 owner direction:** Release 1 excludes first-party events/personal records from shared/general-model training/fine-tuning; analytics is optional/off by default with separate consent; research requires separate authorization; individual recommendation personalization is distinct and subject to approved purpose/applicable privacy/consent. No silent repurposing. **Privacy/legal review remains pending; this decision does not authorize real-user event collection, surveys or research.**
- **OD-15 owner direction:** Medical/injury concern produces conservative no-recommendation/scope-limit behavior; no diagnosis, injury assessment or unsupported personalized medical advice. Prepare provisional placeholders/decision table only. **Qualified medical/clinical review remains pending for categories, logic and final wording.**
- **OD-21 owner direction (provisional):** Retain the two existing variants, with clear decline/no-target behavior; unsupported/incomplete/unsuitable inputs yield no target; non-target-dependent tracking remains available; no inferred physiology, gender mapping, third formula or clinical-precision claim. **Qualified nutrition review remains pending for suitability, limitations and alternatives.**
- **Historical gate interpretation at that time (superseded by the governance decision below):** G4 remained NOT PASSED and no deferral to release gates had yet been approved. No product/provider/legal/professional sign-off was inferred.
- **Effect:** Requirements reconciled across SRS, functional/data/ML/security/safety, first-release scope, acceptance criteria, traceability, API, pipeline, domain model, Blueprint and tracking. IDs preserved; AC-04/18/24/35/48/49 and trace links updated. First-release nutrition-only recommender, workout CRUD/export/deletion, recovery-check-in deferral and AC-45/46 are preserved.

## Governance decision — mandatory downstream professional and provider release gates

- **Date:** 2026-11-20.
- **Status:** Product-owner approved governance revision; documentation only.
- **Decision:** G4 assesses requirements completeness, consistency, traceability, testability, scope/safety boundaries and correct classification of unresolved approvals; it is not professional, legal or provider approval. Outstanding specialist/provider reviews may be carried as explicit mandatory downstream release gates when scope, accountable role, required evidence and blocking condition are documented. Such gates cannot be waived or treated as optional.
- **G4 consequence:** A pending downstream gate does not automatically fail G4 if the affected behavior is safely bounded and testable. Missing/ambiguous requirements, missing safe behavior, contradictions or untestable ACs remain G4 blockers. The current audit is recorded in `docs/04-requirements/OPEN_DECISIONS.md`.
- **Architecture/release boundary:** G6 may be requested only after separate G4, G5 and Blueprint owner approvals and separate G6 authorization. Provider-specific architecture remains provisional pending RG-07. Production use and real-user collection require all applicable RG-01–RG-07 gates and separate owner authorization.
- **No authorization:** This decision does not authorize G6, implementation, provider setup, spending, production deployment or real-user/research data collection. No external review is claimed. See `docs/04-requirements/RELEASE_GATE_REGISTER.md`.

## G4 final owner decisions — OD-01/04/18 and G5 planning inputs (approved 2026-11-20)

- **OD-01:** India is the first intended market; prioritize India-relevant foods/recipes/servings only subject to rights and actual coverage; metric default and applicable localization. No exhaustive coverage/compliance claims or inferred individual preferences. Other countries need a separate scope decision.
- **OD-04:** Exactly 72 approved P0 requirements: 27 FR, 19 NFR, 4 DATA, 6 ML, 9 SPS, 7 SAFE, enumerated in `docs/04-requirements/OD_01_04_18_OWNER_DECISION_BRIEF.md`. Dependencies/RG gates apply; P1/deferred scope retained; NFR-004/005/006/013/018 thresholds remain provisional.
- **OD-18:** UTC + IANA event-zone/offset context for timed events; saved meal local-date aggregation; no silent timezone rebucketing; date-only without fake time; explicit DST disambiguation/rejection; one current weight per local date, optional cadence; workout time only when known; effective/versioned historical targets; explicit auditable corrections.
- **G5 planning inputs (not G5 approval):** retain M0–M5; one developer ~10–15 focused hours/week; estimates not commitments; balanced priority; ₹0 initial spend and no paid services without fresh approval; no calendar dates.
- **Status:** G4 audit recommends READY FOR OWNER APPROVAL; owner approval remains pending. G5 and Blueprint remain pending. RG-01–RG-07 mandatory/pending. No G6, implementation, provider setup, paid spending, deployment or real-user collection authorized.

## G4/G5/Project Blueprint approval and G6 authorization — 2026-11-20

- **Status:** Explicit project-owner instruction in the current session.
- **Decision:** G4, G5 and the Project Blueprint are approved. G6 system architecture evaluation and design are authorized.
- **Scope:** Prepare a recommended architecture and compare frontend, backend, database/auth, food data, ML, versioning, background work, hosting, testing, monitoring and current official free-tier/pricing evidence.
- **Not decided by this approval:** G6 proposal acceptance, provider/region/hosting, dataset, learning algorithm, paid plan, migrations, provider creation, implementation, deployment or real-user collection. The G6 recommendation is not binding until project-owner review and approval.
- **Preserved:** India-first, 18+, ₹0 initial spend, balanced priority, P0 weight/workout tracking, trained nutrition-only Release 1 recommender, no workout/recovery data in Release 1 recommendation/ML paths, no first-party user events in Release 1 shared-model training, OD-18 time/history semantics and mandatory RG-01–RG-07.
- **Evidence:** Architecture deliverables in `docs/06-architecture/`; provider price/limits checked on official pages 2026-11-20. RG-01–RG-07 remain pending. No provider was provisioned and no code was implemented.

## G6 direction accepted subject to architecture corrections — 2026-11-20

- **Owner instruction:** Directionally accept the G6 architecture proposal subject to explicit Supabase JWT verification and RLS/grant boundaries, server-authoritative calculations/data, measurable ML acceptance requirements and incremental TypeScript. No implementation.
- **Applied:** FastAPI JWT verification/identity derivation and restricted recommendation DB role; workout/recovery tables are ungranted to that role; cross-user/invalid-token tests specified; deterministic Python authority and PostgreSQL record ownership specified; ML rights/label/split/leakage/baseline/metric/eligibility/reproducibility/rollback gate proposed; incremental TypeScript directed for refactored/new client modules and contracts.
- **Still open:** Final G6 approval, provider/region and deployment. ML absolute HR@10 threshold, minimum gain, final cohort/split and uncertainty protocol must be approved before locked-test access. Dataset rights, labels, dataset choice and algorithm remain unselected/unverified. RG-01–RG-07 remain pending.
- **Boundary:** No project, credentials, roles, migrations, code, tests, spend, M0 work, deployment or real-user data was created or used.

## G6 System Architecture approval — 2026-11-20

- **Owner decision:** G6 System Architecture is approved as the agreed technical direction.
- **Preserved constraints:** India-first; age 18+; ₹0 initial development spend; balanced priority; P0 weight and workout tracking; genuinely trained/evaluated nutrition-focused Release 1 recommender; workout/recovery excluded from Release 1 recommendation and ML pipelines; first-party user events excluded from Release 1 shared-model training; UTC/IANA and historical-target semantics; data export/deletion and user isolation.
- **M0 blocking security criterion:** Before recommender runtime use, establish that its database role does not own application tables, has neither `BYPASSRLS` nor superuser, inherits no privileged roles (including transitively), and cannot access workout/recovery data indirectly through grants, views, functions, ownership chains, schemas or other privileged objects. Verify attributes, memberships, ownership, effective grants and dependency paths, with denied-query tests.
- **Not authorized:** G6 approval does not authorize M0, Part 02, implementation, provider creation, migrations, spending, deployment or real-user data collection. These require separate explicit owner authorization and applicable release gates.
- **Unresolved:** RG-01–RG-07 remain pending. Dataset rights and choice, algorithm, provider, hosting region, and absolute ML evaluation thresholds/protocol remain open. No historical decision is deleted or changed by this entry.

## M0 execution authorization — 2026-11-20

The project owner separately authorized Part 02/M0. This records execution authority only; it does not reopen G6 or select a dataset, algorithm, provider or hosting region. M0 remains the sole authorized milestone. RG-01–RG-07 remain pending. The role-security criterion remains blocking until actual local PostgreSQL catalog and denied-query tests pass. The implementation status and current evidence are in docs/ACTIVE_TASK.md and the latest Iteration Log entry.


## Supabase central platform and catalogue ingestion clarification — 2026-11-22

- **Owner clarification:** Use the G6-approved Supabase architecture as PlateCoach's central backend/data platform: Supabase PostgreSQL stores the canonical food catalogue, nutrition values/provenance, profiles, goals, meals, weight and workout records; Supabase Auth provides authentication; Supabase Storage may hold food images/assets only where permitted and needed; RLS enforces user isolation. FastAPI provides authoritative nutrition calculations and recommendation APIs. Offline ML trains only on audited, rights-cleared datasets and serves an evaluated model through FastAPI.
- **Storage boundary:** Do not add another database or duplicate durable application data without a justified approved architecture reason. Synthetic data is confined to isolated development/testing and cannot populate the production food catalogue.
- **Roadmap:** After M0, the real food-data ingestion, validation, quarantine, review, versioning and idempotent promotion pipeline into Supabase PostgreSQL is an explicit M2 deliverable. Rights-cleared source selection and separate milestone authorization remain prerequisites.
- **Not authorized:** This clarification does not provision Supabase, incur costs, approve data rights, start M1/M2, or change M0's open PostgreSQL verification blocker. RG-01–RG-07 remain pending. Historical D-0006 records the earlier candidate stage; this owner clarification reflects the subsequent approved G6 direction.


## M0 PostgreSQL verification method correction — 2026-11-22

- **Owner instruction:** Do not use the prior standalone PostgreSQL 18 installation plan. Use the official Supabase CLI local stack for M0 security verification.
- **Local boundary:** Use a unique temporary CLI project, reviewed synthetic-only fixture, localhost binding and port 55432; do not link a hosted project or apply the repository's unverified migration. Tests should cover role flags/membership/ownership/grants, RLS, A/B isolation, signed local Auth JWTs, FastAPI claim handling and pool cleanup, plus indirect workout/weight/recovery access through views/functions/RPCs.
- **Hosted boundary:** Actual hosted project role/schema/JWT signing configuration, deployment networking/secrets and provider operational claims require a separately authorized hosted project and applicable RG gates.
- **Current environment:** Supabase CLI/Docker absent, Node 22/npm 11 present, WSL status denied, RAM unknown, OS registry metadata needs compatibility confirmation. No installation or runtime test occurred. M0/R-45 remain open.

## Owner direction and data source disposition — 2026-11-22

- **Owner decision:** Prioritize product implementation workstreams (data-source audit, Supabase schema/migrations, real data ingestion, legitimate nutrition-model work and FastAPI/React integration) despite incomplete M0 runtime-security verification. Do not redefine milestone scope or bypass production release gates. Keep R-45 and RG-01–RG-07 pending; avoid Docker/WSL work unless a concrete task requires it.
- **Source selection:** USDA FoodData Central Foundation Foods is selected as the initial generic food-composition source because USDA publishes it under CC0 1.0 and provides source documentation, versioned downloads, units and portion metadata. This is not a claim of India coverage or professional/legal release approval; exact release audit remains pending.
- **Open source decisions:** Open Recipe Corpus remains only a candidate pending per-record rights/provenance and share-alike review. Food.com interaction rights do not establish the required product/model-use rights; it is not selected. No suitable rights-cleared real preference interaction dataset or recommender algorithm is selected. No model result exists.
- **No operational authorization:** No hosted Supabase, paid service, deployment, production migration or real-user collection is authorized by the reprioritization.

### Evidence addendum — FDC snapshot acquisition and staging — 2026-11-22

- The official USDA FoodData Central Foundation Foods October 2026 JSON release was acquired under its CC0 1.0 terms and processed outside the repository. The actual staged snapshot identity and observed quality counts are recorded in `docs/03-engineering-feasibility/DATASET_SOURCE_AUDIT.md`.
- This closes the source-acquisition and initial snapshot-inspection task for this release only; it does not establish India coverage, approve any recipe/interaction source, approve model training, or authorize publishing catalogue rows. The Supabase migration remains unapplied and unverified.
- No change to M0–M5 definitions or release-gate status. M0/R-45 and RG-01–RG-07 remain open.

## 2026-11-29 — ML-07 owner authorization: Restrain experimental fitting

- **Status:** Explicitly owner-approved in the ML-07 request, conditional on the stated safeguards.
- **Decision:** Restrain minimized individual Taste ratings are approved for local experimental model fitting and validation under the documented dataset-level CC BY 4.0 disposition. The exact approved ML-06 protocol checksum is `6bad6c21bd8ed726c633f260eac3f6179c92d4e1021c57672d66ea9e8c248849`; preserve source/split hashes, train-only preprocessing, participant/food separation, support/query separation and 52-block dependence accounting.
- **Scope:** Global/statistical mean, rating bias, name-only and name+category regression and inference-only feedback calibration. Final-test evaluation, production deployment, public model distribution and unresolved datasets are excluded. No first-party shared-model training, nutrition/identity fabrication or clinical/workout/weight/recovery features.
- **Execution record:** `ML07_TRAINING_AUTHORIZATION.json` supplies the source-bound local approval without rewriting the historical proposed-protocol artifact. This does not close M0/R-45/RG gates or authorize any hosted/frontend activity.


## 2026-11-29 — OWNER-ML08: bounded Restrain validation revision

- **Owner decision:** Authorizes one validation-only model/personalization revision using already qualified Restrain, preserving original ML-07 evidence, participant/food-disjoint splits, locked final tests and the two-point practical-improvement target. No automatic subsequent tuning, production promotion or unrelated work.
- **Pre-fit implementation:** `ML08_PROTOCOL_AMENDMENT.json`, SHA-256 `40cd09afd1a42b98bec9c7acf4e0bc95af8fc575f545a26f51edb63b70f07118`, defines the 34-candidate grid, solver tolerances, matched support panels and block-based uncertainty before fitting. Retains original protocol hash `6bad6c21bd8ed726c633f260eac3f6179c92d4e1021c57672d66ea9e8c248849`.
- **Measured result, not owner approval:** All revised candidates converge. Best unseen-food gain 1.0924 points is below 2.0; equally calibrated personalization advantages have intervals including zero. **NO-GO for final-evaluation nomination**. Stop this bounded search; no final-test access or further fit is implied. See `ML08_VALIDATION_RESULTS.md`.
- **Gates:** Experimental results do not close M0, R-45 or RG-01–RG-07. Model distribution, production, first-party training and prohibited feature use remain outside scope.


## 2026-11-29 — OWNER-ML08B: Food.com local academic experiment and local-rights assertion

The owner reprioritized Food.com before ML-09 enrichment, authorizing local academic experimentation subject to a defensible experimental-use disposition. The source-specific bounded protocol and disposition were recorded before fitting; original ML-05 and all Restrain evidence remain unchanged. Experimental protocol SHA-256 `71c074f5c4813a446c75f59b5c689b3beae3cb86913a33acf0c0f714643a987e`.

During the run, the owner explicitly stated that they had acquired rights for local use and instructed continuation. This is recorded as **owner-asserted local-use rights**, not an independently inspected grant or commercial clearance, in `ML08B_OWNER_LOCAL_RIGHTS_ASSERTION.json`. It supplements the pre-fit disposition without rewriting it, expanding the search or unlocking final tests. Existing shared source-approval guards remain unchanged.

No public model distribution, commercial deployment, final-test scoring, Supabase/frontend/database work, new source acquisition or M0/R-45/RG closure is authorized by this experiment. Source dates and scales remain distinct; any combined-learning assessment must not merge Food.com 1–5 reviews with Restrain 0–100 taste labels.


**ML-08B measured outcome:** Completed actual local fitting/validation, with original source/split/Restrain hashes unchanged. Owner-asserted local-use rights were honored without changing commercial-rights disposition. No candidate establishes useful overall/personalization superiority; ridge cap and fixed SGD budget limit algorithm-family conclusions. Keep current models experimental and final tests locked. Full results/commands in `ML08B_VALIDATION_RESULTS.md`; no ML-09 execution or production approval follows automatically.


## ML-11 owner decision, 2026-11-29

Owner approves Option B backend experimental pairwise integration and preparation for a controlled consent-based beta. Activation and genuine collection remain subject to applicable consent/privacy gates. Default deterministic mode and individual isolation are implemented. Local memory storage provides a demonstration adapter. Hosted changes, frontend work and external experimental weight promotion are excluded.


## Owner ML engineering handoff - 2026-11-30

ML-14 accepted as locally validated. Owner requests a pause on further standalone ML development and consolidation into the active DB workstream. No approval to deploy migration eight or activate beta collection is inferred. Controlled beta evaluation is the next ML milestone only after hosted integration and applicable consent/privacy approval. Preserve five advisory entries for maintenance with deployment-path assessment.
