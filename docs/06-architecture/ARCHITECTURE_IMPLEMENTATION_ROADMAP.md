# PlateCoach — Architecture Implementation Roadmap

**Status:** Approved execution sequence. The owner separately authorized M0 on 2026-11-20; M0 is in progress. This authorization does not cover M1+, provider setup, production migration, spending, public deployment or real-user collection. Continue the owner-approved M0–M5 plan in docs/PROJECT_MASTER_PLAN.md; this document decomposes its architecture work without changing priorities, dates or estimates.

## Entry conditions

1. G6 architecture and ADRs are owner-approved as the technical direction.
2. Owner separately authorized Part 02/M0 implementation on 2026-11-20. This authorization covers M0 only and does not permit provider projects, production migrations, spending or deployment.
3. After that authorization and before implementation, confirm the active Git tree and preserve current modified/untracked files; create a verified baseline/work plan.
4. Use local tools and synthetic records only in isolated development/testing within ₹0. The approved application platform is Supabase (PostgreSQL, Auth, Storage where permitted/needed) with FastAPI for authoritative nutrition calculations and recommendations. Creating/provisioning a Supabase project, remote use, subscriptions, production migrations and external data acquisition remain separately gated/approved as applicable. Never seed production catalogue data with synthetic or dummy records.

## Sequence and exit evidence

### M0 — G6 architecture acceptance and engineering readiness (authorized; in progress)

- Owner separately authorized M0 on 2026-11-20. No M1 or later task is included in this authorization.
- Record approved frontend/backend/database/ML direction and map each P0/AC to API/schema/UI/test boundary; produce threat model, data-flow inventory and recommendation feature allowlist.
- Adopt TypeScript incrementally for new/refactored frontend service modules and API contracts; preserve existing JS UI until touched. Resolve API error/auth token handling and non-production constraints; provider/region decisions remain open pending due diligence.
- Complete M0 PostgreSQL runtime proof in the official Supabase CLI local stack, using an isolated temporary project and reviewed synthetic-only fixture; do not install a standalone PostgreSQL server or apply the existing unverified migration. Before any recommender database role or migration is used, prove it is not an application-table owner, has neither `BYPASSRLS` nor superuser privileges, inherits no privileged role, and cannot reach workout/weight/recovery data through views, functions, RPCs, ownership chains, grants, schemas or other privileged objects. Encode catalog/grant assertions and denied-query tests as M0 exit evidence.
- Treat this role-integrity review as an M0 blocking acceptance criterion. Run the stack only after an approved Docker-compatible runtime/CLI is available; hosted-project configuration remains untested and requires separate authorization and RG review. Verify PostgreSQL role flags and membership (including transitive membership), object ownership, `EXECUTE` grants, view/function security mode, effective schema/table privileges and transitive object dependencies. A denied direct `SELECT` alone is insufficient if a privileged view/function or ownership chain can expose the same data.
- Keep RG-01–RG-07 mandatory/pending. Continue M0 only; stop before M1.

### M1 — Local app boundary and identity/persistence

- Refactor frontend into feature/data/domain boundaries while preserving current flows, design and calculation tests.
- Prepare Supabase PostgreSQL-targeted migrations, Auth integration, ownership/RLS model and typed API contract for isolated development. A Supabase project, remote credentials, remote migration or production data use is outside M1 authorization unless separately approved; local disposable PostgreSQL fixtures are test-only and are not a second application data store.
- Store versioned goals and date-aware meals, weight, custom foods and workout aggregates; maintain workout/recommender boundary.
- Test user isolation, every CRUD operation, transaction rollback, session lifecycle, export/delete pathways with synthetic accounts/data. Do not use real-user data.
- Exit only when requirements/AC trace tests pass and no workout reference exists in recommendation context/API schema.

### M2 — Catalog and deterministic nutrition services

