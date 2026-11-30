# Dependency-Aware Engineering Roadmap Proposal

This is a planning sequence only. Cursor remains the primary development agent in Part 02 after an approved Project Blueprint; Codex remains the Part 01 orchestrator and fallback. No implementation work is authorized by this proposal.

## Phase 0 — Decisions and evidence closure

**Depends on:** owner review of Iteration 3, primary research authorization decision, legal/data-rights and deployment constraints.  
**Exit:** approved MVP/success criteria; accepted architecture direction at appropriate gate; candidate dataset terms and intended use reviewed; platform and cost constraints recorded; Git status accessible without global-config changes.

## Phase 1 — Foundation and data contracts

- Set up clean, documented dev/staging environments and CI from a verified working tree; resolve Vercel root/build/permission configuration with reproducible clean install.
- Freeze domain vocabulary, identity boundary, typed request/response contracts, schema migration policy, timezone/units rules and data provenance contract.
- Choose provider only after owner approval. Design least-privileged credentials, RLS/API access policy, model/data retention and backup/restore.
- Implement auth/session lifecycle, profile persistence and account deletion/export path first.

## Phase 2 — Core persistence/workflows

- Persist profile/goals/preferences, food catalog/provenance, custom foods, dated meals/items, workouts/exercises/sets, self-reported check-ins and weight logs.
- Implement deterministic input validation and nutrition math; historical views and corrections; ownership isolation tests for every CRUD path and nested child resource.
- Migrate existing reusable calculator/meal UI only after client architecture/G6; do not carry session state as durable storage.

## Phase 3 — Data rights and reproducible ML pipeline

- Compare food datasets against required fields/geography/rights. Obtain source approvals/terms and preserve attribution before downloading/processing into production pipeline.
- Build ingest/audit, data quality, provenance and nutrition/portion normalization; exclude rows that cannot support safe ranking.
- Implement fixed-seed time-aware splits, leakage checks and random/popularity/content/collaborative baselines. Capture actual outputs and uncertainty.
- Train a simple classical ranking/retrieval model only if evidence supports it; document cold-start and contextual limits.

## Phase 4 — Recommendation service and user interface

- Build candidate eligibility/constraint layer, model-version loader, ranking response with explanations and fallback; protect inference with authentication/rate limits.
- Add user-visible next-meal context, remaining budget/macro display, meal-slot preference, reason text, source/uncertainty, feedback and edit/report path.
- Validate constraints separately from relevance and test model rollback/failure fallback.

## Phase 5 — Training/progress and bounded coaching

- Deliver structured workout entry, date-aware progress, self-reported recovery inputs and conservative transparent suggestion rules.
- No trained recovery model or sensor integration until longitudinal data rights/consent and outcome validation are separately approved.

## Phase 6 — Integrated QA and release readiness

- Unit, API, database migration, RLS/account-isolation, data export/deletion, end-to-end, accessibility, performance, security/dependency and backup-restore tests.
- Offline model evaluation and model/data card; production-like privacy settings; monitoring/runbook; incident and rollback drills; cost guardrails.
- Owner reviews release claims, deployment and any real-user pilot separately. Public deployment and data collection require explicit authorization.

## Later independent workstreams (only after handoff contracts are frozen)

1. **Data/ML pipeline:** isolated `ml/` module, source manifest and offline eval outputs.
2. **Backend/data:** schema/migrations/API/auth/access tests.
3. **Frontend:** authenticated workflows against a versioned API contract.
4. **Release QA/operations:** independent end-to-end/security/release evidence after feature freeze.

These workstreams can be separated into worktrees only when paths and interface contracts are genuinely independent, the outgoing agent has stopped, Git state is preserved, and a single active owner is maintained per worktree. Avoid parallel ownership of shared schema/API files. Cursor is primary for implementation; no routine duplicate cross-review. Integrate through explicit interface acceptance tests.

