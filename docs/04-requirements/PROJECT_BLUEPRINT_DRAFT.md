# PlateCoach Project Blueprint — Draft 0.1

**Status:** G4, G5, Project Blueprint and G6 System Architecture approved by the project owner. The owner separately authorized Part 02/M0 on 2026-11-20; M0 is in progress only. No provider setup, spending, deployment or real-user data-collection authorization is granted.

## Product definition

PlateCoach is an India-first (owner-approved; market coverage remains evidence- and rights-dependent) adult fitness and nutrition companion. Its long-term product question is the user's most suitable next action given goals, meals/intake, training and recovery indicators. The approved first-release ML boundary is narrower: persist nutrition and workout workflows independently, and deliver explainable next-meal recommendations from a genuinely trained/evaluated nutrition-only food model. Workout/recovery records are not ranking inputs in this release. The product ambition is real-world use; college presentation is an interim outcome only.

## Baseline and evidence

The current React/Vite app provides deterministic goal and meal-nutrition calculations, browser-local persistence, profile/diary/progress and workout/weight UI, and a synthetic deterministic recommendation demo. It has no authenticated backend, server-side user persistence, rights-cleared deployed catalogue, trained recommender or model/data artifacts. A Supabase migration is an unverified artifact. The Iteration 3 inventory predates some current prototype work; see `docs/00-project-overview/REPOSITORY_ASSESSMENT.md` and `docs/06-architecture/FRONTEND_ARCHITECTURE.md`.

## Proposed system responsibilities

1. **Client interface:** onboarding, goal/profile, food search/meal logging, daily/history, workout logging, recommendations, explanations, feedback and account controls. Recovery check-in collection is deferred. G6 approved a focused refactor of the existing React/Vite client with incremental TypeScript; implementation remains milestone-gated and must preserve current working functionality.
2. **Identity/access:** authenticate; provide trusted account identity; enforce user ownership in every query/mutation/export/delete path.
3. **Domain API:** validate inputs; retrieve/mutate scoped profile, goals, food, meals and workouts; provide historical summaries; coordinate account lifecycle. Recovery check-in endpoints remain deferred.
4. **Relational persistence:** Supabase PostgreSQL is the canonical store for user/account and dated records, rights-cleared catalogue/provenance, recommendation exposure/feedback, and model/data manifests. Supabase Auth provides identity; RLS enforces account isolation. Supabase Storage is reserved for permitted assets where needed. Exact project, region, terms and provisioning remain gated. No separate durable application database.
5. **Deterministic nutrition/context service:** goal estimate with the two existing formula variants provisionally and an explicit decline/no-target state; unsupported/incomplete/unsuitable inputs yield no target while non-target-dependent logging/tracking remains available. Handle quantity scaling, meal/day totals, eligibility and supported remaining-budget/meal-occasion context. Do not present estimates as clinically precise or impose unreviewed numeric meal-size guardrails.
6. **Offline data/ML pipeline:** use synthetic/local data for development/testing and appropriately licensed external datasets for model work; validate rights and quality; normalize features; temporal split; compare baselines; fit/version model; publish evaluation card/artifact only after gates. Release 1 excludes first-party PlateCoach events/personal records from shared/general-model training/fine-tuning. Individual personalization is distinct; analytics is optional/off by default and research separately authorized.
7. **Recommendation orchestrator/inference:** derive allow-listed nutrition context from authenticated storage, generate candidates, apply hard filters, determine deterministic context, score eligible items through a pinned nutrition-only model, return explanations/provenance/fallback, record only as authorized. If no target exists, do not invent calorie budget. A disclosed/detected medical/injury concern suppresses the affected recommendation and returns a scope-limit state; categories and final copy await qualified review. Workout/recovery services and records remain isolated from this path.
8. **Operations:** CI, migrations, secrets, structured redacted logs, backup/restore, monitoring/alerting, cost caps, model rollback.

## Core data and request flow

```mermaid
flowchart LR
  User --> Client
  Client --> Identity[Identity provider]
  Client --> DomainAPI[Authenticated domain API]
  DomainAPI --> Data[(User data and licensed catalogue)]
  DomainAPI --> Deterministic[Deterministic nutrition and constraints]
  DomainAPI --> Reco[Recommendation orchestrator]
  Reco --> Candidates[Licensed candidate retrieval]
  Reco --> Filter[Hard eligibility and context rules]
  Filter --> Model[Versioned trained ranking model]
  Model --> Reco
  Reco --> Data
  Reco --> Client
  Offline[Offline ingestion, evaluation and training] --> Data
  Offline --> Model
```

All private reads/mutations derive account identity from verified session. Data source license/quality state must permit use before a catalogue row can enter candidate generation. Individual personalization context is purpose-limited and never enters Release 1 shared-model training. Export/deletion covers applicable account records, user-linked derived features and queued processing; stale jobs/re-imports must not restore deleted records. Retain only necessary/legitimately retainable data, separate non-personal model lineage from user identity, and disclose backup expiry only from verified provider capabilities. Real-user production data collection remains blocked pending applicable RG-04/RG-05/RG-06 privacy reviews, RG-07 provider verification and separate owner authorization.

