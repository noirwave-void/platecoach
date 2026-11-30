# Technology-Neutral Database Schema Proposal

**Status:** Conceptual relational proposal only. No SQL/migration was created or approved.

## Tables and proposed keys

| Table / aggregate | Proposed key and important fields | Integrity/security constraints |
|---|---|---|
| `account_profile` | `account_id` (auth subject); unit/timezone/locale, minimum profile fields, timestamps | One profile/account; private owner access. Do not duplicate authentication secrets. |
| `goal_version` | `goal_id`; account, goal type, inputs, outputs, formula version/provenance, effective start/end, effective timezone | Account-owned, versioned/effective-dated; historical comparison binds to then-effective target; explicit auditable corrections only. |
| `diet_rule` | `rule_id`; account, rule kind, food/ingredient/category, state, source, timestamps | Account-owned; explicit/unknown distinct. Index owner and rule target. |
| `food_item` | `food_id`; source namespace/id, display name, locale aliases, ingredient references, tags, license/use status | Unique source ID; only approved use state exposed in catalogue/search. |
| `recipe` | `recipe_id`; source ID, name/locales, directions/content rights state, serving/yield, meal tags | Separate recipe content rights from nutrient/data rights; avoid unlicensed redisplay. |
| `recipe_ingredient` | `recipe_id`, position, raw text, mapped `food_id` nullable, quantity/unit/preparation, match confidence | Composite recipe key; unresolved ingredient is retained as unresolved, not guessed. |
| `nutrient_observation` | `observation_id`; food/recipe ID, nutrient, value/unit/basis, preparation, source/version/date, method, quality | Numeric nonnegative/defined exception; immutable versioned source facts; index entity/version. |
| `portion_definition` | `portion_id`; food/recipe, amount/unit, grams or conversion rule, yield source | Conversion provenance required; unknown conversion blocks strict macro fit. |
| `custom_food` | `custom_food_id`; account, name, label/source, nutrient values, basis/units, timestamps | User-supplied data distinct from external catalog; parent owner constraint. |
| `meal` | `meal_id`; account, saved `local_date`, optional UTC instant, IANA event timezone, resolved offset/original wall time when needed, occasion | Index `(account_id, local_date)`; date-only has no fabricated instant; aggregate by saved local date; profile timezone changes do not shift historical facts. |
| `meal_item` | `meal_item_id`; meal ID, food/custom-food ID, quantity/unit, saved nutrient snapshot/source, position | Parent/item owner consistency; positive quantity; preserve record used at logging time. |
| `workout_session` | `session_id`; account, optional performed UTC instant and IANA event timezone/offset when known, or date-only value, duration, optional RPE/notes | Owner/date index; never invent time; named scale version for RPE. |
| `workout_exercise` | `exercise_id`; session, position, name/reference, muscle groups | Composite parent ownership constraint. |
| `workout_set` | `set_id`; exercise, position, reps, load/unit, optional duration/drop flag | Positive reps, nonnegative load, parent ownership enforced. |
| `recovery_checkin` | `checkin_id`; account/time, sleep/soreness/fatigue scale values, scale version | Explicitly subjective; optional and deletable. |
| `weight_log` | `weight_id`; account, selected local date/timezone context, value/unit | Positive value; one current entry/account/local date; explicit edit/replacement; optional cadence/no recency gate. |
| `recommendation_exposure` | `exposure_id`; account, time, minimal context/version, fallback, `model_version_id` | Owner-scoped; retention policy; no unnecessary raw profile copy. |
| `recommendation_item` | exposure, candidate ID, rank, score, reason codes, eligibility/provenance refs | Composite key by exposure/rank/item; records exactly what was shown. |
| `recommendation_feedback` | `feedback_id`; account, exposure/item, action/reason, event time/idempotency key | Owner matches exposure; duplicate event prevention; explicit events only. |
| `dataset_version` | `dataset_version_id`; source/terms reference, allowed purposes, version/hash, audit report | No personal records; license state must be approved before model use. |
| `model_version` | `model_version_id`; artifact/schema hashes, dataset reference, split/config, actual metrics/card, lifecycle state | Immutable; only approved deployed versions serve; rollback/status audit. |
| `user_consent` | `consent_id`; account, purpose, notice version, choice/time | Purpose-specific; revocation behavior linked to processing/training/export. |

## Common constraints and indexes

- Every user-owned root row refers to an authenticated account; ownership is enforced in API and database policy layer.
- For child rows, use composite parent keys containing account ownership or equivalent validated constraints so a row cannot reference another user's parent even if it carries the current user's ID.
- Model/catalogue tables use source IDs and versioned provenance, not user IDs, except for explicitly user-owned custom foods.
- Suggested indexes: meals by account/date; workouts by account/time; check-ins and weight by account/time; child rows by parent/order; recommendations by account/time and model version; feedback by exposure/item; catalogue search by approved locale/name/tags. Exact indexes follow provider query plans.
- Define data lifecycle, deletion cascade, backup-retention policy, soft-delete vs hard-delete semantics and audit retention before production schema.
- Use schema migrations only after G6 provider/architecture decision; current untracked migration is not assumed valid.

## Approved temporal and market constraints

For timed rows store UTC instant plus IANA event zone/resolved offset; preserve local wall time when needed for DST disambiguation/audit. Date-only rows use a date value, never synthetic midnight. Repeated DST times require explicit occurrence/offset; nonexistent times are rejected. Account timezone sets future defaults/current display, not historical `local_date`. Goal versions carry effective date/time/timezone and formula/input provenance. India-first catalogue coverage is bounded to actual rights-cleared sources; metric is default. Conceptual only; no provider or physical schema selected.
