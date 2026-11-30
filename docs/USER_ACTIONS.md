# PlateCoach User Actions


## Current premium demonstration

Startup is unchanged: `& '.\backend\.venv\Scripts\python.exe' scripts/run_presentation.py`, then http://127.0.0.1:5173. Navigate Overview / Nutrition / Coach / Training / Progress / Profile. Profile opens a read-only overview; Edit Profile and Update Goals are separate modals. Coach has Recommendations and Personalize tabs, adjustable portions and two-meal options. Personalize ends after three acknowledged responses; neutral answers and skips complete questions but do not increase directional evidence. Use View Recommendations or optional Continue Personalizing. Recover a conflict with Load current question; a transient failure retains the answer for Retry answer. Existing synthetic learning is preserved. Actual screenshots are in data/presentation/screenshots/. Browser checks used connected Chromium because Chrome was not connected. Hosted integration stays paused.


## Presentation demo - start and five-minute walkthrough

Run from the PlateCoach repository in PowerShell using the existing Python 3.11 environment:

```powershell
& '.\backend\.venv\Scripts\python.exe' scripts/run_presentation.py
```

Wait for the ready message, then open http://127.0.0.1:5173. This starts FastAPI on 8010 and Vite on 5173. No Supabase passwords or accounts are needed. Keep the terminal open; Ctrl+C stops the two owned servers. The script refuses occupied ports rather than terminating unrelated processes. The first numerical-library load can take a little time. Session and learned weights remain in ignored data/presentation/demo.sqlite3 across restarts.

1. Home: use **Load sample week** (or **Explore the sample week** on a fresh demo). Alex is a synthetic participant; measurements are real USDA ingredient data. Show calorie/macro progress and explain the selected target.
2. Profile: open **Your profile**, walk through details, activity, goal and **Calculate my target**. Maintenance keeps broad meal eligibility; a deficit can legitimately make some candidates ineligible.
3. Meal builder: **Log a meal**, search **Bananas, raw**, select the SR Legacy result, choose a medium source portion (118 g), add food and save. The calculated 105 kcal immediately enters the dashboard. Diary's previous/next-day arrows show historical snapshots.
4. Coach: if a fresh learning demonstration is needed, expand **Inside this recommendation** and **Reset demonstration learning** (synthetic model only). Make 3-5 genuine choices between the presented meals, consistently selecting what the synthetic participant prefers. The learner refits after each directional response; ranking switches to model scores after three choices. Show moved-rank indicators, actual scores, solver convergence and weight norm. No ranking change is hardcoded. Log a recommended meal to show its USDA ingredients and updated nutrition constraints.
5. Progress: show sample weight history and calorie bars; log an optional weight and a workout with exercise sets. Weight/workout data is excluded from food-ranking features. Refresh or restart the demo to show session/model persistence.

**Architecture explanation.** React/Vite reuses the existing application components and deterministic Mifflin-St Jeor/activity/goal calculator. Same-origin /api requests proxy to the isolated FastAPI demo. SQLite stores the synthetic session, immutable preference exposure/response snapshots and individual model. The validated USDA snapshot supplies food measurements and documented gram portions. The long-term Supabase Auth/PostgreSQL/RLS architecture remains preserved, separate from this credential-independent presentation adapter.

**ML explanation.** The existing pairwise model uses 64 normalized hashed description features plus four normalized log-nutrient features. It minimizes regularized logistic loss on the difference between each pair's vectors, using only explicit choices in this synthetic session. After nutrient-limit filtering, learned vector-dot-weight scores order candidates; nutrition rules and cold-start ordering are labelled separately. The model is participant-local, with no Food.com-derived weights loaded or served. Skips do not become directional training labels.

**Prototype limits.** Single synthetic local session, no real-user sign-in in demo mode, no clinical claims or real-world evaluation, six fixed recipe assemblies drawn from USDA ingredients, incomplete allergen/dietary evidence, estimated targets, and sample activity does not establish progress or effectiveness. The master catalogue is intact; only 13,588 complete-macro foods are selectable. No cloud sync is claimed. Experimental genuine-participant beta collection is disabled; the learning enabled here is solely the isolated synthetic demonstration. Hosted migration eight and runtime-role verification are paused, not complete.


## ML engineering handoff - 2026-11-30

Owner accepts ML-14 as locally validated and pauses standalone ML development. Remaining hosted preference integration belongs to the active DB/runtime workflow. Consolidated checklist is now at the top of docs/06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md, covering separately authorized migration eight, third restricted runtime role, Supabase refresh, API routing, authorized two-owner persistence/restart verification, deterministic fallback and disabled mode. Existing runtime configuration still supports only two passwords and strips preference credentials; its third-role extension remains an explicit DB task. Five build-tool advisories are retained with conditional static-runtime versus dev/build exposure assessment in the existing npm triage. Next ML milestone is controlled beta evaluation after hosted integration and consent/privacy approval. No new deployment scripts, migration execution, beta collection, model training or dependency changes.


