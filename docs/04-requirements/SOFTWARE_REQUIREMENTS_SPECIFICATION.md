# PlateCoach Software Requirements Specification — Draft

**Version:** 0.1 (Iteration 4 draft)  
**Date:** 2026-11-20  
**Status:** OD-01/04/18 and 72-item P0 baseline owner-approved and reconciled. Final G4 recommendation is READY FOR OWNER APPROVAL; G4 itself is not passed until owner approves. G5 and Blueprint remain drafts. RG-01–RG-07 are mandatory downstream release gates, all pending; this is not implementation authorization.  
**Product scope authority:** `docs/00-project-overview/PRODUCT_DIRECTION_INPUT.md` and `PRODUCT_SCOPE.md`  
**Requirements detail:** companion documents in this folder

## 1. Purpose

PlateCoach is intended to help adults pursuing fitness goals make suitable food and training decisions through persistent tracking, deterministic nutrition calculations and explainable recommendations. The first-release food recommender uses nutrition context, explicit preferences and valid nutrition-related interaction signals only. Structured workout logs are a standalone P0 capability and are not first-release food-recommendation ranking inputs. Recovery check-in collection is deferred pending separate scope review.

The approved first-release requirements baseline describes a secure, persistent full-stack product with a genuinely trained and evaluated food recommender. The baseline does not authorize implementation or production use. A college presentation is an interim demonstration, not a substitute for working backend, storage, authentication, APIs, testing or ML. The complete P0 baseline is owner-approved, subject to requirement dependencies and downstream gates; it does not approve G4/G5/Blueprint or authorize implementation.

## 2. Scope and boundaries

### In scope for the owner-approved first-release baseline (P0)

- Adults 18+ (eligibility approved; proposed self-attestation mechanism pending RG-06) in India as the first intended market. Prioritize India-relevant foods/recipes and serving information subject to rights and actual source coverage; metric units default; applicable India localization. No exhaustive language/cuisine/item or compliance claims and no inferred individual diet, religion, language or regional preference. Other countries require separate future scope approval; segments remain hypotheses.
- Account lifecycle and private user profile/preferences/goals.
- Deterministic calorie/macro estimate using the two existing formula variants provisionally, with an explicit decline/no-target path. Unsupported, incomplete or unsuitable inputs produce no target; users retain non-target-dependent food logging and tracking. Food catalogue/custom food, quantity-based dated meal logging, daily and historical nutrition remain available.
- Basic structured workout logging. Recovery check-in collection is deferred. Required P0 weight tracking includes logging, history, editing and deletion; logging frequency is user-controlled and no recent entry is required for app access. P0 progress dashboards summarize nutrition, workout and weight data.
- A licensed food/recipe candidate source plus a genuinely trained and offline-evaluated ML ranker; nutrition goals/intake/budget, user-configured meal allocation, explicit preferences, valid nutrition-related interaction signals, hard restriction filters, explanations, fallback and feedback. Workout records remain available through authorized workout and user-data management services, but the first-release food recommender must not read them or pass them into its feature, training, inference or ranking paths. Recovery check-in collection is deferred.
- Persistent storage, authenticated APIs, user isolation, export/deletion objectives covering applicable records and queued processing, stale-job/re-import suppression, operational testing and safe deployment preparation. Development/testing uses synthetic data and appropriately licensed external datasets; real-user production collection awaits privacy/provider/lifecycle approvals and separate authorization.

### Later roadmap (P1/P2)

Training-aware food recommendations, integrated nutrition/training ranking, trained recovery intelligence, and learned relationships between workout history and food choices are deferred to subsequent release planning. Advanced analytics/adaptation, deeper training progression and conservative rule-based recovery coaching remain later candidates. Wearable integrations, image recognition, LLM/AI-generated plans, medical/clinical advice, social features, payments, and large-scale infrastructure remain deferred or excluded pending evidence and separate approval.

### Explicit exclusions and boundaries

