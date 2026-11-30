# PlateCoach Architecture Decision Records — G6 Proposal

**Status:** G6 System Architecture owner-approved 2026-11-20 as the agreed technical direction, including the subsequent clarifications. The owner separately authorized M0 on 2026-11-20; M0 is in progress and no later milestone or provider/service provisioning is authorized. Provider/region/hosting, dataset and model acceptance threshold remain open.

## ADR-01 — Frontend disposition

- **Decision proposed:** Refactor and extend the current React/Vite app; do not rebuild from scratch.
- **Evidence:** existing interface, calculator, quantity-based meal math, diary/progress flows, responsive styles and Node tests are reusable. The current app remains a browser-local prototype: `App.jsx` owns broad state/orchestration and localStorage; there is no authenticated remote persistence or API boundary. Food/recommendation data are synthetic demo records; the ranking is not a trained model. Components and calculation modules provide a real base, but architecture needs feature separation, centralized service modules, auth state, TypeScript request/response contracts and error/loading states.
- **Alternatives:** extend with minimal changes (fastest, leaves monolithic state/debt); focused refactor (proposed: preserve design and reusable code while establishing boundaries); rebuild (clean slate but discards validated working behavior and raises delivery/testing risk without evidence current UI is unusable).
- **Consequences:** protect existing flows/styles and migrate incrementally. Adopt TypeScript incrementally for new/refactored modules and API contracts; do not rewrite existing UI solely to change language. Do not ship current localStorage as account persistence. Evaluate accessibility and requirements coverage during M1–M4. A full rewrite is reconsidered only if implementation evidence shows the refactor cannot satisfy requirements.

## ADR-02 — Domain API and recommendation service

- **Decision proposed:** Use Supabase Data API/RLS for ordinary user-scoped profile, weight and workout CRUD; FastAPI owns authoritative goal/nutrition calculations, nutrient-scaled meal writes, validation and recommendation inference. Goal/meal writes call constrained `SECURITY INVOKER` RPCs through Supabase Data API with the verified user's JWT. Recommendation reads use a dedicated non-BYPASSRLS nutrition-context DB role and transaction-local identity claims derived only from the verified token. No broad second CRUD API initially.
- **Alternatives:** (A) FastAPI owns all routes and data access—strong centralized contracts, but duplicates auth/RLS and increases access-control/operations work; (B) Supabase APIs for CRUD + focused FastAPI recommendation boundary—less code and defense-in-depth RLS, but requires tightly reviewed SQL functions, two API styles and token validation; (C) Firebase client APIs/functions—integrated, but Python model runtime remains separate.
- **Consequences:** one authoritative deterministic calculation implementation; generated OpenAPI TypeScript types/runtime-validated requests; no user_id trust from request bodies; recommendations read through an allow-listed nutrition-only view. No `service_role`/unrestricted credential is used for user-scoped reads or writes. Exact write ownership and test plan are specified in Backend and Database Architecture. Route shape/deployment remain open.

## ADR-03 — Authentication and relational persistence

