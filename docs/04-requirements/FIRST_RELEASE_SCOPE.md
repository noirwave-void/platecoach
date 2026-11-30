# First Usable Release Scope and Priority Classification

**Status:** OD-01/04/18 and 72-item P0 baseline are owner-approved. Final G4 recommendation is READY FOR OWNER APPROVAL; G4/G5/Blueprint remain pending owner approval. RG-01–RG-07 are mandatory downstream gates and pending. No public release, provider selection or paid resource is authorized.

## Release outcome

An adult user can create a private account, configure a goal and explicit food constraints, discover foods with trustworthy provenance, persist dated meals and workout records independently, review nutrition/workout histories, and receive explainable next-meal options ranked by a genuinely trained/evaluated nutrition-only model. Nutrition totals and hard eligibility remain deterministic. Workout/recovery data are not first-release ranking inputs. If rights-cleared data or approved evaluation criteria are unavailable, the ML release gate is blocked; a rules-only experience must not be called ML.

**Approved capability baseline:** the owner explicitly approved persistent profiles/goals, nutrition and meal tracking, calorie/macronutrient calculations, persistent workout tracking, and a genuinely trained/evaluated nutrition-focused food/recipe recommender with personalized ranking, explanations and feedback. This approval fixes workout/recovery exclusion and deferral below. OD-04 separately approves the complete 72-item P0 baseline in the decision record, subject to dependencies/gates; it does not approve a dataset/provider/architecture or G4/G5.

## P0 — required for first usable release

- Auth/session/profile/goals/preferences and secure per-account ownership.
- Deterministic calorie/macro calculation using the two existing formula variants provisionally, with explicit decline/no-target behavior; no unsupported/incomplete/unsuitable inputs yield a target, and food logging/applicable tracking remain available without one. Estimates are not clinically precise; production target calculation remains blocked pending RG-02.
- Usable licensed food/recipe catalog and custom foods with source/basis/portion details.
- Dated quantity-based meal logging, correction/deletion, day totals and history.
- Persistent structured workout tracking as a standalone capability. Recovery check-in collection is deferred pending separate scope review; any workout/recovery data remains excluded from first-release food ranking and model training.
- Required P0 weight log, history, edit and delete. Logging is optional in frequency and missing/recentness never gates other app access.
- P0 progress dashboards for nutrition totals/remaining targets, workout history/progression and weight history/trends; absent data must be shown as missing, not fabricated.
- Rights-cleared interaction source, reproducible fitted ranker, temporal leakage-safe evaluation, baseline comparison and owner-approved release gate.
- Nutrition-context meal candidates using supported goal/intake/budget context, meal occasion, explicit food preferences and rights-cleared external interaction data, hard restriction filters, explanation, cold-start fallback and model versioning. Users may configure or decline per-occasion calorie allocation. Do not impose unreviewed numeric meal-size safety guardrails or describe allocations as clinically validated. First-party events/personal records are excluded from shared/general-model training in Release 1. No workout/recovery feature may enter the ranker.
- Account export/deletion objectives covering applicable profile, meals, weight, workouts, preferences, feedback, user-linked derived features and queued work; suppress stale reprocessing/re-import. Provider-verified backup expiry must be disclosed; no immediate backup deletion promise. Isolation tests, backup/restore, validation, monitored service, cost controls and release QA.

**Rationale:** persistent workouts are a P0 product capability in their own right; nutrition-only ranking keeps the first ML release within validated evidence and avoids unsupported cross-domain inference.

## P1 — next release after evidence/feedback

- More detailed workout progression analytics, training load summaries and period comparisons.
- Conservative rule-based recovery/rest prompts with reviewed escalation language.
- Richer user preference adaptation, alternatives/portion personalization, locale/cuisine catalogue coverage expansion, data correction operations and improved accessibility/localization.
- More advanced analytics and integration reliability after actual usage feedback.
- Training-aware food recommendations and integrated nutrition/training recommendation ranking, only after the future enablement criteria and separate model acceptance review are met.

## P2 — later / conditional

- Trained recovery intelligence and learned relationships between workout history and food choices, plus readiness prediction, wearable integrations, image recognition, generative/LLM plans, real-time sensor stream, social/community, coach marketplace, subscriptions/payments, multi-coach accounts, online learning, large-scale microservices or GPU compute.
- Each needs separate evidence, rights, consent, risk review, cost approval and product-owner prioritization.

## Preconditions / stop conditions

1. No dataset selected: assess original terms, rights and actual fields before ingestion/training/serving.
2. If no rights-cleared external interaction source supports genuine model training/personalized ranking, the P0 ML feature is blocked. First-party user events are not a Release 1 shared-model training fallback. Do not collect user events without separate authorization, fabricate events or claim rules are ML.
3. Configurable user allocations are retained as product direction. Numeric meal-size guardrails and related safety acceptance remain blocked by RG-01 pending qualified nutrition review and owner approval; do not claim clinical validation.
4. Age eligibility 18+, required P0 weight tracking (without a daily/recent-entry gate), balanced delivery priority, and ₹0 initial development spend are approved. India is the first intended market with bounded evidence-based coverage; other countries require separate future scope approval. Proposed self-attestation is blocked by RG-06; no deadline was provided.
5. Development/testing use synthetic data and appropriately licensed external datasets. No real-user production data collection or public deployment is authorized until all applicable RG-01–RG-07 gates pass and separate owner authorization exists. The approved development spend ceiling is ₹0; no paid service is authorized without fresh explicit owner approval.

## Mandatory downstream release gates

The feature-level and production-level restrictions are defined in `RELEASE_GATE_REGISTER.md`. All seven gates are currently pending. A pending gate does not automatically block requirements approval, but the affected production behavior/data activity must stay disabled or restricted until passage. Public release and real-user production data collection require every applicable RG-01–RG-07 gate to pass plus separate owner authorization.
