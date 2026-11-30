# Preliminary Domain Model

**Status:** Technology-neutral conceptual model for review. This is not a production schema or migration.

## Relationships

```mermaid
erDiagram
  ACCOUNT ||--|| PROFILE : owns
  ACCOUNT ||--o{ GOAL_VERSION : sets
  ACCOUNT ||--o{ DIET_RULE : configures
  ACCOUNT ||--o{ CUSTOM_FOOD : defines
  ACCOUNT ||--o{ MEAL : logs
  ACCOUNT ||--o{ MEAL_DISTRIBUTION : configures
  MEAL ||--|{ MEAL_ITEM : contains
  FOOD ||--o{ NUTRIENT_OBSERVATION : describes
  RECIPE ||--o{ RECIPE_INGREDIENT : contains
  RECIPE_INGREDIENT }o--|| FOOD : maps_to
  ACCOUNT ||--o{ WORKOUT_SESSION : logs
  WORKOUT_SESSION ||--|{ WORKOUT_EXERCISE : includes
  WORKOUT_EXERCISE ||--|{ WORKOUT_SET : contains
  ACCOUNT ||--o{ RECOVERY_CHECKIN : reports
  ACCOUNT ||--o{ WEIGHT_LOG : records
  ACCOUNT ||--o{ RECOMMENDATION_EXPOSURE : receives
  RECOMMENDATION_EXPOSURE ||--o{ RECOMMENDATION_ITEM : ranks
  RECOMMENDATION_ITEM ||--o{ FEEDBACK : receives
  MODEL_VERSION ||--o{ RECOMMENDATION_EXPOSURE : serves
  DATASET_VERSION ||--o{ MODEL_VERSION : trains
```

## Entity definitions and integrity rules

| Entity | Principal attributes | Rules |
|---|---|---|
| Account | Auth-provider subject, status, created/verified timestamps | Identity provider source of truth; no duplicate credential storage. |
| Profile | Unit preferences, timezone/locale, adult eligibility attestation status/time, minimum demographic inputs, update time | One per account; proposed age gate stores no date of birth/identity document; keep optional fields nullable. |
| GoalVersion | Goal type, age/height/weight/formula parameter/activity/goal inputs, deterministic result, formula version, effective interval | Historical versions; prevent overlapping ambiguous active goals. Store input/formula provenance; formula parameter semantics remain subject to review. |
| DietRule | Rule type, food/ingredient/category reference, explicit/unknown state, source/time | User-owned; unknown is not equivalent to allow/safe. |
| Food | Source namespace + stable source ID, name/localized aliases, ingredients, tags, availability/licensing state | Shared licensed content; stable identifier and source provenance required. |
| NutrientObservation | Food/recipe ID, nutrient, numeric value, unit, basis, preparation, method, source version/date, quality | Versioned observations; don't overwrite source facts without history. |
| RecipeIngredient | Recipe ID, food ID, amount/unit/preparation, match status | Preserve raw ingredient string and mapped value separately; unresolved ingredients remain unknown. |
| RecipePortion | Recipe ID, servings/yield, portion grams/unit and method | Required for per-serving claims; absent portion data blocks strict nutrient-fit recommendation. |
| CustomFood | Owner, label, amount/basis, entered nutrients, source description, timestamps | Distinguish user-supplied from verified external source. |
| Meal | Owner, local date/time/timezone, occasion, timestamps | Date range indexes; no implicit local-date guessing. |
| MealDistribution | Owner, occasion, user-selected optional kcal budget, updated/effective time | Does not change daily goal; editable/deletable; aggregate values cannot exceed daily target; unallocated calories remain available; no universal slots/percentages inserted. |
| MealItem | Meal ID, food/custom-food ref, quantity/unit, nutrient snapshot and provenance reference | Quantity >0; parent and item owner must match; snapshot preserves historical calculation. |
| WorkoutSession | Owner, performed time/timezone, duration, notes, optional RPE | RPE scale definition/version; optional means unknown if absent. |
| WorkoutExercise | Session ID, exercise name/reference, muscles, order | Parent belongs to same account; controlled taxonomy may allow user text. |
| WorkoutSet | Exercise ID, set order, reps/load/unit/duration/drop flag | Positive reps; load nonnegative; validate values and child ownership. |
| RecoveryCheckin | Owner, time, self-report scales and scale version, optional note | Clearly subjective; no free-text diagnosis collection. |
| WeightLog | Owner, local date/time, weight/unit, created/updated time | P0; create/read/edit/delete; optional frequency; one latest value per local date with explicit replacement/edit semantics; never blocks app use; included in export/deletion; not a recommender feature by default. |
| RecommendationExposure | Owner, minimized nutrition-only context, purpose/status as applicable, timestamp, fallback flag, model version | User-linked; no workout/recovery attributes; first-party records excluded from shared-model training in Release 1. Personalization for the individual is a separate purpose. |
| RecommendationItem | Exposure, candidate, rank, score if safe, reason codes, eligibility evidence | Record eligible set/version; no exposure from hidden candidates. |
| Feedback | Owner, exposure/item, action, timestamp, applicable purpose/status | Explicit events only; no-click is unknown; real-user collection separately authorized; excluded from Release 1 shared/general-model training. |
| DatasetVersion | Provider/source, license evidence, source version/hash, allowed purposes, audit report | No model fit before rights status is approved. |
| ModelVersion | Artifact hash, code/feature schema, external dataset manifest, split/config, actual metrics/card, status | Immutable released version; support disable/rollback; metadata/non-personal lineage is separate from identifiable user records. |

