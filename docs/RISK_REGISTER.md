# PlateCoach Risk Register

| ID | Risk | Likelihood | Impact | Mitigation / evidence needed | Owner | Status |
|---|---|---:|---:|---|---|---|
| R-01 | Primary audience and first-release boundary remain unvalidated/unprioritized despite approved capabilities | High | High | Execute owner-approved primary research; compare segments without assuming a winner; prioritize afterward | Project owner / Codex | Open |
| R-02 | No dataset has been selected; historical Food.com assets are optional and not verified in this checkout | High | High | Define recommendation problem first; assess alternatives, nutrition/interactions, licensing, quality and evaluation fit; report no metrics until run | Codex / project owner | Open |
| R-03 | Nutrition units/provenance can be misunderstood, especially in legacy candidate data | Medium | High | Verify each selected source's data card/schema; use vetted food references and clear provenance before calculations or claims | Data/research owner | Open |
| R-04 | Existing untracked deployment, status, Supabase and other artifacts may contain user work | Medium | Medium | Preserve and inspect before any cleanup; current Git status cannot be verified in this environment | Project owner / developer | Open |
| R-05 | Existing frontend uses session storage; persistent secure accounts/data are not established in the reviewed source | High | High | Treat persistence/security as unbuilt requirements; compare provider options and require G6 architecture approval | Architecture owner | Open |
| R-06 | Competitor overlap may make broad “all-in-one AI coach” differentiation unsupported | High | High | Do not use first/unique claims; test specific unmet user jobs and competitor workarounds in primary research | Product owner / Codex | Open |
| R-07 | Food localization, recipe variation, portion estimation and nutrient accuracy may reduce recommendation quality | Medium | High | Validate coverage and methods for intended cuisine/users; expose editable estimates and uncertainty; do not equate image recognition with nutrition accuracy | Data/ML owner | Open |
| R-08 | Vendor AI/personalization claims may not demonstrate model quality, safety or real-world benefit | High | High | Require technical disclosure/evaluation criteria and failure cases during feasibility; separate deterministic calculations from ML predictions | ML/product owner | Open |
| R-09 | Recommendation inputs contain sensitive nutrition, body and recovery-related data, while user trust/data willingness is unknown | Medium | High | Minimize collected data; define consent, access/isolation, retention/deletion, explanation and user controls before implementation | Security/privacy owner | Open |
| R-10 | Public prices are dynamic, regional, promotional and not directly comparable; affordability cannot be inferred from web snapshots | High | Medium | Verify current India checkout only within approved research scope; ask about actual cost trade-offs with consent; do not set product pricing from competitor page prices | Product owner | Open |
| R-11 | Wearable-derived recovery features may be inaccessible, costly or inappropriate as a baseline assumption | Medium | Medium | Distinguish device measurements from self-reports; validate device access and user preferences; keep recovery claims bounded | Product/ML owner | Open |
| R-12 | Historical market studies may be generalized beyond their samples, app versions, or geography | Medium | Medium | Record publication date/method; use current primary product sources plus authorized local user evidence; state limitations | Codex / research owner | Open |
| R-13 | Public product capability may be confused with user awareness, actual use, successful decision completion, or recurring unmet need (especially O1) | High | High | Keep the evidence ladder separate; compare recent successful and unsuccessful behavior episodes across segments; use explicit O1 weakening/falsification criteria; do not claim differentiation from a feature matrix | Product/research owner | Open |
| R-14 | Historical India food-data studies may be confused with current app performance or raw-food tables may be treated as cooked-recipe validation | Medium | High | Preserve March 2016 collection date and cited Pasricha 1997 / 1982 NIN reference; distinguish IFCT raw composition, composite recipes, household variation and user-submitted records; require current app/data benchmark only if separately scoped | Data/research owner | Open |
| R-15 | Coaching or app list prices may be treated as proof of user affordability or willingness to pay | High | Medium | Record geography, service format, billing period, promotion/bundle and date; ask about actual choices/cost constraints with consent; do not rank affordability from web snapshots | Product/research owner | Open |

**Research-state note (2026-11-20):** Iteration 2A Revision 1 used public sources only. No interviews, surveys, competitor installations, local checkout tests, datasets, or participant personal data were collected or examined. Git status remains unverified due the recorded dubious-ownership error.

## Iteration 3 feasibility risks (2026-11-20)