- **Decision proposed:** Supabase Auth + PostgreSQL with explicit least-privilege grants and per-operation RLS on every user-owned table. FastAPI verifies asymmetric Supabase JWT signatures with the project JWKS (or uses Supabase Auth's user-validation endpoint if a legacy shared-secret signing key remains), validates configured issuer, `aud=authenticated`, expiry and subject, then derives identity exclusively from `sub`. For recommender reads only, FastAPI uses a dedicated PostgreSQL role without `BYPASSRLS`, table ownership or role escalation; inside a transaction it sets the verified subject as transaction-local auth claims. RLS filters all user rows; the role can select only approved nutrition views/tables and has no workout/recovery grants. Supabase remains recommended, not irrevocably selected.
- **Alternatives:** (A) Supabase (integrated auth/Postgres/RLS; lower integration effort, platform coupling/free-tier backup limits); (B) independent managed PostgreSQL + Python API + chosen auth (more control/portability and more engineering/ops responsibility); (C) Firebase Auth + Firestore (good SDK/serverless ergonomics, document-oriented joins/history and security rules need careful modeling; separate Python inference still needed).
- **Consequences:** test bad/expired/wrong-issuer/wrong-audience tokens, account A/B isolation, request-body `user_id` spoofing, direct workout/weight/recovery table denial, RLS view behavior, and pooled-session claim cleanup. Views use `security_invoker`; no `SECURITY DEFINER` recommender view/function. Existing unverified migration is an artifact only and must not be applied without review/tests. Provider selection requires RG-07 and owner confirmation.

## ADR-04 — ML training and serving

- **Decision proposed:** Offline Python/scikit-learn-compatible reproducible pipeline with a model-agnostic candidate/ranker interface; CPU FastAPI inference. Do not select a specific learning algorithm until a rights-cleared dataset and label semantics are audited. Release is blocked until a model is trained and evaluated with actual data and accepted against baselines.
- **Alternatives:** start with a fixed algorithm now (risks mismatched labels/data); train after rights/schema audit (proposed); deterministic ranking only (useful safe fallback but does not satisfy the first-release trained-ML capability and must not be called ML).
- **Acceptance proposal:** every included source has recorded rights for acquisition, processing, training, evaluation, inference and intended artifact/content distribution; labels are traceable to source events and their meaning is justified; splits and preprocessing prevent event/user leakage; fixed-seed random and training-only popularity baselines share the same eligible test candidate universe; report user-level HR@10, NDCG@10, Recall@10, paired uncertainty, catalog/cohort coverage and fallback rates. Proposed primary pass rule: on a locked test set, pre-agreed HR@10 threshold is met and the lower bound of the paired 95% bootstrap CI for HR@10 improvement over the Level 1 popularity baseline is greater than zero. Exact absolute threshold, cohort policy and confidence procedure must be approved from development/validation evidence before test access. Curated adversarial eligibility fixtures must achieve 100% expected hard exclusions; zero workout/recovery fields or table access in model/query/payload tests. No result is claimed until actual data run and owner model acceptance.
- **Consequences:** benchmark CPU latency/artifact size on actual data. Version code, raw-source checksum/rights manifest, feature schema, split, parameters, metrics, artifact hash and approval. Keep an immutable prior model for rollback. No online/shared training on Release 1 first-party records.

## ADR-05 — Model and dataset versioning

- **Decision proposed:** Immutable source/data manifest + SHA-256 hashes and immutable model artifact/manifest as the first system; use a local MLflow tracking/registry deployment only if several runs/environments justify it. Track non-personal model-version/approval metadata separately from user records. Dataset versioning must not place restricted raw files in public Git or remotes.
- **Alternatives:** Git-only (small artifacts only); DVC plus an authorized private/object remote (good lineage, remote has cost/rights/security questions); MLflow OSS (registry and run lineage, requires artifact/backend storage and operations); managed registry (deferred; cost/provider lock-in).
- **Consequences:** never overwrite active artifacts; promotion pointer changes are auditable; previous approved model can be restored. Dataset license defines whether derived artifacts can be retained/distributed.

## ADR-06 — Hosting/deployment topology

- **Decision proposed:** Local services at ₹0 now. For later evaluation, a static web host + Supabase/Postgres + CPU FastAPI service (Cloud Run is a candidate) in compatible India/near-India regions. Production topology is not selected until current terms, data location, contracts, backup/restore, cost and RG-07 are checked.
- **Alternatives:** (A) Supabase Free + Vercel Hobby—zero cost but pause/no automatic backup and Vercel Hobby personal/noncommercial restrictions; invalid as a real commercial service assumption. (B) Supabase paid + Vercel Pro—simpler integration but currently minimum listed plan arithmetic about $45/month before tax/overages/Python runtime. (C) Supabase + Cloud Run + static hosting—can fit small usage within individual free allowances, but billing, regional transfer and overage risk remain; no zero-cost guarantee. (D) Render free—useful evaluation only, not production per provider docs. (E) Firebase Spark—free quotas but paid Cloud functions/Google Cloud products require Blaze/billing and relational mismatch.
- **Consequences:** no app deployment, provider project, migration, billing account or real-user data collection during G6. ₹0 supports local development; a safe production operation may be infeasible at ₹0.

## ADR-07 — Date, timezone and historical targets

- **Decision proposed:** implement approved OD-18 semantics: UTC event instant plus event IANA zone and resolved offset for timed events; preserve entered meal local date and aggregate meal days by that date; no silent timezone rebucketing; date-only remains date-only; reject nonexistent DST wall times and require explicit disambiguation for repeated times; retain effective/versioned target records and historical comparisons use then-effective target. Weight one current row per user/local date with explicit edit/replace; cadence optional. Workout time only when known.
- **Alternatives:** UTC-only (loses user-entered meal day semantics); derive all meal days from current profile timezone (historical rows move); store local dates only (insufficient event audit when time is actually captured); proposed explicit dual representation avoids those losses.
- **Consequences:** test DST transitions, timezone changes, midnight boundaries, corrections and historical recalculation. Use IANA zone database identifiers, never hand-coded offsets as timezones.

## ADR-08 — Background processing

- **Decision proposed:** no separate queue for ordinary reads or ranking initially. Offline training runs as explicit local/CI jobs. Introduce an idempotent queue/worker only for durable export/deletion and future workload that cannot finish inside a request; use Postgres/outbox records, status and retries with tombstone checks.
- **Alternatives:** synchronous only (simple but risks timeout/partial deletes); queue everything (unneeded operations at MVP); small targeted queue (proposed, added only when asynchronous lifecycle behavior is required).
- **Consequences:** queue payloads contain minimal user identifiers/job IDs, never model features or workout data for the recommender. Deletion cancels/rejects stale work. Provider capabilities verified at RG-07.

## ADR-09 — Observability and testing

- **Decision proposed:** local structured JSON logs and metrics; production structured redacted logs, request IDs, health checks, latency/error/resource metrics, model version and fallback counts. Never log food text, measurements, tokens or direct identifiers by default. Use a test pyramid: unit/property, API contract, PostgreSQL/RLS integration and browser end-to-end.
- **Alternatives:** provider-native observability (easy but cost/lock-in), self-hosted stack (portable but operationally heavy), local-first plus minimum provider metrics (proposed). Commercial monitoring/retention/vendor services remain open and costed only after owner decision.
- **Consequences:** privacy review before analytics/telemetry; optional product analytics stays off by default. Alerting and retention cannot be called production-ready at ₹0 without an evidence-based provider review.

## G6 clarification decisions recorded

- TypeScript is owner-directed for new/refactored frontend modules and API contracts, introduced incrementally. Existing UI is not to be wholesale rewritten just for TypeScript.
- Security and calculation ownership clarifications are incorporated across ADR-02/03, backend, database, frontend and ML architecture. Workout/recovery exclusion remains unchanged.
- The ML pass rule above is a proposal. The absolute HR@10 threshold and evaluation cohort/split policy remain owner decisions; no dataset, algorithm, measured performance or release gate is approved by this clarification.

## G6 approval and still-open decisions

The owner approved ADR-01 through ADR-09 on 2026-11-20 as the agreed architecture direction, with the JWT/RLS, authoritative-calculation, ML-acceptance and incremental-TypeScript clarifications. G6 approval itself did not select or provision a provider/region/host, dataset or algorithm; approve an absolute HR@10 threshold; pass RG-01–RG-07; or authorize implementation. The owner subsequently authorized M0 only. Provider setup, spending, production migrations, deployment and real-user data collection remain separately gated. Those decisions and gates remain open as recorded in the project requirements and tracking documents.