## Ownership and deletion

All user-owned entities are reachable from a single authenticated account. Enforce same-owner links across child entities, not only child-row `user_id` filters. Export covers applicable accessible user records. Deletion objectives include profile, meals, weight, workouts, preferences, feedback, user-linked derived features and relevant queued processing; stale pipelines/re-imports must not restore deleted records. Preserve only demonstrably necessary and legitimately retainable data with documented purpose/access/retention. Backup expiry/deletion must match verified provider capability; do not promise immediate deletion. Keep non-personal model-version metadata separate from user identity. First-party user records are excluded from Release 1 shared-model training, so deletion does not imply shared-model retraining. Provider/legal periods and guarantees remain pending RG-04/RG-07 review.

**Approved first-release separation:** WorkoutSession, WorkoutExercise and WorkoutSet are persisted independently as P0 product records and remain accessible to authorized workout-history and user-data management services, including export/deletion. WeightLog is also P0 and user-managed, but excluded from recommender inputs by default. RecoveryCheckin is not collected as a first-release workflow. This is a service/ML boundary, not a prohibition on authorized account-level access: workout or recovery fields must not be attached to recommendation exposures, joined for recommendation feature engineering, exported to ML training jobs, or supplied to first-release inference/ranking. Future ML use requires the separate enablement and model-acceptance criteria in AC-46.

## Approved temporal and initial-market semantics (OD-01/18)

`Meal` retains `local_date`, event timezone and occasion; if timed, also UTC instant, resolved offset and original wall time where needed. Date-only meals have no instant. Daily totals group by saved local date. `WeightLog` is date-based, one current row/account/local date, explicit edit/replacement; cadence is optional, no access gate. `WorkoutSession` retains UTC instant/IANA event zone/offset only if actual time is known; date-only stays date-only. DST repeated times require explicit disambiguation; nonexistent times are invalid.

`GoalVersion` stores formula/version, input/provenance and effective date/time/timezone. Historical days use their then-effective target; absent target stays absent. New goals do not silently rewrite past calculations; corrections are explicit and auditable. Profile timezone changes affect future defaults/current display, not historical event facts.

India is the first intended market. Food/recipe locale, serving and provenance metadata describe actual rights-cleared source coverage. Metric is default. No completeness/compliance claim or personal-preference inference is modeled; additional countries require separate scope approval.