## DB committed-setup resume - 2026-11-29

DB minimum command, from the configured repository-root PowerShell process: & '.\backend\.venv\Scripts\python.exe' '.\scripts\deploy_supabase_schema.py' --resume-setup . No new approval or migration execution. It verifies history/hash/security, reports catalogue state, proves comparator compatibility and completes remaining authorized ingestion/publication; unexplained drift still blocks. Runtime passwords are not provisioned. Details: docs/06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md.

## DB fast-track — one guarded command — 2026-11-29

From the repository root in the PowerShell process with the migration variable configured, run `& '.\backend\.venv\Scripts\python.exe' '.\scripts\deploy_supabase_schema.py' --setup`. It verifies state/preflight before asking explicit approval for revised baseline `20261129-pg17-role-creator`, compact USDA ingestion, source approval and publication of release `6df09e79-242a-587c-b674-ceaaba2b10ec`. No writes occur without the exact printed confirmation. [Review the two new hashes, scope and phrase](06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md). Local PG17 validation passed 219 tests; hosted outcome remains pending. No extra diagnostic command is needed.

## ML-08B scoped update — 2026-11-29

The owner's assertion of acquired local-use rights is recorded; local Food.com training/validation is completed, not pending repeated permission. This supersedes historical Food.com fitting blockers only within this local experimental scope. Commercial use/public distribution remain unestablished. Review `ML08B_VALIDATION_RESULTS.md` for the proposed ML-09 objective; no automatic new fit or final-test access is authorized by this completion. No immediate owner action is required. Historical Restrain/ML-08 practical thresholds do not become Food.com star-scale thresholds; production/M0/R-45/RG requirements persist.

## DB approved schema deployment — 2026-11-29

Run `& '.\backend\.venv\Scripts\python.exe' '.\scripts\deploy_supabase_schema.py'` from the repository root in the PowerShell process with the migration variable already set. At its prompt enter exactly `APPLY SCHEMA ublmaovyouwryajqrnwx`. All seven approved hashes verified locally; 50 focused tests passed. Script repeats full live preflight after confirmation before atomic migrations/verification/tracking, then verifies read-only after commit. Review and return actual final output for reconciliation. No agent-hosted execution occurred. This supersedes the previous request for deployment authorization; catalogue/publication/test users remain excluded. [Full handoff](06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md).

## DB-only revised baseline — 2026-11-29

Local correction/revalidation is complete: actual PostgreSQL 17.12/pg_stat_statements 1.11, seven migrations, 203 tests/no skips and complete SQL fixtures/audits passed. Original foundation archived; revised manifest/pins verified. No hosted connection/write or real catalogue import/publication occurred.

**Next owner action:** in the existing PowerShell process with the migration variable configured, run `& '.\backend\.venv\Scripts\python.exe' '.\scripts\preflight_supabase_schema.py'` from the repository root. Review the single consolidated report, including nonempty masking and PostgREST isolation evidence. **Hosted deployment NO-GO pending that review and explicit authorization for this revised baseline.** Catalogue ingestion/publication remain excluded; M0/R-45/RG gates remain open. [Full results, original/revised checksums and exact command](06-architecture/PG17_BASELINE_CORRECTION_RESULTS.md).

## ML-08 scoped update — 2026-11-29

Bounded model improvement is complete; no additional permission is needed to finish this increment. The unchanged two-point target was missed, so models are not nominated for final evaluation. Final tests remain locked. Review `docs/03-engineering-feasibility/ML08_VALIDATION_RESULTS.md` before deciding whether a separate future increment addressing food descriptors or individual evidence is warranted; no automatic new tuning, collection or discovery has started. Historical generic ranking-threshold actions below do not replace this source-specific regression protocol or authorize test access. M0/R-45/release and production restrictions persist.

## ML-07 scoped update — 2026-11-29

Restrain's experimental source disposition and ML-06 local fitting/validation protocol are now owner-approved. No repeat source/fitting permission is needed for this increment. Final tests remain explicitly locked, public model distribution/production remain unauthorized, and prior release requirements below persist. Review measured validation evidence before selecting the next model-development increment; this record does not request additional approval to finish ML-07.


## Current

1. M0 is separately authorized and in progress. No further authorization is needed to finish M0; M1+, provider setup, spending, production migrations and deployment still require separate authorization.
2. Before the locked ML test is opened, decide the absolute HR@10 threshold/minimum practical gain and approve the cohort/split and uncertainty protocol.
3. Keep RG-01–RG-07 mandatory/pending. Obtain the specified nutrition, clinical, privacy/legal, eligibility and provider reviews before the affected production behavior/data collection or release. No external review has passed in this architecture task.
4. Before any applicable production feature/data activity, obtain and record the qualified nutrition, clinical, privacy/legal and provider evidence specified by RG-01–RG-07 in `docs/04-requirements/RELEASE_GATE_REGISTER.md`. These gates are mandatory; they do not block G4 by themselves when requirements are safely bounded.
5. Keep primary participant research separately unauthorized: before any contact/data collection, approve recruitment, consent/recording, storage/retention/deletion, incentives and any ethics review. Public deployment and real-user collection require all applicable release gates plus separate explicit owner approval.

