# Requirement Traceability Matrix

**Status:** Draft. All mappings are proposed and link approved product capability domains (A–H) to journeys, API/data boundaries, ML where relevant and an objective acceptance scenario. Test IDs point to future tests; none is executed.

| Approved capability | Requirement IDs | Journey | API / data components | ML component | Acceptance |
|---|---|---|---|---|---|
| A. Profile/goals | FR-001–005, FR-024 | UJ-01, UJ-02, UJ-10 | auth, profile, goal version, diet rule; `/auth`, `/me`, `/profile`, `/goals` | context only; no demographic preference inference | AC-01–05, AC-24, AC-31 |
| B. Nutrition management | FR-006–011, FR-023–024, FR-031 | UJ-02–04, UJ-07, UJ-10 | food/recipe, nutrient observation, portion, custom food, meal/item, meal allocation; `/foods`, `/custom-foods`, `/meals`, `/nutrition`, `/preferences/meal-distribution` | Candidate features only; deterministic nutrient math/allocation stays outside ML | AC-06–11, AC-18, AC-23–24, AC-31, AC-47 |
| C. ML food recommendation | FR-015–021, FR-025, FR-030 | UJ-07, UJ-08 | exposure, ranked item, feedback, model version; `/recommendations/food`, `/feedback`, `/history` | candidate retrieval, constraints, trained ranker, reason codes, cold-start fallback | AC-15–21, AC-25, AC-30, AC-32–33, AC-38 |
| D. Workout management | FR-012–013, FR-022, FR-024 | UJ-05, UJ-10 | session, exercise, set; `/workouts`; user export/delete | P0 workout services retain owner-authorized CRUD/history/export/delete; fields excluded from first-release food-ranking features | AC-12–13, AC-22–24, AC-31, AC-45 |
| E. Recovery/training intelligence | FR-014, FR-026, FR-029 | UJ-06, UJ-09 | later self-report/check-in and workout history | Recovery check-in collection and intelligence are deferred; no first-release food-ranking use | AC-14, AC-26, AC-29, AC-31, AC-45–46 |
| F. Integrated intelligence | FR-015–019, FR-026 | UJ-07, UJ-09 | nutrition-only context for P0 `/recommendations/food`; workout/check-in records stay separate | first-release ranker uses allow-listed nutrition signals only; integrated nutrition/training intelligence deferred | AC-15–19, AC-26, AC-32–33, AC-45–46 |
| G. Progress/dashboard | FR-011, FR-022–024, FR-027–028, FR-032 | UJ-04, UJ-05, UJ-10 | dated meal/workout/weight records; progress dashboard | no ML needed for arithmetic trends; weight excluded from ranker; adaptation is P1 | AC-11, AC-22–24, AC-27–28, AC-50 |
| H. ML infrastructure | FR-017, FR-020–021, FR-025 | UJ-07, UJ-08 | dataset/model manifests, artifact registry, exposure/feedback | offline train/evaluate/version/monitor/rollback | AC-17, AC-20–21, AC-25, AC-33, AC-38 |

## Requirement-level traceability

