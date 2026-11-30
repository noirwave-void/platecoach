# Food Recommendation ML Requirements

**Status:** All six ML requirements are part of the owner-approved P0 baseline. No dataset, trained model, labels, metrics or model result currently exist in this checkout. Rights clearance, valid evidence, evaluation and model acceptance remain blocking dependencies.

## Stable ML requirement IDs

| ID | Requirement | Acceptance |
|---|---|---|
| ML-001 | The first-release food recommendation service shall use an allow-listed nutrition-only input schema; workout/recovery data remain available to separate product services and are excluded from recommendation/ML queries, feature engineering, training exports, inference and ranking payloads. | AC-45 |
| ML-002 | Eligible food/recipe candidates shall be ranked by a genuinely trained/versioned model using rights-cleared real nutrition-related interactions; deterministic calculation and hard safety filters remain outside model inference. | AC-17, AC-33 |
| ML-003 | The system shall distinguish new-user preference-based, sufficient-interaction model-personalized, and fallback/empty recommendation states; the validated signal threshold is documented before final evaluation and sparse users are not misrepresented as learned-personalized. | AC-21, AC-33 |
| ML-004 | Evaluation shall use a leakage-safe locked final test set; model success metric and threshold are set from development/validation evidence and approved before final-test outcomes are inspected. | AC-33, AC-38 |
| ML-005 | Model promotion requires actual comparison to baselines, uncertainty/coverage/cold-start evidence, safety and provenance gates, and an owner-approved acceptance decision; otherwise first-release ML remains blocked. | AC-33 |
| ML-006 | Release 1 shall not use first-party PlateCoach user events or personal records to train/fine-tune a shared/general model. Individual personalization for that user's own recommendations is distinct and permitted only within approved product scope and applicable privacy/consent requirements. Workout/recovery use remains deferred until suitable data, rights, consent/governance, defensible labels/features, leakage-safe evidence, improvement over the nutrition-only baseline and separate model acceptance. | AC-46, AC-48 |

## Purpose and detailed boundary (ML-001)

Rank eligible food/recipe candidates for a user's next meal using a genuinely trained model and nutrition-focused context. First-release shared-model training uses only approved, appropriately licensed external datasets; first-party PlateCoach user events/personal records are excluded from shared/general model training and fine-tuning. For an individual's own recommendation experience, permitted preferences and eligible interaction history may be used only within approved scope and applicable privacy/consent requirements; this is not shared-model training. Analytics is optional/off by default and research is separate. Do not silently repurpose personal data. Workout sessions, exercises, sets, workout intensity/RPE, soreness, fatigue, sleep, recovery check-ins and derived training/recovery features are prohibited from first-release recommender queries/features/training/inference/ranking. This boundary does not restrict authorized workout services or account export/deletion. Recovery check-in collection is deferred. The calculator, nutrient arithmetic, allergy/restriction eligibility, portion scaling and nutrition-context safety rules remain deterministic. No target-dependent ranking shall invent a calorie budget when a user declines/no-target or has unsupported inputs; non-target-dependent tracking remains usable. The ranker must not override hard filters or claim medical benefit. A rules-only recommender does not meet P0.

## Pipeline and responsibilities

1. **Context construction:** authenticated identity; selected local date and meal slot; effective goal/target; meals consumed and remaining budget; explicit preferences/restrictions; prior meal/recipe interaction signals. Enforce an allow-listed nutrition-only feature schema; exclude workout/recovery fields from recommender queries and ML exports, features and inference. Authorized workout CRUD/history and account export/deletion remain outside this service boundary. Minimize payload and derive user ID server-side.
2. **Candidate generation:** retrieve from licensed, current catalogue; collaborative related-item/user-item candidates when interaction history exists; content/popularity fallback when cold start. Candidate generation never invents recipe IDs.
3. **Hard constraints:** remove explicit excluded/allergenic items and candidates with unknown ingredient/safety status or insufficient portion/nutrition facts for the requested nutrition budget. Store exclusion reason codes. A model score cannot reverse this step.
4. **Nutrition/context suitability:** deterministic portion and remaining-budget/macro checks, meal-slot handling and diversity rules. Lunch can permit comparatively more substantial portions; snack candidates are comparatively smaller; dinner is comparatively lighter and not excessively heavy. Exact thresholds/portion bands require owner review and evidence. Time-of-day must respect the user's local schedule and explicit meal selection; do not assume everyone eats on a fixed clock.
5. **Personalized ranking:** train a real classical model using rights-cleared observed interactions. Candidate options to compare include item-item collaborative filtering/implicit co-occurrence or supervised interaction ranking; content features (title/ingredients/tags/nutrients) support cold-start. Algorithm choice follows feature/data audit and actual baseline results.
6. **Explanation:** return item, portion/nutrient basis, source, uncertainty, user-controllable reasons, model version and personalized/fallback state. Do not expose a false causal explanation from a post-hoc score.
7. **Feedback:** any feedback collection requires separate owner authorization and approved purpose/privacy controls. If later collected for the user's service experience, persist explicit user action against exposure/model version, mark missing clicks unlabeled and do not presume a consumed meal is endorsement. Release 1 feedback/personal records are not shared-model training data.

## Training data and labels (ML-002, ML-006)