| ID | Risk | Likelihood | Impact | Mitigation / trigger | Owner | Status |
|---|---|---:|---:|---|---|---|
| R-16 | Existing app appears more complete than its workflows: training/recovery values have no connected entry UI, default catalog is empty, and data is session-scoped | High | High | Requirements map every UI claim to a working user journey; prioritize persistence and data provenance; do not present prototype state as production functionality | Product/engineering | Open |
| R-17 | Candidate recipe interaction datasets may lack commercial/training rights or adequate nutrient/portion quality | High | High | Obtain original terms and rights review; field/coverage audit; keep academic data out of production if terms do not grant use; maintain a licensed fallback or revise ML release scope | Data/ML owner | Open |
| R-18 | Sparse/misaligned training signals may make meal-context and dietary-constrained recommendations infeasible or misleading | High | High | Define labels and event context; temporal holdout; evaluate coverage/cold start and constraint correctness separately; transparent fallback; no fabricated score or health claim | ML/product | Open |
| R-19 | RLS or API authorization errors could expose one user's nutrition/workout records or permit cross-owner child relations | Medium | Critical | Threat-model data paths; parent-child ownership constraints; default grants review; account-isolation integration tests; secret key boundary; restore and incident rehearsal before real-user pilot | Security/engineering | Open |
| R-20 | Deployed architecture cost grows through multiple providers, inference compute, backups, email and monitoring beyond assumed free tiers | Medium | Medium | Set workload assumptions and budget; compare provider quotes/regions; cost alerts and spend caps; measure CPU inference before scaling | Product/operations | Open |
| R-21 | Git working tree may contain user changes not visible because ownership blocks status | High | High | Do not change global safe.directory or clean/move files; owner/admin resolves repository ownership or grants a safe repository-local workflow before development/handoff | Project owner | Open |
| R-22 | Current Vercel deployment fails at Vite executable permission; actual root cause not confirmed | Medium | Medium | Reproduce on a clean checkout/CI; verify project root, npm lockfile/install, build command and generated files; do not commit node_modules or dist | Engineering | Open |

## Iteration 4 requirements risks (2026-11-20)

| ID | Risk | Likelihood | Impact | Mitigation / trigger | Owner | Status |
|---|---|---:|---:|---|---|---|
| R-23 | India-first is decided, but rights-cleared India food/serving coverage and the 18+ mechanism remain unverified | Medium | High | Measure actual coverage from rights-cleared sources without exhaustive claims or preference inference; obtain RG-06 review before public registration; do not collect DOB/ID by assumption | Product/data owner | Open |
| R-24 | Meal-slot size guidance lacks quantitative portion/energy bands and may conflict with user schedule, culture, goals or nutrition needs | High | High | Obtain owner and qualified nutrition review; provide user override; keep thresholds configurable and never infer universal dinner cap | Product/nutrition owner | Open |
| R-25 | Training dataset licensing/coverage may block a genuine first-release ML recommender | High | Critical | Rights/field audit before training or display; keep ML release blocked if no valid source; seek license or separately authorized feedback program; never fabricate labels/results | Data/ML owner | Open |
| R-26 | Draft numeric performance, availability and backup targets may not match approved budget/capacity | Medium | Medium | Treat as proposals; define load and service objectives at G5 after provider/workload study and validate with actual tests | Product/operations | Open |
| R-27 | BMR/calorie formula inputs and sex/gender representation may exclude or mislead some users | Medium | High | Review calculator assumptions and UX with qualified nutrition/product owner; clarify supported formula semantics, optionality and non-medical estimate before P0 approval | Product/nutrition owner | Open |
| R-28 | Recommendation feedback/personalization could be confused with permission for analytics, research or shared-model training | Medium | High | Release 1 first-party shared-model training is prohibited; analytics off by default; separate research and purpose controls; review notices and deletion propagation | Privacy/ML owner | Open |
| R-29 | Workout/recovery records could be inadvertently joined into the first-release food recommender despite the approved nutrition-only boundary | Medium | High | Enforce separate API/data access, allow-listed versioned nutrition feature schema, model-export exclusion, automated negative tests and AC-45; any future use must pass AC-46 | Product/ML/privacy | Open |
| R-30 | The approved ₹0 spend cap and free-tier limits may be incompatible with rights, security, backups, availability, support or real-user obligations | High | Critical | Plan local/free-tier work only; review official quotas and terms at G6; stop if required controls cannot be met at zero cost and present a costed alternative for explicit approval | Product/operations owner | Open |
| R-31 | Mandatory specialist reviews for safety, formula, consent and lifecycle remain pending as release gates, so affected production features/data activities remain blocked | High | Critical | Track RG-01–RG-07 separately from G4; apply safe/testable limits; collect required evidence before enablement/release and never mistake pending gates for approvals | Product owner | Open |
| R-32 | Pending downstream reviews for OD-05/13/14/15/21 may be mistaken as completed when only product direction is approved | Medium | Critical | Track owner direction separately from RG-01–RG-07 evidence/status; do not enable affected production behavior or claim professional/provider approval without evidence | Product owner | Open |
| R-33 | Deleted account data could be reintroduced by queued jobs, stale exports or source re-imports | Medium | High | Define deletion objectives and implement/verify suppression across queued processing, pipeline checkpoints and re-import; retain only justified records and separate non-personal model lineage | Privacy/data owner | Open |
| R-34 | First-party personalization or feedback data could be silently reused for shared-model training, analytics or research | Medium | High | Release 1 prohibits first-party events in shared-model training; analytics off by default and research separately authorized; enforce purpose boundaries and review notices | Privacy/ML owner | Open |

