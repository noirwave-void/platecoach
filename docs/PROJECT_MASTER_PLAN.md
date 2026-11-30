# PlateCoach Project Master Plan


## ML engineering handoff - 2026-11-30

Owner accepts ML-14 as locally validated and pauses standalone ML development. Remaining hosted preference integration belongs to the active DB/runtime workflow. Consolidated checklist is now at the top of docs/06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md, covering separately authorized migration eight, third restricted runtime role, Supabase refresh, API routing, authorized two-owner persistence/restart verification, deterministic fallback and disabled mode. Existing runtime configuration still supports only two passwords and strips preference credentials; its third-role extension remains an explicit DB task. Five build-tool advisories are retained with conditional static-runtime versus dev/build exposure assessment in the existing npm triage. Next ML milestone is controlled beta evaluation after hosted integration and consent/privacy approval. No new deployment scripts, migration execution, beta collection, model training or dependency changes.


## DB committed-setup resume - 2026-11-29

DB checkpoint: owner reports seven migrations committed. Resume the already-authorized exact catalogue setup after fingerprint/history/security reconciliation; no migrations repeated. Prepared command and runtime configuration are tested locally. Agent-hosted access is unavailable, so actual completion remains pending. See docs/06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md.

## DB fast-track checkpoint — 2026-11-29

Single-command schema/catalogue setup is prepared in the existing deployer. Revised non-superuser-compatible baseline `20261129-pg17-role-creator` passed all seven migrations, 219 backend tests and SQL security fixtures locally. Hosted rollback/exact suppressed P0001 remain unverified because the agent has no migration variable. Revised schema/import/source approval/publication require explicit owner approval; [existing handoff](06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md) contains the one command and exact prompt. No hosted changes, new provider/cost or release-gate closure. Next: owner-approved execution and review of actual completion output.

## 2026-11-29 — ML-08B Food.com private experiment completed

Owner prioritized Food.com and explicitly asserted acquisition of local-use rights. Recorded that assertion separately from independently verified grants/commercial clearance; pre-fit experimental disposition and protocol remain pinned. Original ML-05 partitions/artifacts and every ML-07/08 Restrain manifest/model/result hash are preserved. No final-test labels decoded or scores calculated.

Actual strict fitting used 1,059,479 training / 132,435 validation ratings. Snapshot-limited models reused existing eligibility: 1,051,044 train / 131,172 validation. Trained bias, observed-rating-only MF, content/residual ridge and gradient boosting, plus predefined hybrid blends; popularity/global mean reused training statistics. Snapshot event MAE/RMSE: rating bias **0.445599/0.716529**, MF **0.445582/0.716538**, content **0.493589/0.737316**, boosting **0.458073/0.713139**, bias/content **0.448468/0.714014**. All stars remain on 1–5 scale; no raw Restrain comparison.

No meaningful overall or matched-personalization improvement is demonstrated. Pure-content unseen-recipe macro gain **0.002536**, CI **[-0.000436, 0.005439]**; both-unseen gain **0.015322**, CI **[0.012396, 0.018231]**, is small/exploratory. Three-support hybrid gain **0.001088**, CI spans zero; five-support gain negative. In full-catalogue 64-user retrieval, popularity hits 1/64 and other models 0/64. Both content ridge solves hit the 300-iteration budget, so numerical convergence is not claimed; MF/boosting also use bounded budgets. No blanket verdict against the dataset/model families.

**50 focused tests passed, two all-missing synthetic-fixture warnings; four modules compile.** Verified 1,577,853 saved predictions and 32 fresh-input round trips; corrected a helper-only float32 fallback precision mismatch without refitting. Total run 511.77 s. Models, predictions, hashes and metadata remain ignored under `data/ml08b/foodcom-private-validation-v1/`. Report, actual commands, cohort/Indian metrics, costs and limits: `docs/03-engineering-feasibility/ML08B_VALIDATION_RESULTS.md`.

**Decision / exact next objective:** retain Food.com as an owner-authorized local research benchmark; **NO-GO for current-model final evaluation or production**. Propose ML-09 around a Food.com-specific practical target and one convergence-controlled inductive user/content model (or explicit feedback fold-in), with identical calibrated baselines and snapshot limitations. No new tuning, source discovery, Restrain fit, rating merge, final-test opening, Supabase/database/frontend work, spend or M0/R-45/RG closure occurred. No owner action is needed to finish ML-08B; a future increment remains a separate decision.

## DB authorized execution checkpoint — 2026-11-29

Revised baseline deployment is now explicitly owner-authorized; owner reports ready hosted preflight. Existing wrapper/pins inspected, seven file hashes verified and 50 focused tests passed without hosted connection or modifying migrations. Next objective is actual owner-run guarded schema deployment and review/reconciliation of its output, per [handoff](06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md). Prior authorization-pending status is superseded; no catalogue/test-user or release-gate authorization is added.

## 2026-11-29 — DB baseline correction checkpoint