## Recommendation contract

Input: authenticated account context, explicit local meal occasion/date/timezone, optional portion preference and supported/declined target state. Server derives only allow-listed nutrition context and must not invent a target/budget. Response: ranked eligible items with stable IDs, model/fallback state, portion, nutrient basis/source/quality, reason codes and uncertainty. Workout/recovery fields never enter the request. No eligible/supported result produces an honest no-recommendation state. The client cannot supply authoritative `user_id` or override restrictions. First-party data is not shared-model training input in Release 1.

## Candidate deployment alternatives

- **A. Static web client + managed relational/auth service + separate Python API/model runtime.** Leading feasibility candidate; fewer infrastructure operations, with platform RLS/auth coupling and multiple provider boundaries.
- **B. Static web client + Python-owned API + independent managed relational database/auth.** Strong explicit domain control and portability; more auth, access control and operations work.
- **C. Static web client + Firebase identity/document store/functions + separate Python model runtime.** Integrated client service; relational history/reporting and document security rules require more modeling/test work.

G6 architecture is owner-approved; the Supabase-centered topology is the agreed direction. The alternatives above are retained as comparison evidence, not as active equal choices. Do not provision resources, select a production region, create a provider project or spend money without the required owner authorization and RG-07 due diligence. More detail: `docs/06-architecture/` and the feasibility alternatives in `docs/03-engineering-feasibility/`.

## Release and approval gates

- **G4:** assess requirement completeness, consistency, traceability, testability, scope and safe fallbacks. Specialist/provider reviews may remain pending only when assigned explicit mandatory downstream gates with scope, accountable role, evidence and blocking condition. Current G4 audit is in `OPEN_DECISIONS.md`; RG-01–RG-07 are in `RELEASE_GATE_REGISTER.md`.
- **G5:** owner approves/revises MVP, M0–M5 sequence, capacity, budget and success-criteria process.
- **Data/model gates:** rights-cleared sources, quality/coverage audit, leakage-safe evaluation, actual baselines and owner-approved acceptance before any training/serving/release claim.
- **G6:** G4, G5, this Blueprint and the agreed G6 technical direction are owner-approved. Provider/region/hosting due diligence and RG-07 remain pending. G6 approval does not authorize Part 02/M0, provider projects, migrations, spending or deployment.
- **Release gates:** RG-01–RG-07 are mandatory as applicable. Public deployment and real-user production data collection require all applicable gates to pass and separate explicit owner authorization.

## Owner decisions and planning status

The owner has approved age eligibility of 18+, required P0 weight tracking (logging frequency optional; no daily/recent-entry gate), an initial development spend of ₹0, and balanced delivery priority. The owner has approved OD-05/13/14/15 directions and provisionally approved OD-21; see their distinct pending external reviews in `OPEN_DECISIONS.md`. A proposed self-attestation mechanism remains subject to privacy/legal review. India is the owner-approved first intended market; coverage depends on rights and actual source data. No paid service is authorized.

OD-01/04/18, the 72-item P0 baseline, G4, G5, this Blueprint and G6 System Architecture are owner-approved. The architecture is the agreed technical direction; its provider/region/hosting and data/model dependencies remain unresolved. RG-01–RG-07 remain mandatory downstream gates, all pending; affected production behavior remains blocked. G5 planning inputs retain M0–M5, one developer at ~10–15 focused hours/week, estimates not commitments, balanced priority, ₹0 initial spend and no paid services without fresh approval; no calendar dates. M0 was separately authorized on 2026-11-20; M1+ remain gated. See `docs/PROJECT_MASTER_PLAN.md`.

## Decisions not made

Dataset and training algorithm remain open because rights-cleared data/labels have not been audited. G6 approves the React/Vite refactor with incremental TypeScript, Supabase Auth/PostgreSQL/RLS direction, centralized typed frontend services, authoritative Python/FastAPI goal and meal calculations, and JWT-verified nutrition recommendation with a restricted RLS-enforced DB role. Before implementation, M0 must verify the recommender role is not a table owner, superuser, `BYPASSRLS`, member of any privileged role, or able to reach workout/recovery through indirect privileged database objects. The ML threshold and final evaluation protocol remain unresolved before test access. Provider/region/hosting remain subject to due diligence and separate decisions. No provider project, migration, billing, M1+ implementation or deployment is authorized. Primary participant research remains separately unauthorized. See `docs/06-architecture/`.

## Downstream review and release gates

See `RELEASE_GATE_REGISTER.md` for RG-01–RG-07. The register does not select a provider, establish that any review occurred, or authorize real-user collection. The final G4 audit is in `OPEN_DECISIONS.md`; G4, G5, the Blueprint and G6 System Architecture are owner-approved. These approvals do not pass RG-01–RG-07, authorize Part 02/M0, create provider infrastructure, allow paid spend, deploy the app or permit real-user collection.