## Risks after OD-01/04/18 approval

- **OD-01 residual:** rights-cleared catalogue/serving coverage in India is unknown until data assessment; no source or completeness claim is approved. This is a data feasibility risk, not an open market decision.
- **OD-18 residual:** implementation must handle DST, event timezone retention, target versioning and auditable correction; schema/provider remain later decisions.
- **OD-04 residual:** baseline approved, but NFR-004/005/006/013/018 quantitative targets still need feasibility/owner calibration; relevant gates remain mandatory.

## Residual risks after OD-01/04/18 approval

- India-first is decided, but rights-cleared India catalogue/serving coverage is unknown until actual data assessment; this is a data feasibility risk, not an open market decision.
- OD-18 behavior requires faithful handling of DST, event-zone retention, goal versioning and auditable correction; provider/schema remain later decisions.
- The P0 baseline is approved, but NFR-004/005/006/013/018 quantitative thresholds need feasibility/owner calibration and related gates remain mandatory.

## G6 architecture risks — 2026-11-20

| ID | Risk | Likelihood | Impact | Mitigation / trigger | Owner | Status |
|---|---|---:|---:|---|---|---|
| R-35 | Proposed Supabase CRUD/RLS plus FastAPI recommender creates two API/security paths; inconsistent validation or a bypass view/service role could expose account data | Medium | Critical | G6 approval must confirm boundary; restrict recommender to nutrition view + caller JWT/RLS; deny workout table grants; test RLS/grants/views/RPC and API allowlist with adversarial account tests before any real data | Security/backend | Open |
| R-36 | No rights-cleared interaction data/label semantics have been selected; trained recommender acceptance may be infeasible | High | Critical | Separate source/use rights decision, source schema/coverage audit, no fabricated labels; block ML release if valid source/threshold/evaluation cannot be supported | Data/ML owner | Open |
| R-37 | Free tiers may pause, exhaust quota, lack automated backups or violate commercial-use terms; safe production cannot be assumed within ₹0 | High | Critical | Local-only/synthetic development; current official pricing snapshot in `docs/06-architecture/`; RG-07 and explicit costed owner approval before provider/prod use | Operations/product | Open |
| R-38 | G6 recommendation may be mistaken for final stack approval or implementation authorization | Medium | High | Mark all ADRs proposed; obtain owner acceptance and separate implementation authorization; no provisioning/deployment from architecture gate | Project owner | Open |
| R-39 | Supabase region, data transfer, support/admin access and deletion/backup behavior may not satisfy India-first/privacy requirements | Medium | High | Verify exact selected region, service terms, DPA, data routes, restore/deletion and account support access through RG-07/RG-04 before production data | Privacy/operations | Open |
| R-40 | Model artifact/version or training environment drift could load an unsafe, stale or incompatible model | Medium | High | Immutable artifacts, hashes, pinned dependency versions, model allowlist/version, smoke checks, rollback pointer and trusted artifact verification before promotion | ML/operations | Open |

G6 architecture remained a proposal at the time this risk block was first written; the owner approval recorded below supersedes that status. These risks do not claim that any review, provider check or mitigation test has passed.

## G6 correction risks — 2026-11-20