Authorized local correction/revalidation completed on actual PostgreSQL 17.12 with pg_stat_statements 1.11 present before all seven migrations. **203 tests passed, no skips**, plus complete two-user SQL fixture and standalone role/denied-query audits. Original foundation retained with checksum; revised manifest/pins tracked. Consolidated owner-run read-only hosted preflight is next, then separate authorization for this revised schema baseline. No hosted deployment, real catalogue ingestion/publication or gate closure. [Execution evidence](06-architecture/PG17_BASELINE_CORRECTION_RESULTS.md). This supersedes the prior immutable-foundation compatibility blocker only; M0/R-45/RG obligations and other workstreams remain unchanged.

## 2026-11-29 — ML-08 bounded validation revision complete: NO-GO for final evaluation

The owner authorized one bounded validation-only revision; amendment `ML08_PROTOCOL_AMENDMENT.json` was pinned before fitting (SHA-256 `40cd09afd1a42b98bec9c7acf4e0bc95af8fc575f545a26f51edb63b70f07118`). Original ML-07 protocol, source/split checksums, models and results are preserved. Final tests remain locked; 4,459 test/cross-holdout rows skipped before label decoding.

Completed 24 ridge, four Elastic Net and six content/residual-bias variants across word/character/category representations. All 34 converge; exact Cholesky and CG predictions agree within 5.91e-9. Best unseen-food participant-macro MAE/RMSE is **25.3141/26.3688**, versus unchanged strongest rating-bias baseline **26.4065/27.4546**. Gain **1.0924**, exposure-block 95% CI **[0.6033, 1.5991]**, fails the unchanged **2.0-point** practical target. Best pure content MAE 26.4511 does not beat rating bias.

Matched-query three-support calibration improves over equally calibrated rating bias by only **0.0877** (CI **[-0.0136, 0.2027]**); five-support gain is **0.0448** (CI **[-0.1720, 0.2800]**). Individual-information/semantic-feature limitations and disconnected exposure blocks remain; numerical convergence is resolved. All intervals remain exploratory after repeated validation use. No ranking metrics or Indian-food/production transfer claim.

**43 focused tests passed**. Verification confirms 34 serialized artifacts, 7,946 prediction round trips, unchanged ML-07 hashes and identical support/query event panels. End-to-end fitting/validation took 172.21 s; all data/models remain ignored under `data/ml08/restrain-validation-v1/`. Executable code: `revised_content.py`, `train_ml08.py`, `diagnose_ml08.py`, `verify_ml08.py`; tests `backend/tests/test_ml08.py`. Full commands, convergence, coverage, costs, uncertainty and ablations: `docs/03-engineering-feasibility/ML08_VALIDATION_RESULTS.md`.

**Exact next objective:** retain this completed experiment and make an evidence-based scope decision about richer permitted food/context descriptors or within-person evidence before authorizing any further model development. Do not automatically tune again or open final tests. No immediate owner action is needed to complete ML-08. No production promotion, database/Supabase/frontend changes, new dataset work, spend, collection or M0/R-45/RG gate closure.

## 2026-11-29 — ML-07 first real Restrain training and validation complete

Owner-approved source and protocol checksums were verified and recorded before fitting. Restrain only: 13,068 training ratings; validation cells 2,040 unseen-food, 1,664 unseen-participant, 269 both-unseen. Existing splits preserved; 4,459 final-test/cross-holdout rows skipped before label JSON decoding. No final-test score, other-source training, first-party training, production/model-distribution permission or unrelated app/database/frontend action.

Nine actual fits completed (mean/category-mean/rating-bias plus six content-grid instances), with five selected model artifacts, checkpoints, predictions, attribution, dependencies, seeds, durations and manifests in ignored `data/ml07/restrain-validation-v1/`. **38 focused ML/domain tests pass**; actual artifact round-trip predictions passed. Total fit 41.66 s; run including 10,000-draw dependence-aware uncertainty 329.39 s.

Unseen-food participant-macro MAE/RMSE: rating bias 26.4065/27.4546; name-only 27.0298/28.0972; name+category 26.8862/27.9407. Selected content gain versus category mean is only 0.1653 VAS (block 95% CI [-0.0215, 0.3942]), below the approved two-point practical target. Matched three-support calibration: MAE 28.5662 -> 28.2980, gain 0.2682 (block CI [-0.1383, 0.6724]); useful personalization is not demonstrated. No superiority or promotion claim.

Diagnostics expose missing name coverage (15/62 unseen-food vectors empty), sparse support similarity and nonzero gradients after fixed 100 steps. See `docs/03-engineering-feasibility/ML07_VALIDATION_RESULTS.md` and the source-bound `ML07_TRAINING_AUTHORIZATION.json`; original approved protocol checksum is unchanged. Experimental fitting authorization is satisfied, not pending; final tests/production/public distribution remain explicitly unauthorized. M0/R-45/RG gates unchanged.

**Exact next objective:** propose and pin a validation-only revision for convergence-controlled/intercept-aware regression, train-only subword/name coverage and a fair shrunken user-residual feedback baseline, preserving current source/splits and locked final tests. No further owner action is needed to finish this completed run; no repeated dataset discovery/preprocessing is needed.


## 2026-11-29 — ML-06 alternative qualification completed

