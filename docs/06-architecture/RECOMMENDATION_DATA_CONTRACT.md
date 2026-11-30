# Nutrition Recommendation Feature and Event Contract

**Status:** M0/M3 design contract, not an implemented or approved trained-model interface. No dataset, ranking algorithm, event collection purpose, or model is selected. First-party event collection/serving remains subject to applicable consent, privacy and RG gates.

## Boundary

The Release 1 ranker is nutrition-only. Workout, exercise, weight history, soreness, fatigue, sleep and recovery are absent from request bodies, database reads, feature engineering, training rows, inference payloads and ranking. Recovery check-ins are deferred. First-party PlateCoach records/events are excluded from Release 1 shared-model training and fine-tuning. Authorized personal nutrition context may be used only for that same user's request after the applicable purpose/consent gate; it does not update shared model parameters.

## Request contract (server-derived facts marked `server`)

| Field | Type / source | Use |
|---|---|---|
| `subject` | verified Supabase JWT `sub` (`server`) | RLS-scoped owner filter only; never accepted from body/query. |
| `local_date` | ISO local date | Selects the meal diary day as recorded, not a UTC date rebucketed using a changed profile timezone. |
| `time_zone` | IANA identifier | Interprets the selected local day and timestamps. |
| `meal_occasion` | `breakfast | lunch | dinner | snack` | Candidate context only; no hardcoded schedule or clock-based inference. |
| `goal_state` | `available | unavailable` (`server`) | No target means no budget-fit claim; use the explicit no-target behavior. |
| `goal_version` | effective target version ID (`server`) | Audit/recompute against the target that applied to this day. |
| `target_kcal`, `target_protein_g`, `target_carbohydrate_g`, `target_fat_g` | validated target snapshot (`server`) | Deterministic remaining-budget calculation. Not trusted from client. |
| `consumed_*` and `remaining_*` | aggregate of saved normalized `meal_items` for this `user_id` and `local_meal_date` (`server`) | Count every saved meal item once; do not infer intake from recommendation events. |
| `preference_codes` | explicit `user_food_preferences` values (`server`) | Hard exclusions for allergens/dietary constraints; positive preferences may be ranking features only where known/validated. |
| `candidate_features` | approved catalogue snapshot (`server`) | Nutrient values/basis/portion, ingredient links and source/version metadata; incomplete or unsafe candidates fail deterministic eligibility as applicable. |

The API rejects unknown fields. It does not accept client `user_id`, calorie totals, targets, workout/recovery data, or client-generated nutrient values as authoritative facts.

## Deterministic eligibility before ranking

1. Resolve the effective target and exact saved local-day meal items for the verified subject.
2. Calculate remaining nutrients and candidate portion nutrients with the versioned Python domain service, preserving full precision internally and recording source basis/provenance.
3. Apply hard allergy/restriction, candidate-quality, portion, meal-occasion, and available-budget constraints. The model cannot reverse a failed hard constraint.
4. If no target exists, return the explicit no-target state; do not claim a candidate fits a daily budget. If calories are exhausted while macros remain short, state the constraint and do not imply more calories can fit.
5. Pass only eligible candidate IDs plus the allowlisted nutrition/occasion/preference features to the ranker. A model score changes order only. Final response values and reason codes come from verified deterministic context.

No universal meal calorie split is assumed. Unallocated budget is valid. Alternative meal plans are separate choices and are never summed together. Already logged meal occasions are not asserted to be upcoming.

## Candidate-ranking interface

**Input:** `feature_schema_version`; serving context; target/consumed/remaining nutrition vector or explicit no-target state; validated user-controlled preference codes; candidate IDs with their nutrition feature vectors, source/portion basis and supported occasion metadata.

**Output:** one score per supplied eligible candidate and a stable tie-break key. The ranker can only reorder eligible candidates; it cannot add candidate IDs, modify numeric nutrient facts, produce an unapproved portion, bypass hard filters or access personal/workout tables. Deterministic sorting breaks equal scores reproducibly.

**Algorithm remains open.** The class of permitted methods is constrained by the approved course scope and the audited data. Do not name a winning technique before source/label/provenance and feature audits justify it.

### Initial feature schema candidates

| Group | Proposed fields | Training/serving source and restriction |
|---|---|---|
| Labelled external interactions | source user key, recipe/food key, timestamp, explicit rating/action, missing/zero-rating meaning | External dataset only after rights and label audit. Use an action only for its documented meaning. No synthetic negatives. |
| Recipe/content attributes | ingredient tokens, recipe name/description, cuisine/occasion, serving and nutrient vectors | Only fields actually available, rights-cleared, normalized and provenance-linked. India coverage must be measured, not asserted. |
| Current user's nutrition context | effective target vector, saved consumed/remaining vector, explicit dietary/allergen exclusions and preferences | Per-request serving context; user-specific only. Never exported to shared Release 1 training. |
| Candidate composition | validated serving nutrient vector and source/portion version | Canonical Supabase catalogue plus deterministic scaling. Unknown required values make the candidate ineligible. |
| Excluded feature family | workout logs, exercises/sets, weight history, soreness, fatigue, sleep, recovery or proxies derived from these | Prohibited from all Release 1 recommendation and ML paths. |

The eventual schema must record names, type, unit/basis, null semantics, source, transformation version, temporal availability and whether a field is serving-only or external-training-only. It is not frozen until the actual dataset audit.

## Impression, candidate and feedback semantics

- A **served impression** means the API returned a ranked slate for the authenticated user. It is not proof that the user viewed, selected, prepared or consumed a candidate.
- Each impression stores a generated idempotency/request key, UTC `timestamptz`, user-local date, IANA timezone, occasion, catalogue-manifest version, feature-schema version, ranking mode and (for a trained ranker) immutable model version.
- Each candidate row stores its one-based rank position, food/recipe ID, source catalogue version and a finite set of explanation reason codes tied to actual allowed context. Rank position is unique within an impression.
- Explicit feedback actions are separate append-only rows tied by composite user/impression/candidate keys. The first schema draft allows `helpful`, `not_helpful`, `saved`, `not_relevant`, `portion_too_large`, `portion_too_small`, `nutrition_inaccurate` and `allergen_or_restriction_issue`.
- An ignored, unclicked, unseen, unselected or missing candidate creates **no negative label**. A save is not evidence of consumption. A rating/action is not automatically a training label; the future label audit must approve the task mapping.
- The database schema enables user-scoped storage and export/delete access; it does not authorize external model training. Shared-model training must exclude these first-party records in Release 1. Personal feedback-based reranking remains gated on approved purpose/consent/privacy behavior.
- Do not log raw health text, JWTs, unnecessary profile measurements, or full model feature vectors. Store only what the approved purpose and deletion/export contract needs.

## Evaluation readiness checklist

Before model training: dataset rights/provenance for acquisition, processing, training, evaluation, inference and artifact/display uses; actual fields and missingness; defensible explicit label semantics; no proxy/synthetic labels; one locked leakage-safe split; same eligible candidate universe for trained model and baselines; training-only feature fitting/popularity; user-disjoint cold-start cohort; user-level HR@10 plus NDCG@10/Recall@10 and paired uncertainty; constraint suite; no-workout schema checks; reproducible manifest/artifact hash and rollback. Owner-approved threshold/protocol and applicable RG decisions remain prerequisites to locked-test use. No metric is claimed.