| Capability | Requirement | Journey | API / data component | ML role | Acceptance |
|---|---|---|---|---|---|
| A | FR-001 | UJ-01 | Auth account/session | None | AC-01 |
| A | FR-002 | UJ-01 | Session restore/private route | None | AC-02 |
| A | FR-003 | UJ-01/10 | Profile | Context source only | AC-03 |
| A | FR-004 | UJ-02/04 | GoalVersion + deterministic calculator | No ML; provisional variants plus decline/no-target state | AC-04 |
| A/C | FR-005 | UJ-02/03/07 | DietRule / ingredient constraints | Hard filter before model | AC-05, AC-16, AC-32 |
| B | FR-006 | UJ-03 | Food/recipe search API | Candidate retrieval | AC-06 |
| B/C | FR-007 | UJ-03/07 | NutrientObservation, PortionDefinition | Candidate eligibility/input quality | AC-07 |
| B | FR-008 | UJ-03 | CustomFood | User data; optional content feature only with consent | AC-08 |
| B | FR-009 | UJ-03 | Meal/MealItem | Historical context if allowed | AC-09 |
| B | FR-010 | UJ-04 | Deterministic nutrition service | Explicitly outside ML | AC-10 |
| B/G | FR-011 | UJ-04/10 | Daily/history API, GoalVersion, Meal | Deterministic aggregates | AC-11 |
| D | FR-012 | UJ-05 | WorkoutSession | Authorized create/retrieve/edit/history/delete; included in user export/deletion; prohibited as first-release food-ranker input | AC-12, AC-45 |
| D | FR-013 | UJ-05 | WorkoutExercise/WorkoutSet | Authorized workout CRUD/history and user data management; prohibited as first-release food-ranker input | AC-13, AC-45 |
| E | FR-014 | UJ-06 | RecoveryCheckin, self-report scales | Deferred collection; if separately introduced later, prohibited from first-release food-ranker input | AC-14, AC-45 |
| C | FR-015 | UJ-07 | Recommendation endpoint and authenticated context | Nutrition-only allow-list; exclude workout/recovery | AC-15, AC-45 |
| C/E | FR-016 | UJ-07 | DietRule, ingredient/nutrient quality | Deterministic hard filter | AC-16, AC-32 |
| C/H | FR-017 | UJ-07 | DatasetVersion, ModelVersion, artifact | Fitted nutrition-only ranking model | AC-17, AC-33, AC-38, AC-45 |
| C/B | FR-018 | UJ-02/07 | Meal occasion, remaining budget, MealDistribution | Deterministic context adjustment using optional user allocation | AC-18, AC-47 |
| C | FR-019 | UJ-08 | Ranked response, provenance, reason codes | Model/fallback explanation metadata | AC-19 |
| C/H | FR-020 | UJ-08 | Exposure/Feedback | Explicit labels only; no-click remains unknown | AC-20 |
| C/H | FR-021 | UJ-07/08 | Recommendation fallback/status | Cold-start/error/empty fallback | AC-21 |
| D/G | FR-022 | UJ-05/10 | Workout history/progress summary | No ML required for arithmetic | AC-22 |
| B/D/E/G | FR-023 | UJ-10 | User-scoped histories and mutations | None | AC-23, AC-31 |
| A/H | FR-024 | UJ-01/10 | Export/delete endpoints, queued work and lifecycle | Export accessible records; deletion covers user-linked records/features/queued work; suppress stale reprocessing/re-imports; report provider-verified backup behavior | AC-24, AC-31, AC-35, AC-45, AC-48, AC-51 |
| H | FR-025 | UJ-07/08 | Model registry/exposure | Version, disable and rollback | AC-25, AC-33 |
| E | FR-026 | UJ-09 | Rule suggestion service | Not ML; deferred to subsequent release planning | AC-26 |
| G | FR-027 | UJ-10 | WeightLog | Required P0 create/history/edit/delete; optional logging frequency; no ML by default | AC-27, AC-50 |
| G/H | FR-028 | UJ-10 | Progress summary/preference controls | P1 explicit feedback adaptation | AC-28 |
| E/H | FR-029 | UJ-05/06/09 | Device integration/data consent | Deferred; any training-aware recommendation requires separate future enablement/model acceptance gate | AC-29, AC-46 |
| B/C | FR-030 | UJ-03/08 | Report/correction workflow | Feedback/review signal only after policy | AC-30 |
| B/G | FR-031 | UJ-02/07 | MealDistribution + preference API | User-controlled per-occasion kcal budgets; no universal schedule | AC-47 |
| G | FR-032 | UJ-04/10 | Nutrition/workout/weight dashboard | Deterministic summaries; missingness displayed | AC-50 |

## Data and ML requirement traceability

| Requirement | Acceptance | Boundary/notes |
|---|---|---|
| DATA-001 | AC-31, AC-45 | Workout CRUD/history/export/deletion remains available; no workout/recovery flow into food recommender or ML. |
| DATA-002 | AC-24, AC-27, AC-50 | P0 weight lifecycle and optional frequency; excluded from ranking by default. |
| DATA-003 | AC-18, AC-47 | User kcal allocation per occasion, sum bounded by daily target, no universal schedule. |
| DATA-004 | AC-17, AC-33, AC-48, AC-51 | Rights/provenance for external training sources; Release 1 first-party events excluded from shared-model training; individual personalization is distinct; analytics off by default; research separate. |
| ML-001 | AC-15, AC-45 | Nutrition-only first-release query/feature/train/inference/ranking boundary. |
| ML-002 | AC-17, AC-33 | Genuinely trained model using approved real nutrition-related signals. |
| ML-003 | AC-21, AC-33 | Distinguish new-user, preference-based, sufficient-history and fallback cohorts. |
| ML-004 | AC-33, AC-38 | Locked final test; threshold set and frozen before evaluation. |
| ML-005 | AC-33 | Owner acceptance gate with actual baselines, uncertainty, coverage and safety. |
| ML-006 | AC-46, AC-48 | Release 1 first-party event exclusion from shared training; individual personalization separate; future workout/recovery use remains gated. |

## Security, privacy and safety traceability

| Requirement | Acceptance | Requirement | Acceptance |
|---|---|---|---|
| SPS-001 | AC-51 | SPS-002 | AC-48 |
| SPS-003 | AC-31 | SPS-004 | AC-37 |
| SPS-005 | AC-37 | SPS-006 | AC-40 |
| SPS-007 | AC-24, AC-35, AC-48, AC-51 | SPS-008 | AC-37 |
| SPS-009 | AC-07, AC-19, AC-30 | SAFE-001 | AC-04, AC-19 |
| SAFE-002 | AC-16, AC-32 | SAFE-003 | AC-49 (nutrition review gate) |
| SAFE-004 | AC-49 (clinical review gate) | SAFE-005 | AC-26, AC-49 |
| SAFE-006 | AC-19, AC-21, AC-30 | SAFE-007 | AC-18, AC-49 (nutrition review gate) |