Recovered the failed Restrain download without repeating completed downloads or Food.com work. Public rating/catalogue/consent files pass publisher SHA-256; no partial file remains. Actual candidates: Restrain 21,500 Taste ratings / 2,150 participants / 520 foods; UCI 18,182 rows, 15,795 retained pairs / 12,420 reviewers / 100 recipes; Japanese 178,304 liking ratings / 199 participants / 896 images. Authoritative ignored qualification bundle: `data/ml06/qualification-v4/`.

Restrain is the recommended **experimental candidate**: dataset/component CC BY 4.0 and public-anonymized-data consent evidence captured; minimized exports exclude clinical/demographic fields and image assets. 520/520 source descriptor joins verified; zero USDA identities promoted, 33 ambiguous lexical candidates / 487 unmapped, 457 shared name-token representations. Its graph has 52 disconnected ten-food blocks; content generalization is the priority. Japanese dataset grant is absent; UCI chronology/upstream provenance and sparse positive reviews remain limitations.

Implemented bounded resumable acquisition, minimized adapters, original-scale/group guards, disjoint splits, train-only name features, statistical baselines and guarded L2 content regression with explicit inference-only feedback. **35 focused tests passed**; no real model fitted. Source-bound fit guard refuses absent approvals. Exact evidence, methods, readiness matrix and proposed pinned protocol are in `docs/03-engineering-feasibility/ML06_QUALIFICATION.md` and `ML06_RESTRAIN_PROTOCOL.json`.

**Actual training NO-GO pending owner acceptance of that specific Restrain rights disposition and evaluation protocol.** Proposed first authorized execution: validation-only name-only versus name+category content regression against mean/bias baselines, testing unseen-food MAE and separate three-rating new-user calibration. Test cells remain locked; no broad discovery needed. No Supabase/application-database/frontend/deployment/outreach/spend or real-user collection; existing work preserved and no M0/R-45/RG closure.


## 2026-11-29 — ML-05 dataset resolution and training preparation

ML-only implementation complete: new `platecoach_ml` package (`prepare.py`, `core.py`, `experiment.py`), synthetic contract tests and `docs/03-engineering-feasibility/ML05_IMPLEMENTATION.md`. Hash-verified prior audit reused; actual local bundle `data/ml05/foodcom-prepared-v4/` contains 1,324,349 strict interactions (1,059,479 / 132,435 / 132,435), separate limited-snapshot exports, 518,343 accepted snapshot recipes and explicit quarantine/missingness/train-only sparsity/cohort evidence. Stable HMAC user/recipe scope retained; no USDA ID mapping or imputation. Raw and generated data remain ignored.

Implemented approval-gated popularity, regularized rating bias, content preference and experimental hybrid, chronological publication/candidate controls, cold/new-item/Indian cohorts, MAE/RMSE/NDCG/Recall/HR/coverage, paired user bootstrap and independent nutrition/eligibility violation audit. **28 focused tests pass**; modules compile; synthetic end-to-end/reproducibility checks pass. Actual real-source experiment invocation refused before fitting as intended. No real model metric or useful-transfer claim.

**NO-GO for actual training:** Food.com upstream rights and evaluation protocol remain unresolved. Primary UCI 911/232 pages provide CC BY 4.0 alternative candidates; neither is a direct nutrition-recipe substitute. No acquisition/fitting of alternatives, permission outreach, Supabase/deployment/frontend work or gate closure. Existing database work is preserved as separate history; M0/R-45/RG decisions unchanged.

**Exact next objective / owner decisions:** inspect UCI 911 licensed files and provenance without fitting; resolve source-specific permitted uses and approve source-bound temporal/content/cohort/relevance/threshold/uncertainty protocol before any external fit or locked-test scoring. No immediate owner action is required for completed preprocessing/test infrastructure. Full commands, evidence limits and file inventory are in the ML-05 report.


## 2026-11-28 — PC-ML-DATA-001 Food.com qualification

Owner-authorized dataset qualification is complete locally alongside the independent database workstream. Actual ZIP CSV audit: 522,517 recipes; 1,401,982 reviews; 271,907 reviewers; 1,324,349 structurally valid explicit 1–5-star interactions from 234,559 users on 265,662 recipes. Recipe/review IDs and reviewer–recipe pairs are unique; 19 orphan reviews and 1,399 pre-publication reviews are recorded. Indian category/keyword union is 6,239 recipes (1.19%). All rows have finite nonnegative reported nutrients, but missing servings, ingredient/quantity mismatch, extreme values and nonfood categories prevent treating numeric completeness as nutrition qualification.

**Disposition: not qualified for training.** This is irkaal Food.com Recipes and Reviews, distinct from shuyangli94's previously audited dataset. Reported CC0 is not verified original-source training/distribution permission. Direct source page evidence supports per-serving nutrition; recipe historical versions, serving normalization, safety/catalogue links and the final evaluation protocol remain unresolved. No permissions outreach, model training, fabricated labels, first-party training events, Supabase/frontend change or gate closure occurred. M0 remains incomplete; R-45 and RG-01–RG-07 remain pending.

Created `scripts/qualify_foodcom.py`, `scripts/foodcom_transfer_diagnostics.py`, `backend/tests/test_foodcom_qualification.py` and `docs/03-engineering-feasibility/FOODCOM_QUALIFICATION_REPORT.md`. Raw and minimized audit data/key remain ignored under `data/`. Source archive is preserved. See the report for measured EDA, hashes, field compatibility, exclusion rules, proposed chronological split and metric definitions.

