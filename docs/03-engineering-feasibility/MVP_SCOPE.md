# Proposed MVP Scope — For Owner Review

**Purpose:** smallest coherent first usable release consistent with the approved product vision. This proposal is not user-validated scope approval.

## MVP outcome

A signed-in user can set goals/preferences, persist meals and training history, see reliable dated nutrition/progress records, and receive a small ranked set of explainable eligible next-meal suggestions from a real trained/evaluated ML component. The system is safe when nutritional provenance or recommendation evidence is missing. It does not claim clinical or physiological assessment.

## Essential capabilities

1. **Account and profile:** create/sign in/recover/logout; session restoration; explicit consent/purpose; user-owned profile, goals, units, food preferences and restrictions; edit/export/delete path.
2. **Deterministic nutrition:** preserve tested calculator behavior, clearly label estimates; source/version/units/portion provenance for logged food; verified catalog plus custom items; dated meal and portion logging; daily and historical calorie/macros with correction/edit/delete.
3. **Food recommendation (central ML proof):** licensed recipe/food candidate source; reproducible genuinely trained personalization model; offline chronological evaluation against random, training-only popularity, content and collaborative baselines; user-level metrics/uncertainty and coverage; inference ranks eligible candidates using explicit remaining-budget/macro/meal-slot context; explanations, feedback, cold-start fallback and model version. No performance claim until actual results are produced.
4. **Training records:** session/exercise/set logging, reps, load, duration, muscle groups and optional perceived exertion; dated history and simple transparent volume/progression summaries.
5. **Recovery check-in (bounded):** optional self-report of soreness/fatigue/sleep; show records and conservative rule-based prompts only; make uncertainty visible; do not call it a physiological recovery score.
6. **Progress:** body-weight logging and simple history/trend; nutrition and workout summaries with clear date/timezone semantics.
7. **Operational/security foundation:** tested user isolation, input validation, migration/versioned schema, backups/restore, secrets, privacy controls, error/latency monitoring, model rollback and deletion path.

## Release gate for the ML claim

The first release is not “ML-powered” merely because it displays suggestions. Before calling the recommender an actual ML component, require: rights-cleared interaction data or separately approved consented data; reproducible fitting of a learned model; time-aware leakage-safe evaluation; reported baseline comparisons, confidence intervals, coverage and cold-start limits; hard constraint audit; versioned artifact and rollback. If these conditions cannot be met, present rule-based suggestions accurately and revise the release claim/scope with owner approval rather than fabricate model performance.

## Defer from the first release

- Trained recovery/fatigue model, physiological readiness claims and medical advice.
- Wearable integrations, continuous sensor/GPS collection or device-based readiness.
- Food-photo recognition, barcode image workflows, generative meal/workout plans and LLM coaching.
- Social feeds, trainer marketplace, chat, subscriptions/payments, multi-coach accounts.
- Automated adaptive calorie recalibration, clinical diets or disease management.
- Large-scale microservices, Kubernetes, real-time event streaming, online learning, complex feature store.
- Public marketing launch or broad real-user data collection until separate approval and security/privacy readiness.

## MVP success measures to define during requirements

Product owner should set measurable onboarding completion, successful meal/workout logging, recommendation request-to-feedback, eligible-candidate coverage, data quality, latency, reliability, safety failure and account-isolation criteria. Offline ranking relevance alone is insufficient. Do not choose numeric thresholds without baseline evidence and owner review.