Training must use a documented appropriately licensed source with rights to train, evaluate and serve the model. Capture exact dataset version/hash, terms, feature schema, filtering, user/item IDs, rating/action meaning, timestamp timezone and missingness. Define positive and negative/unobserved events honestly. If negative sampling is used, identify it as sampled unobserved candidates, not observed dislikes. Never synthesize interaction records to inflate performance. Release 1 does not use first-party PlateCoach user events/personal records for shared-model training or fine-tuning, even if collected for an authorized service purpose. Real-user event collection remains separately gated by owner authorization, privacy review, purpose and applicable consent. Individual personalization remains a distinct product use, subject to purpose limitation and applicable review.

Potential first-release feature groups: item content (ingredients/tags/verified nutrients/portion/meal category), nutrition-related interaction history (counts, explicit ratings/feedback, recency), user-stated food preferences (only as needed), and nutrition meal context (occasion, remaining targets) where data/logic supports it. Maintain a versioned allow-list and automated negative tests rejecting workout/recovery fields. Avoid protected/sensitive demographic inference and leakage of target event/post-event features.

## Cold start and fallback

- New user with no interaction history: use only the explicit meal occasion, goal/intake and voluntarily stated food preferences/restrictions to filter and content-match eligible candidates; mark the result `preference_based` or `cold_start`, not trained/personalized.
- User with explicit preferences but insufficient valid interaction history: serve an eligible preference-based content fallback, explain the factors, and do not claim the model has learned that user's preferences.
- Sufficient interaction history: use the trained model only when the user's valid, permitted signal count/context meets the threshold set from development/validation evidence before final-test lock. Record the threshold and cohort definition in the model card. Do not invent a universal interaction count in this draft.
- New item: content score only where source/license/nutrition/portion is adequate.
- Sparse history/model unavailable/no eligible results: disclose preference-based fallback or empty state and allow search/manual choice. Never relax an allergy rule silently.
- Measure new-user, preference-based, sufficient-history and fallback cohorts separately.

## Evaluation protocol (ML-003, ML-004)

- Use per-user chronological holdout where timestamps are reliable and document timezone/tie treatment; optionally a global temporal test to assess drift. Training, vocabularies, user/item features and popularity counts must be fit from training data only.
- Evaluate on the same candidate universe available at the test time, with identical hard filters. Report any candidate sampling; unobserved is not negative.
- Compare fixed-seed random and training-only popularity baselines plus content and collaborative candidates. Compute user-level HR@10/Recall@10, NDCG@10, confidence intervals, catalog coverage, diversity, new-user/preference-based/sufficient-history coverage and restriction violation/unknown-data rates. No metrics are currently known.
- Separately evaluate nutrition-data coverage, portion correctness, meal-context handling, hard restriction exclusions, explanation completeness and fallback behavior; ranking metrics do not prove nutrition correctness or user benefit.
- No holdout interaction contributes to popularity, features, candidate generation or model fitting. Include executable leakage checks.

## Model acceptance and operations (ML-005)

Before production-eligible model release, require:

- approved data rights and reproducible versioned training/evaluation pipeline;
- an auditable nutrition-only feature manifest and tests proving workout/recovery fields are absent from training and inference;
- actual result table comparing model and baselines with uncertainty, coverage and cold/warm cohorts;
- use validation/development results and actual baseline evidence to propose a success metric and threshold; record and owner-approve them, freeze the full pipeline/config/candidate policy, and lock the final test set before any final-test result is inspected; do not derive or revise the threshold from the locked test results;
- hard-filter tests with 100% expected exclusions on curated test fixtures; no clinical/safety claims;
- model card with intended use, population/coverage, limitations, known bias, data license and baseline comparison;
- endpoint contract tests, model version attached, monitored errors/latency/empty results and tested disable/rollback.

If the model fails the owner-approved gate or no rights-cleared external interaction dataset exists, first release is blocked on the ML claim. Legitimate alternatives: obtain a suitable external-data license; use an expressly permitted dataset for model training while sourcing displayable recipe content separately; or revise release timing/scope with the owner. A separately authorized feedback pilot may support future individual-personalization or product research after privacy/ethics review, but Release 1 first-party events cannot be used as shared-model training fallback under OD-14. Do not call rule ranking ML or report unrun metrics.

Retraining is triggered only by reviewed evidence of drift/coverage/performance degradation or a new approved external dataset version. Retraining requires the same rights, reproducibility and approval gates; no automatic online learning in P0. Release 1 excludes first-party PlateCoach events/personal records from shared-model training regardless of consent. Any future change requires a separate owner decision and rights/privacy/governance review. Consent withdrawal applies to any separately authorized optional purpose and must propagate to its eligible data/derived outputs under the approved lifecycle; do not imply shared-model retraining is needed for Release 1 user deletion.

## External approval gates

The nutrition-only model boundary is unchanged. RG-01 gates numeric meal-size safety behavior; RG-02 gates production calorie-target calculation; RG-03 gates final medical/injury response details; RG-04/RG-05/RG-06/RG-07 govern applicable production data lifecycle, purposes, eligibility and provider controls. These gates do not authorize first-party Release 1 events for shared-model training and do not permit workout/recovery data in recommendation queries, feature engineering, training, inference or ranking. No gate is complete; see `RELEASE_GATE_REGISTER.md`.