Verification: Python 3.11.6 existing backend environment; parser tests 10 passed (initial overescaped test fixture corrected after 1 failed/9 passed); full backend suite 83 passed, 1 skipped, one existing Starlette deprecation warning. Actual audit commands and Git ownership-error workaround are documented in the report. No SQL runtime/security result is claimed.

**Exact next objective:** resolve the source-specific permitted-use/provenance determination without outreach unless separately instructed; approve serving/historical-feature/label/split qualification before any experimental training export. Keep database runtime/importer validation independent and preserve PC-DATA-003/004 state. No owner action is needed to reproduce this local audit; future rights/protocol/model acceptance remain owner decisions.


## Product direction

PlateCoach is an intelligent, ML-powered fitness and nutrition companion for people seeking fitness improvement without affordable access to personalized guidance. The long-term product connects nutrition, meals, training and reported recovery to explainable next actions. The owner has approved the first-release nutrition-only recommender boundary, G4, G5, the Project Blueprint and G6 System Architecture as the agreed technical direction. Workout tracking remains P0 independently; training-aware recommendation and trained recovery intelligence are deferred. Supabase Auth, PostgreSQL/RLS and Storage where permitted/needed are the approved central data-platform direction; exact project, region, terms and remote provisioning remain gated. Dataset/model decisions remain open. M0 was separately authorized on 2026-11-20 and M1+ remain separately gated.

## Status and source of truth

- **DB-only monitoring update — 2026-11-29:** Official-source conditional exception for exact pg_stat_statements 1.11 monitoring objects implemented with role masking/PostgREST proof and shared pre/post checks. Consolidated command reports all independent blockers including the preserved foundation migration's incompatible blanket view assertion. 166 offline tests pass, 1 skipped; no hosted action or seven-hash changes. Next review actual consolidated output and a compatible reviewed execution baseline; do not execute migrations or close R-45 from offline evidence.

- **DB-only update, 2026-11-29:** Owner-run PUBLIC-view preflight reporting added; no hosted mutation or platform exception. Exact view/permission/dependency evidence is still needed to classify the observed blocker. All seven migration hashes preserved; offline suite 113 passed, 1 skipped. Next: execute `scripts/inspect_supabase_views.py` locally and review the actual object before any narrowly justified exception. See `PUBLIC_VIEW_PREFLIGHT_REPORTING.md`.

- **Latest PC-DB-005:** Native PostgreSQL execution completed locally, replacing the prior runtime block for exercised flows. Ordered migration chain plus forward permission correction, 84 backend tests/no skips, complete security fixture/audits and real-bundle import/retry passed. PG serving footprint 16.99 MiB including indexes/TOAST/source metadata. Hosted target unchanged; simulated Auth evidence does not close hosted JWT/RLS/provider/gates. Next: separate hosted authorization/history reconciliation and target-specific checks. See `POSTGRES_RUNTIME_RESULTS.md`.

- **Latest — PC-DATA-004:** Serving-reference compatibility implemented in a forward migration; historical snapshots retained. Local reference/runtime guard contracts pass (full suite 83 passed, 1 PG test skipped). Next execute the dedicated native PostgreSQL validation procedure in `SUPABASE_INGESTION_EXECUTION_PLAN.md`, then R-45/pool/real-bundle checks. Hosted history reconciliation, migration, import and publication remain separately authorized steps. No milestone redefinition or gate closure.

- **Latest increment — PC-DATA-003:** Compact catalogue preparation plus batched idempotent importer logic complete locally. Real-bundle import/retry passed in a disposable SQLite harness; 66 backend tests pass. Full observation master is preserved outside serving tables. Plan 20–35 MiB/retained compact PostgreSQL release pending exact PG measurement; do not treat SQLite measurements as PostgreSQL size/RLS proof. Next: disposable-PostgreSQL SQL/import/publication/RLS evidence and compatible meal/event source references. See `COMPACT_SERVING_CATALOGUE_REPORT.md`. No hosted change or milestone closure.

- **Latest increment:** PC-DATA-002 expanded local USDA staging completed, 2026-11-28. Foundation/FNDDS/SR Legacy: 13,648 foods, 13,588 complete vectors, 1,019,238 nutrient observations, 36,868 portions and 62 quarantined records/observations. All complete rows passed through the offline nutrition/candidate pipeline; 60 backend tests passed. Raw ZIPs preserved and raw/generated artifacts ignored. See `docs/06-architecture/USDA_EXPANDED_CATALOGUE_REPORT.md`. Supersedes prior per-increment counts below; no milestone/release gate is closed.