- After M0 and the required milestone/owner authorization, implement the real food-catalogue ingestion and validation pipeline as an explicit M2 deliverable. Do not populate a production catalogue from synthetic, dummy or unreviewed records.
- Require source/use-rights approval before acquiring or promoting catalogue data. Preserve immutable source snapshots/manifests and checksums in controlled staging; validate schema, identifiers, duplicate/missing records, locale, nutrient units/basis, portions, preparation/yield and per-field provenance; produce auditable quality reports and quarantine invalid/uncertain rows.
- Promote only reviewed, rights-cleared, validated and versioned catalogue records idempotently into the canonical Supabase PostgreSQL catalogue, with rollback/version history. Store only permitted food images/assets in Supabase Storage when needed; keep their metadata/provenance in PostgreSQL. No separate application catalogue database.
- Keep synthetic catalogue fixtures confined to isolated development and tests; clearly label them and prevent promotion into any production catalogue.
- Implement canonical target, nutrient aggregation, user local-date day view, target history, optional meal allocation and safe no-target states using validated catalogue records.
- Pass RG-02 before production goal-target calculation; pass RG-01 before reviewed numeric meal-size guardrails are enabled.
- Validate India coverage empirically and report gaps without broad claims.

### M3 — Offline ML data and model

- Obtain explicit source/use-rights decision; acquire immutable licensed data and manifest; audit schemas/labels/coverage/quality.
- Build deterministic normalization, external data feature pipeline, leakage-safe split, baselines and candidate ranker; exclude all first-party user data from Release 1 shared training and all workout/recovery data.
- Fix evaluation protocol and threshold before locked test; record actual metrics, uncertainty, coverage/cold-start/safety and license/model artifact rules.
- Train/version only after readiness. Owner acceptance required; failure to beat agreed baseline honestly blocks trained recommender release.

### M4 — Online ranking and integrated experience

- Deploy pinned model artifact behind FastAPI with JWT verification, nutrition-only allowlist, hard filters, explanations, provenance, version and fallback/no-result state.
- Test that workout tables cannot be queried by recommender service; reject malicious extra fields; verify target, occasion, date and edited/deleted meal recomputation.
- Add consent-governed feedback only after RG-05 and separate owner authorization; it remains personal context, not Release 1 shared training.

### M5 — Operational/readiness review

- Select providers after current price, region, DPA/terms, backup/restore, deletion, support/admin access, security and cost cap are reviewed under RG-07.
- Complete security/isolation tests, export/delete and stale-job simulations, restore drill, performance/accessibility, model rollback, monitoring redaction and incident procedures.
- Pass applicable RG-01–RG-07 and obtain separate owner authorization for production deployment/real-user collection. No gate inherits approval from G6.

## Cross-cutting acceptance

- Keep P0 scope/IDs, India-first, adult 18+, required P0 weight (no recency gate), workout CRUD/export/delete, balanced priority, ₹0 initial spend and no calendar commitments.
- Preserve OD-18 UTC + IANA zone + saved local meal date + DST + effective/versioned target semantics.
- Recovery check-in collection stays deferred. No workout/recovery recommendation use in Release 1.
- Never claim user-level ML learning from sparse or absent signals, nor present deterministic fallback as trained model.
- Each work increment includes trace-linked tests, actual commands/results, user data privacy impact and rollback notes.






## Owner-authorized execution reprioritization — 2026-11-22

The project owner explicitly reprioritized product work and authorized advancement of the listed food-source audit, Supabase schema/migration, real-data ingestion pipeline, legitimate nutrition-ML training/evaluation, and FastAPI/React integration workstreams despite incomplete M0 environment verification. This direction supersedes prior tracking language that required stopping all product work until M0 closure. It does **not** redefine or mark milestones complete, alter requirements, waive RG-01–RG-07, or remove R-45. M0 remains incomplete; R-45 and outstanding security verification remain blockers before production use. Do not resume Docker/WSL troubleshooting unless required for a specific implementation or test. No hosted Supabase, paid service, deployment, or production migration is authorized.