## Decisions explicitly reserved

- Dataset selection: open; Iteration 3 lists candidates and rights risks but does not choose one.
- Persistence direction: Supabase Auth, Supabase PostgreSQL/RLS and Supabase Storage for permitted assets when needed, with FastAPI, is approved as the central platform direction; no duplicate application data store. Project provisioning, region/terms/hosting specifics and RG-07 due diligence remain pending. The post-M0 M2 food-catalogue ingestion/validation pipeline still requires a rights-cleared source decision and separate milestone authorization.
- Frontend direction: focused React/Vite refactor with incremental TypeScript is approved. No whole-app rewrite is planned.
- India-first initial market is approved with rights-cleared, measured coverage; other countries require a separate scope decision. Age eligibility 18+ is approved; its mechanism remains subject to privacy/legal review.
- Weight tracking is approved P0; logging frequency is optional and missing/old weight cannot gate app access.
- Initial development spend is ₹0 and balanced delivery priority is approved. No paid service is authorized without explicit owner approval.
- Model success thresholds must follow actual baseline outputs; no metric is available yet.
- Before opening the locked ML test set, approve the absolute HR@10 threshold, minimum practical gain, cohort/split details and uncertainty protocol proposed in `docs/06-architecture/ML_ARCHITECTURE.md`.
- First-release food recommender must exclude workout/recovery inputs. Future training-aware use requires consent/privacy/governance, suitable rights-cleared data, defensible labels/features, leakage-safe evaluation, measurable improvement over the nutrition-only baseline and a separate model acceptance review.
- Dataset and learning algorithm: open pending rights/label/coverage audit; no model data or metrics are claimed.
- Public deployment and any real-user data collection: require applicable RG gates and separate explicit authorization; current product-direction approval does not grant it.

## Project team follow-up

- If separately authorized, execute the Iteration 1B behavior-first protocol and report only observed results; do not ask the owner to reconfirm approved vision/capabilities.
- Do not choose the primary audience, dataset, architecture, price or model from secondary research alone. Publicly listed prices do not establish affordability; competitor capabilities do not establish user awareness, actual use, or successful task completion.
- Later discovery: validate the audience hypotheses and refine post-release priorities, recommendation success measures, safety boundaries, context controls and privacy expectations with evidence.
- Preserve existing application code, datasets, research artifacts, and untracked project files during inspection.

## Boundaries retained

- RG-01–RG-07 remain mandatory/pending; obtain actual evidence before affected production activity. No external review is claimed complete.
- G6 architecture is approved and M0 is authorized only. M0 database-role proof is outstanding. Provider setup, paid services, public deployment, primary participant research and real-user production data collection remain separately unauthorized. Dataset selection remains open.



## M0 outstanding setup dependency — 2026-11-20

To close M0, provide or authorize use of a disposable local PostgreSQL server/toolchain with psql, then create only a reviewed synthetic fixture and dedicated restricted role in that disposable database. Run the local-only role catalog audit and denied-query tests. No provider database, existing PostgreSQL data directory, unverified migration or production database may be used. M1 remains separately gated.


## Current M0 local-stack prerequisite — 2026-11-22

Do not install standalone PostgreSQL. To run M0 runtime security tests, first approve a Docker-compatible runtime/WSL prerequisite if needed, confirm this machine's supported Windows release, virtualization and at least the documented memory requirements, then approve/use the official Supabase CLI in a temporary isolated folder. No hosted Supabase project is required for local role/RLS/JWT tests. Hosted project verification remains separately gated. The current environment lacks the CLI and Docker, WSL queries are denied, and RAM is unverified; no prerequisite was installed here.

## Owner action — recommendation data rights (2026-11-22)

- Identify or help obtain a rights-cleared real recipe-preference/interactions dataset whose license expressly covers processing, training, evaluation, inference, and required model/artifact distribution for PlateCoach's intended product. Do not provide synthetic or personal PlateCoach interactions as a substitute; first-party events remain excluded from Release 1 shared-model training.
- Review whether CC BY-SA recipe content is acceptable for PlateCoach's distribution model before approving any Open Recipe Corpus import. Exact dataset snapshot and per-record provenance must be audited before use.
- No action is needed for a hosted provider now; no project provisioning, payment or deployment is requested.

## Owner action — identify the Dev Supabase project (2026-11-27)

- The dashboard list currently shows lowercase `platecoach` marked `main PRODUCTION` and title-case `PlateCoach` paused; neither is labelled Dev. Confirm which project is the intended development target. Do not send a password, database connection string or secret key in chat.
- If the intended target is the paused project, resume it yourself when ready, then tell Codex the project name/URL is available for read-only migration/schema inspection. No resume action, SQL, query, migration or database mutation was performed by Codex.
- Local database security SQL still needs an authorized disposable local Supabase stack before its runtime assertions can be claimed.