- **Lifecycle:** Part 02 implementation; M0 remains incomplete. The owner has explicitly authorized the PC-DATA-001 source/schema/ingestion/ML/API workstreams to advance despite that verification gap; this sequence exception does not redefine milestones.
- **Current phase:** Part 02 — PC-DB-ML-003 local migration-validation and nutrition-pipeline implementation; M0/R-45 remains a production blocker. No hosted migration, paid service, deployment or real-user collection.
- **Current iteration:** PC-DB-ML-003. USDA FDC Foundation Foods is selected for initial generic composition and its October 2026 snapshot is staged outside Git; recipe and interaction rights remain unresolved. Deterministic nutrition and ML-ready feature preparation are implemented locally; all 57 backend tests pass on Python 3.11.6. The real snapshot maps to 364/424 complete calculation foods under explicit USDA energy-method precedence; incomplete rows remain excluded. RG-01–RG-07 remain mandatory and pending. Iteration 1B participant research remains unperformed and separately gated.
- **Development Supabase:** Owner confirmed the intended target reference as `platecoach` (`ublmaovyouwryajqrnwx`). This confirms project identity only; remote history/schema remain unverified in this iteration. No dashboard/CLI check or DB mutation was performed; see `SUPABASE_DATABASE_FOUNDATION_ASSESSMENT.md` for prior observations and limitations.
- **Repository:** `C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach`.
- **Branch:** `fresh-main`.
- **Frontend:** G6-approved direction is a focused refactor of React/Vite with incremental TypeScript for new/refactored modules.
- **Persistence:** Approved direction is Supabase Auth, Supabase PostgreSQL/RLS and Supabase Storage only for permitted assets where needed, with a separate FastAPI nutrition/calculation/recommendation boundary. No duplicate application data store. Specific project, region, terms and deployment remain gated pending due diligence, RG-07 and owner authorization.
- **Data:** FDC Foundation Foods selected for generic composition under CC0 1.0; no India-complete source, recipe source or rights-cleared recommendation-interaction dataset selected. No recommender algorithm or model result exists.
- **Agent ownership:** Codex owns Part 01. Cursor's primary implementation role begins in Part 02 after Project Blueprint approval. See `docs/AGENT_WORKFLOW.md`.

## Workstreams and gates

| Workstream | Status | Exit evidence / gate |
|---|---|---|
| Part 01 — Problem discovery and product definition | Planning deliverables accepted to date | Primary user evidence remains unperformed and separately pending research authorization |
| Part 02 — User and market research | Secondary research complete | Primary user evidence still pending owner authorization and execution |
| Part 03 — Technical/product feasibility | Complete for planning evidence | Iteration 3 pack and G6 architecture cover repository, alternatives, ML/data feasibility, privacy, cost and roadmap. Dataset/algorithm/provider decisions remain open. |
| Part 04 — Requirements engineering | G4 approved by owner | OD-01/04/18 and P0 baseline reconciled; OD-05/13/14/15 directions and provisional OD-21 remain; RG-01–RG-07 are mandatory pending downstream gates. |
| Part 05 — Project planning | G5 approved by owner | M0–M5 sequence and ₹0/balanced assumptions remain; no dates or paid services authorized. |
| Part 06 — Architecture and technical design | G6 owner-approved 2026-11-20 | Agreed technical direction; no provider/region selected or provisioned. Part 02/M0 require separate authorization. |
| Part 07 — UX and visual design | Not started | Validated flows/prototypes and usability criteria |
| Later parts — Build, test, integration, deployment, maintenance | Not started | Follow approved blueprint; deployment/data collection require separate authorization |

## Principles and constraints

- ML is a central product capability, with nutrition recommendation and training/recovery intelligence as primary domains. Keep deterministic calculations separate from predictions; do not claim direct physiological measurement without suitable evidence.
- Dataset selection follows the problem definition. Food.com is optional; preserve existing datasets/research as candidate assets. Never fabricate training data or scores.
- Supabase is the approved central backend/data-platform direction under G6. This does not authorize project creation, remote provisioning, spending or deployment; retain provider/region/terms due diligence and RG-07 gates. Do not add another application database without a justified architecture decision.
- Treat profile, nutrition, health-adjacent, and fitness data as sensitive. Define privacy, consent, retention, access, and deletion requirements.
- No public production deployment or real-user data collection is authorized.
- Preserve existing application files, datasets, and research artifacts during assessment.
- Iteration 3 candidate architecture, dataset candidates and MVP are proposals only; none is an approved implementation decision.
- India-first and the complete 72-item P0 baseline are owner-approved. Other decisions include age eligibility 18+, required P0 weight tracking without daily/recentness gate, ₹0 initial spend and balanced priority. Self-attestation remains a proposal pending privacy/legal review.
- G4 is owner-approved. Seven specialist/provider reviews remain mandatory downstream gates and do not alone block G4 when affected behavior is bounded/testable. The owner-approved ML boundary keeps first-release food ranking nutrition-only; workout tracking remains an independent P0 capability, recovery check-in collection is deferred, and training-aware ranking/trained recovery remain later-gated.
- Owner-approved OD-05/13/14/15 directions and provisional OD-21 are reflected in requirements. Release 1 excludes first-party user events/personal records from shared-model training; analytics is optional/off by default; development starts with synthetic/local data and rights-cleared external datasets. Formula no-target and medical/injury no-recommendation paths are required. RG-01–RG-07 are pending; affected production features and processing remain blocked.
- G6 approves a focused React/Vite refactor with incremental TypeScript, Supabase Auth/PostgreSQL/RLS (plus Storage for permitted assets where needed), centralized frontend service modules, authoritative Python/FastAPI goal and meal calculations, and a FastAPI recommender with a restricted RLS-enforced nutrition-only DB role. Supabase is the single canonical application data platform; do not duplicate persisted application records elsewhere without a justified approved design. Before any recommender database role, migration or DB access, prove the runtime role does not own application tables, hold superuser or BYPASSRLS, inherit privileged roles, or reach workout/weight/recovery through any privileged object. Dataset/algorithm and the absolute ML success threshold remain open; provider/region remain conditional on RG-07. M0/Part 02 are authorized only for M0 as of 2026-11-20; no later milestone is authorized.
- ₹0 permits local work with synthetic data and careful free-tier evaluation; it does not establish production-grade availability, backups, email, monitoring, licensing or real-user operations. Official terms/pricing were rechecked 2026-11-20 for G6; no paid service or infrastructure is authorized.

