# Supabase Schema Foundation (Local Draft)

**Status:** Proposed local migration chain; not applied or runtime-validated. The hosted project that appears to be the intended Dev project is paused, so its migration history/schema remain unknown. Do not treat this draft as a safe-to-push chain until that project and its remote state are identified and reconciled.

## Entity diagram

```mermaid
erDiagram
  AUTH_USERS ||--|| PROFILES : owns
  PROFILES ||--o{ USER_FOOD_PREFERENCES : configures
  PROFILES ||--o{ USER_FOOD : creates
  PROFILES ||--o{ USER_GOAL_VERSIONS : versions
  USER_GOAL_VERSIONS ||--|| GOAL_CALCULATION_INPUTS : records
  PROFILES ||--o{ MEALS : logs
  MEALS ||--o{ MEAL_ITEMS : contains
  USER_FOOD ||--o{ MEAL_ITEMS : custom_source
  CATALOG_FOODS ||--o{ MEAL_ITEMS : catalogue_source
  PROFILES ||--o{ WEIGHT_LOGS : tracks
  PROFILES ||--o{ WORKOUT_SESSIONS : logs
  WORKOUT_SESSIONS ||--o{ WORKOUT_EXERCISES : contains
  WORKOUT_EXERCISES ||--o{ WORKOUT_SETS : contains
  FOOD_CATALOG_SOURCES ||--o{ FOOD_CATALOG_VERSIONS : versions
  FOOD_CATALOG_VERSIONS ||--o{ CATALOG_FOODS : contains
  CATALOG_FOODS ||--o{ CATALOG_FOOD_NUTRIENTS : observes
  CATALOG_FOODS ||--o{ CATALOG_FOOD_PORTIONS : portions
  FOOD_CATALOG_VERSIONS ||--o{ CATALOG_RECIPES : contains
  CATALOG_RECIPES ||--o{ CATALOG_RECIPE_INGREDIENTS : contains
  CATALOG_FOODS ||--o{ CATALOG_RECIPE_INGREDIENTS : ingredient
  PROFILES ||--o{ RECOMMENDATION_IMPRESSIONS : receives
  RECOMMENDATION_IMPRESSIONS ||--o{ RECOMMENDATION_CANDIDATES : ranks
  CATALOG_FOODS ||--o{ RECOMMENDATION_CANDIDATES : food_candidate
  CATALOG_RECIPES ||--o{ RECOMMENDATION_CANDIDATES : recipe_candidate
  RECOMMENDATION_CANDIDATES ||--o{ RECOMMENDATION_FEEDBACK : explicit_action
```

The exact key/ownership and policy definitions live in the migration chain:

- `supabase/migrations/202611050001_phase2_schema.sql` — existing Phase 2 profile, custom-food, meal, weight and workout tables; preserved unchanged.
- `supabase/migrations/202611220001_food_catalog.sql` — existing source/version/catalogue and recipe tables; preserved unchanged.
- `supabase/migrations/202611270001_secure_database_foundation.sql` — existing local forward-only corrective draft for 18+ eligibility attestation, effective-dated goals, normalized meal items, event time semantics, source-approval policy predicates and least-privilege roles.
- `supabase/migrations/202611270002_recommendation_events_and_preferences.sql` — additive local draft for user preferences, served recommendation slates, candidate positions and explicit feedback.

## Domain and ownership rules

- **Profile / eligibility:** a profile is only valid with age at least 18 and a versioned self-attestation timestamp. No date of birth is stored. Eligibility is derived from these constrained profile facts instead of a second mutable status field. An ineligible person must not receive a profile or nutrition/workout records.
- **Goals:** `user_goal_versions` is append-only target history with a UTC effective instant, IANA zone and matching effective local date. Sensitive formula inputs are separate in `goal_calculation_inputs` and not granted to the recommender.
- **Food catalogue:** source rights, immutable source version/checksum, foods, repeated nutrient observations, portions, recipes and ingredients are separate rows. Only records from approved sources and published versions are readable. The migration seeds no food data.
- **Meals:** `meals.local_meal_date` is the user's selected local calendar date and is not rebucketed after a timezone change. Optional event timestamps use PostgreSQL `timestamptz` (UTC instant) with the recorded IANA timezone and offset. `meal_items` are normalized; item nutrient snapshots are server-calculated. The legacy JSON column remains preserved but is non-authoritative.
- **Workout:** sessions, exercises and sets remain available to authorized workout services. Child foreign keys include `user_id` with the parent ID, preventing cross-owner attachment. None of these tables are granted to the first-release recommendation runtime.
- **Recommendation events:** the top-level impression stores a served slate's request key, local date, timezone, occasion, catalogue manifest version, feature schema version, ranking mode and optional model version. Candidate rows preserve rank position and the candidate's source catalogue version. Feedback is a distinct explicit action tied to one candidate. A missing action, not-clicked candidate, or unselected position is never converted to a negative label.
- **Deletion/export:** user-owned goals, preferences, meals, items, weight, workouts and recommendation events have owner keys and profile/auth deletion cascades. Export/deletion service workflows and provider backup behavior remain separately unverified release requirements.

## Authoritative service boundaries

| Data/calculation | Authority |
|---|---|
| Goal formulas, target creation and effective-dated snapshots | Python domain package through FastAPI; PostgreSQL persists immutable values and formula inputs/version. |
| Food nutrients, serving basis, provenance and recipe ingredient links | Canonical Supabase PostgreSQL catalogue. The real ingestion/normalization/validation/quarantine/versioning/promotion pipeline remains a distinct deliverable. |
| Meal item portion scaling and nutrient snapshots | FastAPI deterministic nutrition service using validated catalog/user-food data; database writes are restricted to the service role and protected by constraints/RLS. No authoritative meal-write endpoint exists yet. |
| Weight/workout CRUD and history | Authorized application services under user RLS; separate from recommendation permissions. |
| Recommendation eligibility and nutrient-fit constraints | Deterministic Python service before the ML ranker. The ranker can only reorder eligible candidates; it cannot override exclusions, invent nutrient data or recompute canonical intake. |
| Learned rank score | A later pinned and evaluated external-data-trained model. No algorithm, dataset sufficiency or trained artifact is approved/claimed. |

## Hosted assessment boundary

On 2026-11-27, the Supabase organization dashboard showed two PlateCoach-named projects. The lowercase `platecoach` project showed a `main PRODUCTION` branch, an empty migration view, and **0 tables in the `public` schema**; it was not treated as Dev. The title-case `PlateCoach` project was paused and its database controls were disabled, so its schema and migration history could not be inspected. The project list did not label either entry “Dev.” No resume/start action, SQL, CLI migration command, or database mutation was performed. Resolve which project is the Dev target and have its owner enable it before read-only schema inspection.