| ID | Risk | Likelihood | Impact | Mitigation / owner action | Status |
|---|---|---|---|---|---|
| R-41 | FastAPI identity-to-RLS claim propagation or pooled-session cleanup is misconfigured, causing cross-user reads | Medium | Critical | Dedicated non-BYPASSRLS role; transaction-local claims; invalid-token, A/B, concurrency and connection-reuse negative tests before release | Open |
| R-42 | Restricted recommender role gains indirect workout/recovery access through grants, views or functions | Low | Critical | No schema/table grants; security-invoker views only; static relation audit and denied-query integration tests | Open |
| R-43 | The trained model lacks rights-cleared, semantically valid interaction labels or cannot beat baseline | High | Critical | Dataset rights/label audit; lock threshold before test; report actual baseline comparison; block ML promotion if gate fails | Open |
| R-44 | Client and server nutrition arithmetic diverge or client values are persisted as canonical | Medium | High | Python domain package owns calculations; server validates and computes saved snapshots; API contract and reconciliation tests | Open |
| R-45 | Recommender DB runtime role owns application data, has elevated or inherited privileges, or reaches workout/recovery data through privileged objects | Medium | Critical | M0 must inspect role flags, superuser/BYPASSRLS, direct/transitive memberships, app-table owners, effective grants and object dependencies; block runtime until denied-query tests pass | Security/backend | Open |

TypeScript adoption is owner-directed incrementally for new/refactored modules and contracts. No mitigation tests have been run.

## G6 approval and authorization status — 2026-11-20

G6 is now owner-approved. The approval does not close risks R-35–R-45 or authorize mitigation implementation. Part 02/M0 remain blocked pending separate owner authorization; all RG-01–RG-07 remain pending. Dataset rights/selection, algorithm, provider, hosting region and ML threshold/evaluation protocol remain unresolved. M0 must prove the recommender runtime role's non-ownership, no-superuser/no-BYPASSRLS state, lack of privileged-role inheritance and lack of direct or indirect workout/recovery access before runtime use.

## M0 verification update — 2026-11-20

R-45 remains **Open / blocking**. M0 now has a fail-closed PostgreSQL catalog audit and denied-query scripts covering role flags, membership, ownership, effective privileges, RLS policies, application function execution and nested view dependencies. Static contract checks pass, but the database scripts have not executed because psql/server binaries and the recommender runtime role/schema are unavailable. The pre-existing PostgreSQL 18 data directory was left untouched. Do not treat SQL files or unit tests as proof of the actual database role.

### R-45 verification update — 2026-11-20

R-45 remains **Open / blocking**. Local tool discovery found no Docker daemon or PostgreSQL binaries/client, and no WSL distribution. The existing PostgreSQL 18 data directory was not accessed or changed. The local-only runner exited with code 2 at `psql was not found` before connecting; no role/catalog or denied-query script executed, so runtime role isolation is still unverified. Do not close this risk based on static SQL/tests. See `docs/06-architecture/M0_SECURITY_VERIFICATION_AND_NPM_TRIAGE.md`.


### R-45 verification environment correction — 2026-11-22

R-45 remains **Open / blocking**. The owner directed use of the official Supabase CLI local stack instead of a standalone PostgreSQL install. The stack is not presently runnable: Docker-compatible runtime and Supabase CLI are absent; WSL checks are denied and RAM/OS compatibility remain unverified. Use an isolated temporary project and reviewed synthetic fixture, not the unverified migration. No test executed and no mitigation is claimed. Hosted project parity remains a later, separately authorized check.

## R-45 status update — product workstreams may proceed, production remains blocked (2026-11-22)

Owner-authorized product workstream advancement does not satisfy R-45. Runtime-role ownership/privilege/transitive-access checks and denied queries remain unexecuted. Keep R-45 Open and blocking before any production recommendation service, production migration or real-user data path. The new catalogue migration and FDC adapter were not applied to a database. No Docker/WSL investigation is scheduled unless a concrete product test requires it.

### R-45 and remote target status — 2026-11-27

R-45 remains **Open / blocking**. Read-only dashboard observation found one PlateCoach-named project marked `main PRODUCTION` with zero public tables and a separate PlateCoach project paused with database controls disabled. Neither was labelled Dev; the intended development project's migration history/schema remain unknown. No project was started/resumed and no hosted query or change occurred. The new migration/event contracts and synthetic SQL tests are drafts only; static tests are not database role, grants, RLS, indirect-path or A/B isolation proof. Keep R-45 open until the approved local security tests actually execute and pass.