## G5 owner-approved — delivery milestones

**Planning basis:** balanced delivery means a reliable, testable end-to-end increment at each gate without unnecessary perfectionism or rushed shortcuts. Assumption: one developer at 10–15 focused hours/week; no calendar dates; ₹0 initial spend; no selected stack, provider or dataset. Week ranges are order-of-magnitude estimates, not commitments. External approvals, learning/setup and data blockers can increase elapsed time.

| Milestone | Scope and deliverables | Dependencies | Evidence / exit criteria | Effort | Main risks |
|---|---|---|---|---|---|
| M0 — Blueprint and engineering readiness | G4/G5/Blueprint/G6 are owner-approved; M0 execution was separately owner-authorized on 2026-11-20 and is in progress; recommender-role database proof remains a blocking exit criterion. No provider project or provisioning. | M0 authorization is satisfied; actual local role/catalog and denied-query evidence blocks M0 exit; provider due diligence remains required before provider selection/use. M0 must validate recommender-role privilege isolation. | Approved G6 ADRs; threat/data-flow and requirements-to-test plans; role ownership/privilege/access proof; ₹0 feasibility boundary. | 1–2 weeks after decisions (prior estimate only) | Unresolved dataset/provider decisions; zero-spend constraints may prevent suitable production operations. |
| M1 — Identity, persistence and access foundation | After implementation authorization, develop and test auth/profile foundations, scoped persistence, environment/secrets handling and migrations with synthetic/local data. | M0 approvals and implementation authorization; architecture decision; RG-04/05/06/07 controls before production storage or real users. | Auth lifecycle, account-isolation tests, export/delete foundations, provider limits recorded; no real-user data before applicable gates. | 2–4 weeks | Free tier may lack suitable security, persistence, backup or support. |
| M2 — Core nutrition, workout and progress workflows | After M0 and separate M2 authorization, build goals/calculator, the real rights-cleared food-catalogue ingestion/validation/quarantine/reviewed-promotion pipeline into Supabase PostgreSQL, provenance-aware foods/portions, meals/totals/history, required weight log/dashboards, independent workout CRUD/history and account export/delete. Use clearly segregated synthetic/local fixtures only in isolated development/testing; never promote synthetic/dummy catalogue records to production. Supabase Storage may hold permitted assets when needed; PostgreSQL remains canonical for catalogue metadata and application records. | M1; approved requirements and source/use-rights decision; RG-02 before production goal-target calculation; RG-01 before numeric meal-safety behavior. | Trace-linked tests; ingestion rights/provenance/quality manifest, validation/quarantine report, idempotent promotion and rollback evidence; missing weight never gates access; workouts remain outside recommender access; gated features stay disabled until review. | 3–4 weeks (prior estimate; added pipeline scope may change estimate) | Catalog rights, source quality, India coverage, OD-01/04/18 semantics, professional gates and separation. |
| M3 — Nutrition-only ML data and recommender | After separate data approval: rights/quality audit, reproducible features/baselines, leakage-safe splits, fit/evaluate/version ranker, explanations and feedback. | Rights-cleared external data; M2 nutrition context; valid labels; threshold fixed before locked final test; nutrition-only feature allowlist. | Rights manifest, actual metrics/uncertainty/coverage/cohorts, leakage checks and owner model acceptance. | 4–8 weeks only if usable data exists; otherwise blocked/no defensible estimate | Rights, sparse labels, coverage/improvement; first-party personal events cannot be Release 1 shared-model training fallback. |
| M4 — Integrated experience | Integrate approved profile, food logging, dashboards, workout/weight history and nutrition-only recommendations with fallback, explanation and feedback. Keep any feature under a pending release gate disabled or in synthetic/local-only mode. | M2 and accepted M3 model/API contract; frontend decision through G6; applicable gates for any enabled feature/data flow. | Journey/accessibility evidence, missing-data/fallback flows and nutrition-only allowlist proof; no unapproved UI feature exposed. | 2–4 weeks | Contract drift, gate bypass, cold start and frontend effort. |
| M5 — Release readiness and controlled-pilot decision | Complete isolation, export/delete, backup/restore, accessibility, performance, failure/rollback, cost and operational checks; prepare release decision. Public deployment and real-user production collection remain blocked. | M1–M4; all applicable RG-01–RG-07 passed; separate explicit owner release/data-collection authorization; zero-spend feasibility. | Release checklist, gate evidence, test evidence, lifecycle/incident process, model card, operational limits and owner go/no-go. No release while a mandatory gate is pending. | 2–3 weeks | ₹0 may preclude production requirements; no gate or owner authorization may be assumed. |