- No diagnosis, treatment, injury assessment, clinical diet or claim of measuring physiological recovery.
- No real-user data collection, participant contact, public deployment or paid infrastructure without separate owner authorization.
- No dataset, exact provider project/region/hosting arrangement, final production schema, or model algorithm is selected. G6 approves Supabase PostgreSQL/Auth/RLS and FastAPI as the platform direction; provisioning remains gated.
- No invented dataset properties, interaction labels, trained model, metrics or success claims.

## 3. Intended users and assumptions

The three owner-provided segment hypotheses are: self-guided beginners with limited guidance; budget-conscious fitness enthusiasts unable to afford personalized coaching; and independent gym-goers who struggle to coordinate nutrition, training and recovery. They are not validated personas and none is selected as the primary target. Primary research is unexecuted and separately requires authorization.

Owner decisions: adult eligibility 18+; initial development spend ₹0; balanced delivery priority; required P0 weight tracking with optional frequency and no recency gate. The proposed self-attestation mechanism remains blocked for public registration pending RG-06 privacy/legal review. India-first is owner-approved; no paid service is authorized. Existing React/Vite is assessment evidence only. G6 approved Supabase PostgreSQL/Auth/RLS as the central data platform, with Supabase Storage for permitted assets where needed and FastAPI for authoritative nutrition calculations/recommendations. Project provisioning, region/terms, hosting and RG-07 due diligence remain open; dataset selection remains open; frontend approach follows approved G6. G4/G5, the Project Blueprint and G6 are approved; RG-01–RG-07 remain pending. See `OPEN_DECISIONS.md` and `RELEASE_GATE_REGISTER.md`.

## 4. Product roles and interfaces

Roles: signed-out visitor; authenticated account owner; restricted operational administrator/service identity. End-user access is limited to the authenticated user's own records. No coach/admin console is in P0. Per approved G6, Supabase Auth/PostgreSQL/RLS is the central identity and application-data platform, Supabase Storage is limited to permitted assets where needed, and FastAPI provides authoritative calculations and recommendation APIs. Exact project, region, terms, hosting and provisioning remain gated. The canonical food catalogue and application records stay in Supabase PostgreSQL; do not introduce another durable application data store without a justified approved architecture reason.

User-facing interfaces must support account entry with an 18+ eligibility gate, goal setup, food discovery/logging, user-configurable meal allocation, daily/historical nutrition, workout logging, weight logging/history, progress dashboards, contextual food recommendations and feedback. Recovery check-in collection is deferred. System interfaces are technology-neutral API contracts documented in `API_CONTRACT_DRAFT.md`.

## 5. Requirement conventions and priority

Requirements use stable IDs (`FR`, `NFR`, `DATA`, `ML`, `SPS`, `SAFE`, `AC`, `UJ`). **P0** means a release blocker for the first usable release; **P1** means important follow-on; **P2** means later/conditional. The specific capabilities listed as owner-approved in `FIRST_RELEASE_SCOPE.md` are binding; remaining P0 proposals require review. Every normative requirement ID has acceptance coverage and a trace row in `REQUIREMENT_TRACEABILITY_MATRIX.md`.

## 6. Functional and quality requirements

See `FUNCTIONAL_REQUIREMENTS.md` and `NON_FUNCTIONAL_REQUIREMENTS.md`. Key P0 behaviors include adult account lifecycle; user-owned profile/goals/restrictions; auditable nutrition values and portions; dated meal and workout records; persistent history; model-based personalized ranking separate from deterministic eligibility/nutrition calculations; feedback and cold-start fallback; and access isolation.

## 7. Data, ML and safety summary

Data entities, provenance and acquisition gate are in `DATA_REQUIREMENTS.md` and `PRELIMINARY_DOMAIN_MODEL.md`. The ML workflow, feature constraints, training/evaluation split and deployment gates are in `ML_REQUIREMENTS.md`. Until a rights-cleared, field-audited interaction source exists, ML training and first-release recommendation are blocked. Rules-only output cannot satisfy the ML requirement. No score or model is currently available.

