# M0 — P0 Architecture and Implementation Boundary

**Task:** M0 — G6 architecture acceptance and engineering readiness  
**Authority:** Owner authorized Part 02/M0 on 2026-11-20. This document records implementation boundaries, not new product or provider decisions.  
**Canonical requirement source:** docs/04-requirements/OD_01_04_18_OWNER_DECISION_BRIEF.md, REQUIREMENT_TRACEABILITY_MATRIX.md, ACCEPTANCE_CRITERIA.md, API_CONTRACT_DRAFT.md, and the approved Project Blueprint.

## Boundary map

The full 72-item approved P0 baseline and requirement-by-requirement AC links remain in the source-of-truth traceability matrix. This M0 crosswalk allocates those requirements to architecture seams; it does not change priority or acceptance criteria.

| Product area | Stable requirement and AC coverage | Frontend boundary | Service / API boundary | Persistence boundary | Test boundary |
|---|---|---|---|---|---|
| Account and profile/goals | FR-001–005, FR-024; AC-01–05, AC-24, AC-31 | Auth gate and typed profile/goal service | Authenticated identity; server validates goal requests; goal target calculation is authoritative in Python domain (implementation M2) | User-scoped profile and effective-dated target history; RLS | JWT, identity spoofing, ownership, history and export/delete |
| Nutrition catalogue, foods, meals and totals | FR-006–011, FR-023–024, FR-031; AC-06–11, AC-18, AC-23–24, AC-31, AC-47 | Typed food/meal service; UI remains JS until individually refactored | FastAPI validates and owns persisted nutrient scaling/snapshots; M2 | Provenanced nutrient records, user foods, meal/item and local-date snapshots | Input/portion validation, deterministic arithmetic, transaction behavior, date semantics, RLS |
| Food recommendation | FR-015–021, FR-025, FR-030; AC-15–21, AC-25, AC-30, AC-32–33, AC-38, AC-45–46 | Typed request/result contract; never submits user_id, weight, workout or recovery | FastAPI verifies JWT, derives sub, builds nutrition-only context and later invokes the accepted model | Dedicated non-owner, non-inheriting RLS reader role; only allow-listed nutrition surfaces | Signature/issuer/audience/expiry; spoofing; pool isolation; catalog/object grants; denied workout/weight/recovery queries; model evaluation deferred to M3 |
| Workout logging/history | FR-012–013, FR-022, FR-024; AC-12–13, AC-22–24, AC-31, AC-45 | Separate workout service/UI boundary | Authorized user-scoped CRUD service; not called by recommendation service | Workout/session/exercise/set records with RLS; export/delete includes records | CRUD and cross-account denial; recommender role direct and indirect denial |
| Weight and progress | FR-022–024, FR-027–028, FR-032; AC-22–24, AC-27–28, AC-31, AC-50 | Separate weight/progress service | User-scoped CRUD/history; never queried by recommender | User-owned weight/date records, RLS and export/delete | Unit/date/replace validation, account isolation and recommender denial |
| Recovery and integrated coaching | FR-014, FR-026, FR-029; AC-14, AC-26, AC-29, AC-45–46 | No first-release recovery check-in workflow | No first-release recovery endpoint or recommendation dependency | No recovery collection in Release 1 | Assert no route/schema/query/model feature; future work requires separate gates |
| Shared ML infrastructure and lifecycle | FR-017, FR-020–021, FR-024–025; DATA-004, ML-001–006; AC-17, AC-20–21, AC-24–25, AC-33, AC-35, AC-38, AC-45–48, AC-51 | Typed contracts only; no client-side training or user-event export | Offline jobs isolated from account services; recommendations consume only a pinned approved model | Rights/provenance manifests and non-personal model versions; no first-party user events in shared Release 1 training | Rights, labels, leakage-safe splits, baselines, ranking metrics, hard-filter fixtures, version/rollback (M3+) |
| Cross-cutting security, privacy and safety | NFR-001–020, SPS-001–009, SAFE-001–007; AC-31, AC-34–44, AC-49, AC-51; RG-01–07 | No secrets; accessible safe errors; local-only demo configuration | Verified identity, least privilege, generic errors and no recovery workflow | RLS, grants, lifecycle and auditable migration boundaries | Unit/API/DB/RLS tests; professional/provider gates remain pending |

## Architecture direction accepted for implementation

- Existing React/Vite product remains the starting point for a focused refactor. Add TypeScript only for new/refactored modules/contracts; preserve untouched JSX/UI and current local prototype flows.
- Frontend data access is centralized in typed service modules. No component creates a database client or trusts a client-supplied owner.
- Supabase Auth/PostgreSQL/RLS is the approved technical direction; no provider project, region, subscription, production database or deployment is created in M0.
- FastAPI verifies Supabase user tokens, derives identity from verified sub, and returns safe typed errors. The nutrition recommender remains a separate no-workout boundary.
- Python owns authoritative persisted calculations. The platecoach_domain package boundary is reserved in M0; formula/portion implementation belongs to later approved M2 work and remains subject to RG-01/RG-02 as recorded.
- Local tests use synthetic data only. No rights-cleared dataset or model is selected or fabricated.

## M0 exit evidence

M0 can close only after the role/object catalog audit and denied-query tests execute against an isolated local PostgreSQL schema/role and all assertions pass; JWT/RLS transaction handling is tested; P0 boundaries and feature allowlist are trace-linked; frontend build and scoped tests pass; and no M1 work has been merged into the M0 scope. The role audit currently cannot execute in this environment because PostgreSQL/psql are unavailable and the existing migration is unverified. This is an open M0 blocker, not a pass.