### Milestone acceptance coverage

| Milestone | Requirement / acceptance coverage | Exit condition |
|---|---|---|
| M0 | G4/G5/G6 gates; `OPEN_DECISIONS.md`, `RELEASE_GATE_REGISTER.md`, Blueprint and `docs/06-architecture/` | G4, G5, Blueprint and G6 owner-approved; separate M0/Part 02 authorization required before implementation. Role privilege/isolation evidence required before recommender DB access. |
| M1 | FR-001–003, FR-024; AC-01–03, AC-24, AC-31, AC-37 | Auth/session and account ownership tests pass; export/delete path is defined and tested. |
| M2 | FR-004–013, FR-022–024, FR-027, FR-031–032; AC-04–13, AC-22–24, AC-27, AC-47, AC-50 | Core records persist, totals are deterministic, weight cadence is optional, dashboards show missingness, and workouts remain outside recommender access. |
| M3 | FR-015–021, FR-025, FR-030; DATA-001/003/004; ML-001–006; AC-15–21, AC-25, AC-30, AC-33, AC-38, AC-45–46 | Rights-cleared reproducible model beats/does not beat baseline as actually measured; locked-test protocol, leakage checks and owner acceptance are evidenced. If data rights or acceptance fail, M3 remains blocked. |
| M4 | UJ-01–10; AC-01–30, AC-45, AC-47, AC-50 | End-to-end journeys, accessible/fallback flows and nutrition-only request boundary verified. |
| M5 | NFR-001–020, SPS-001–009, SAFE-001–007; AC-31–51; RG-01–RG-07 | Every applicable downstream gate passes with evidence; production release/collection also requires separate owner authorization. |

**Indicative total:** 14–25 focused weeks if mostly sequential, at the assumed capacity and with M3 data available. Excludes research, approval waits, procurement, learning/setup overhead and M3 data blockers. This is not a dated delivery commitment.

### Zero-spend feasibility snapshot (official sources accessed 2026-11-20)

Examples only; architecture is recommended but not yet accepted. No account/resource creation is authorized. Prices/terms were rechecked for G6 on 2026-11-20 and must be rechecked before provider selection/use.