Allergy restrictions are hard eligibility filters; missing ingredient/allergen or nutrition status is unknown, not safe. Display nutrient provenance, units, portions and uncertainty. Keep deterministic calculation separate from model predictions. Release 1 excludes first-party personal events/records from shared-model training; individual personalization is a distinct purpose, analytics is optional/off by default and research is separate. Medical/injury concerns suppress the affected recommendation using a no-recommendation/scope-limit state; clinical categories and final wording remain blocked by RG-03. Numeric nutrition guardrails remain blocked by RG-01. Details: `SECURITY_PRIVACY_SAFETY_REQUIREMENTS.md`; pending review gates are RG-01–RG-07 in `RELEASE_GATE_REGISTER.md`.

## 8. Non-functional requirements and acceptance

Privacy, authorization, security, reliability, latency, accessibility and operation requirements are in `NON_FUNCTIONAL_REQUIREMENTS.md`. Proposed numeric SLOs there are planning targets that have not been measured and require owner confirmation. P0 acceptance scenarios are enumerated in `ACCEPTANCE_CRITERIA.md`; traceability is in `REQUIREMENT_TRACEABILITY_MATRIX.md`.

## 9. Dependencies and constraints

- Rights-clear food/recipe interaction data and separately sufficient nutrition/portion data are the critical ML dependency; see Iteration 3 evidence in `docs/03-engineering-feasibility/DATA_ML_FEASIBILITY.md`.
- No dataset/profile cohort/model metrics can be asserted until an actual dataset is selected, audited and run.
- User-research authorization and ethics/consent conditions remain open; segment validation cannot be inferred from secondary sources.
- G6 platform direction is approved. Project provisioning, region/terms, deployment topology and RG-07 due diligence remain open. Dataset choice and model algorithm remain open. Project root Git status was unavailable during the requirements draft due a Git ownership restriction.
- Initial development spend is approved at ₹0; no paid service is authorized. Local/free-tier limitations may make production security, privacy, availability, backup or support infeasible; any paid alternative requires explicit owner approval. Release 1 training uses licensed external data; first-party events are excluded from shared-model training.

## 10. Approval and change control

G4, G5, the Project Blueprint and G6 are owner-approved. RG-01–RG-07 in `RELEASE_GATE_REGISTER.md` remain mandatory downstream gates; their pending status blocks affected production features/activities. M0 is separately authorized and in progress; its database-role security proof remains blocking. M1+ implementation, provider setup/provisioning, spending, production migrations, public deployment and real-user collection are not authorized by this requirements record.

## 11. Source of truth

This draft must not override approved product-owner decisions. If owner approval changes scope, update the source requirement, acceptance criterion, traceability row, open-decision record and changelog together. Research evidence, assumptions, proposals and owner decisions must remain distinguishable.

## Approved market, priority and temporal semantics (OD-01/04/18, 2026-11-20)

India is the first intended market. Food/recipe and serving coverage is prioritized only where rights-cleared sources actually provide it; source audits record observed coverage. Metric units are the default, with applicable India localization. Do not claim exhaustive Indian language/cuisine/food coverage, infer a user's diet/religion/language/region, or claim compliance from market selection. More countries require separate future scope approval.

Exactly the 72 P0 IDs listed in the owner decision record form the approved baseline. Priority does not waive dependencies or downstream gates. P1/deferred classifications remain unchanged, including deferred recovery check-ins. Proposed numeric NFR-004/005/006/013/018 thresholds are not commitments until calibrated/confirmed.

For timed events record UTC instant and IANA event timezone; preserve resolved offset/original local wall time where required for unambiguous interpretation/audit. Meals retain entered `local_date` and event zone; daily aggregation uses saved local date. Profile timezone changes affect future defaults/current display but never silently rebucket historical data. Date-only stays date-only. DST repeated times require explicit offset/occurrence; nonexistent local times are rejected. Weight is date-based, one current record/local date with explicit edit/replacement and optional cadence/no access gate. Workouts store actual time only when known. Goal versions preserve formula/version, input provenance, effective time/date and timezone; historical days use the effective version, and corrections are explicit/auditable. See AC-52–AC-60.