## Non-functional traceability

| Requirement | Acceptance / verification |
|---|---|
| NFR-001 | AC-31 |
| NFR-002 / NFR-003 / NFR-016 | AC-37 |
| NFR-004 / NFR-015 | AC-35 |
| NFR-005 | AC-39 |
| NFR-006 | AC-34 |
| NFR-007 | AC-04, AC-10 |
| NFR-008 | AC-36 |
| NFR-009 | AC-40 |
| NFR-010 | AC-38 |
| NFR-011 | AC-19 |
| NFR-012 | AC-07 |
| NFR-013 | AC-41 |
| NFR-014 | AC-24, AC-42 |
| NFR-017 | AC-43 |
| NFR-018 | AC-44 |
| NFR-019 | AC-11 |
| NFR-020 | AC-16, AC-32 |

## Test implementation map (proposed)

| Verification layer | Planned coverage |
|---|---|
| Unit | Target calculator; unit/portion scaling; date/timezone handling; workout validation; eligibility rule; explanation/reason serialization; model feature and metrics determinism. |
| API/service | Auth required; input/error schemas; idempotency; CRUD scoping; recommender response; fallback and rate-limit behavior. |
| Database/security integration | Migration up/down/forward; account A/B isolation on every resource; child-parent ownership; grants/policies; export/delete cascade; backup restore. |
| ML pipeline | License manifest required; chronological split; leakage assertions; actual baseline/model results; repeatability; cold-start and constraint coverage. |
| End-to-end/accessibility | Ten journeys in `USER_JOURNEYS.md`, keyboard/accessibility, mobile responsive behavior, fail states. |
| Operations/release | Clean build/deploy preparation, secrets scan, TLS, monitoring/alerts, latency/load, rollback, cost guard. |

## Downstream release-gate traceability

| Gate | Requirements / acceptance criteria affected | Traceability and release boundary |
|---|---|---|
| RG-01 | OD-05; FR-018; SAFE-003/SAFE-007; AC-18, AC-49 | Numeric meal-size guardrails and related safety acceptance stay disabled until qualified nutrition review and owner acceptance. |
| RG-02 | OD-21; FR-004; SAFE-001; AC-04 | Formula variants may be implemented/tested with synthetic fixtures after authorization; production target calculation stays disabled until qualified nutrition review and owner acceptance. |
| RG-03 | OD-15; SAFE-004/SAFE-005; AC-49 | Approved no-recommendation/scope-limit direction is binding; final categories, decision table and clinical wording cannot ship until clinical review. |
| RG-04 | OD-13; DATA-001/004; SPS-001/007; FR-024; AC-24, AC-35, AC-45, AC-48, AC-51 | Production collection/storage is blocked pending reviewed lifecycle policy and provider evidence. Workout access/export/deletion remains an authorized independent service requirement. |
| RG-05 | OD-14; SPS-002; DATA-001/004; AC-48, AC-51 | Real-user collection and gated processing remain blocked pending review. Release 1 shared-model training exclusion, default-off analytics and separate research remain unchanged. |
| RG-06 | OD-02; FR-001; AC-01 | Public registration through the proposed 18+ mechanism remains blocked pending privacy/legal review; the 18+ boundary remains approved. |
| RG-07 | OD-09/13; NFR-004/015/018; SPS-005/007; AC-35/37/44/51 | Provider-specific architecture claims remain provisional until current capability/terms evidence is reviewed; production storage/collection remains blocked as applicable. |

The authoritative scope, evidence, accountable review roles, blocking conditions and current status for each gate are in `RELEASE_GATE_REGISTER.md`. Requirement/acceptance IDs are unchanged by this governance mapping.

## Owner decision and approved-baseline trace (2026-11-20)

| Decision/baseline | Requirement coverage | Acceptance evidence | Disposition |
|---|---|---|---|
| OD-01 India-first | FR-006/007/009/011/027; NFR-019; DATA-004 | AC-06/07/09/11/27/43/52/60 | Owner-approved bounded scope; actual source rights/coverage required; no unsupported claims; other markets separate |
| OD-04 complete P0 | FR-001–013, 015–025, 027, 031–032; NFR-001–016, 018–020; DATA-001–004; ML-001–006; SPS-001–009; SAFE-001–007 | Existing mapped ACs for each ID | Owner-approved exact baseline; dependencies/RG gates apply; P1/deferred remain unchanged; numeric NFR proposals provisional |
| OD-18 event/local-date/goal semantics | FR-004/009/011/012/023/027/031; NFR-019; DATA-002/003; SPS-006 | AC-09/11/12/23/27/47/53–59 | Owner-approved UTC/IANA, stable local date, DST, date-only, effective target and auditable correction behavior |

**P0 arithmetic:** 27 FR + 19 NFR + 4 DATA + 6 ML + 9 SPS + 7 SAFE = 72. AC-52 covers measurable market coverage/localization; AC-53–59 cover time/date/targets; AC-60 covers bounded India defaults. AC-45/46 retain their approved meaning.