- [Supabase pricing](https://supabase.com/pricing): capped Free resources, project limits, inactivity pausing and no automatic backups make uninterrupted service/backup assumptions unsafe at ₹0.
- [Firebase billing plans](https://firebase.google.com/docs/projects/billing/firebase-pricing-plans) and [Firestore pricing](https://firebase.google.com/docs/firestore/pricing): free quotas are bounded; some services stop after quota exhaustion, and enabling billing moves to a paid plan.
- [Vercel Hobby](https://vercel.com/docs/plans/hobby): free Hobby use is limited to personal/non-commercial use and quotas; do not presume suitability for a real-user commercial product.
- [Render free services](https://render.com/docs/free): free services may spin down, have cold starts/ephemeral filesystems and limited database retention; not a production persistence/backup guarantee.

The ₹0 boundary permits local development and only free-tier uses allowed by their terms. If rights, security, privacy, uptime, backups or support cannot be met within it, stop and present a costed option for explicit approval instead of upgrading or weakening controls.

## G6 architecture and M0 status — current approved state

The approved G6 documents are under `docs/06-architecture/`. Supabase PostgreSQL/Auth/RLS is the approved central platform; Supabase Storage is for permitted assets only when needed; FastAPI owns authoritative nutrition calculations and recommendation APIs. Owner clarifications specify incremental TypeScript; centralized frontend service modules; FastAPI JWT verification and a dedicated non-BYPASSRLS, non-owner, non-superuser, non-privileged-inheriting, RLS-enforced nutrition-only DB role; server-authoritative Python goal/meal calculations; and measurable model acceptance. M0 must verify there is no direct or indirect workout/weight/recovery access through grants, ownership, views, functions, schemas or other privileged objects. M0 was separately authorized on 2026-11-20 and remains in progress; runtime PostgreSQL security proof blocks closure. Dataset/model choice remains blocked by source rights and label/coverage audit; absolute HR@10 threshold and final test protocol remain owner decisions before locked-test access. RG-01–RG-07 remain mandatory/pending. M1+ remain separately gated. The owner reports a hosted development project exists; no production provider/region approval, hosted migration, subscription, deployment or real-user collection is implied.

## Next objective

Run local migrations and the synthetic SQL fixture on an authorized disposable Supabase/Postgres stack. No hosted migration or query is part of that work. The current 57/57 Python suite includes static migration contracts but does not prove SQL/RLS behavior. After database validation, continue service/API integration under the existing workstream authorization. Do not begin M1 or additional milestone work. R-45 and RG-01–RG-07 remain pending.

## Governance and release gates

The owner's governance revision is documented in `docs/04-requirements/RELEASE_GATE_REGISTER.md`. G4/G5/Blueprint approval and G6 authorization are distinct from downstream professional/provider release gates. M1 development/testing may use permitted synthetic/local data only after implementation authorization; feature activation and production readiness remain gated. All applicable RG-01–RG-07 gates plus separate owner authorization are required before public deployment or real-user production data collection.

## Owner-approved G5 planning assumptions

Retain M0–M5. Plan around one developer at approximately 10–15 focused hours/week. All durations are planning estimates, not delivery commitments. Priority remains balanced. Initial spending remains ₹0; no paid service, subscription, API or infrastructure is authorized without fresh owner approval. No calendar dates are introduced. Preserve current milestones/dependencies; refine estimates for feasibility. G5 is approved; M0 is separately authorized and in progress, while M1+ remain gated.









## Owner-authorized product workstream reprioritization — 2026-11-22

The owner directed immediate product advancement in five workstreams despite unfinished M0 environment verification: (1) dataset audit and source selection; (2) additive Supabase catalogue schema/migrations; (3) real food-data ingestion, normalization, validation, quarantine and versioning; (4) legitimate nutrition-focused model training/evaluation; (5) FastAPI integration with Supabase and the existing React UI. This changes execution sequence only; M0–M5 definitions, P0 requirements and release gates remain unchanged. M0 remains incomplete. No hosted Supabase provisioning, costs, deployment or production migration is authorized. R-45 remains a production blocker.


## ML-09 ML workstream update, 2026-11-29

ML-09 completed one Food.com individual content ridge experiment. Unseen-recipe and five-support MAE gains were 0.0011 and 0.0062 stars versus bias, below the pinned 0.02 target. Known-user retrieval had zero hits in 256 queries versus five for popularity. NO-GO for final evaluation. Proposed next evidence is a matched within-person choice with recorded exposure and a later held-out choice. See [ML-09 results](03-engineering-feasibility/ML09_RESULTS.md).


## ML-10 ML-only update, 2026-11-29

ML-10 pairwise local pilot implementation complete. L2 logistic A-minus-B model, separate five-outcome records, randomized source/versioned cards, individual support-only fitting, frozen later evaluation, approval/consent gates and participant bootstrap summary implemented. Prepared 11 real source-linked cards. 56 focused tests passed with two existing fixture warnings. Genuine collection awaits owner and privacy/consent approval. See docs/03-engineering-feasibility/ML10_PILOT.md for commands, pilot design and prespecified criteria. No genuine participant choices collected.


## ML-11 backend-only update, 2026-11-29

ML-11 backend integration complete. Authenticated recommendation/feedback/model lifecycle APIs use individual L2 pairwise learning over domain-eligible candidates, default disabled, with consent-gated shadow/beta modes. In-memory user transactions, idempotent feedback, source/versioned presentation snapshots, reset and frozen evaluation metrics implemented. Local source adapter and exact commands in docs/03-engineering-feasibility/ML11_BACKEND.md. Focused integration suite passed 22 tests with one dependency warning. Beta remains inactive. Persistent storage and reviewed distinct evaluation-pair scheduling remain explicit dependencies.


## ML-12 backend persistence, 2026-11-29

ML-12 implemented PostgreSQL individual preference persistence with a private profile-linked JSONB aggregate, FORCE RLS, restricted backend role, transaction-local verified claims and row-locked updates. Feedback idempotency, concurrent updates, restart recovery, consent withdrawal, reset/delete and deterministic database-outage fallback are covered. Actual local PostgreSQL 18.7 / FastAPI focused suite: 23 passed, one existing dependency warning. Draft migration 202611290001_individual_preference_state.sql awaits DB-workstream chain review and separately authorized hosted execution. Tests used a minimal synthetic profile schema, not the complete hosted chain. See docs/03-engineering-feasibility/ML12_PERSISTENCE.md. No hosted changes, beta activation or genuine collection.


## ML-13 frontend integration, 2026-11-29

ML-13 connected Coach preference controls to authenticated APIs with in-memory token handling, consent acknowledgment, initialization, explicit outcomes, status, reset and withdrawal. Frontend tests 34 passed, build/typecheck passed; backend focused tests 23 passed with one existing warning. Complete seven baseline migrations plus ML-12 applied to fresh PostgreSQL 17; signed-JWT HTTP, server/repository restart recovery and Chrome UI/mobile regression passed on synthetic fixtures. Source/local demo and hosted dependencies are in docs/03-engineering-feasibility/ML13_FRONTEND.md. No hosted changes or real beta activation.


## ML-14 hosted readiness, 2026-11-29

ML-14 wired Supabase sign-in/session restoration/refresh, removed the local token connector, bound pending UI actions to account identity and composed durable preferences through the existing restricted runtime pools and catalogue repository. Default mode remains disabled. Reused pending-ml12.json for the eighth-migration handoff. Actual results: 38 frontend tests, build/typecheck passed; full backend 228 passed / 35 opt-in skips / 3 existing warnings; local PG17 eight-migration, two-owner RLS, HTTP restart and SDK refresh/browser flow passed. Hosted credentials were absent, so live compatibility remains pending. Exact configuration and owner-run verification in docs/03-engineering-feasibility/ML14_READINESS.md.
