# User Journeys and Workflows

**Status:** Draft, not validated with participants. Candidate user segments remain hypotheses in `docs/01-ideation/USER_RESEARCH_PLAN.md`.

## UJ-01 — Registration and profile setup

1. User opens sign-up; 18+ eligibility and privacy/purpose notices are shown before data collection. Any proposed low-data eligibility gate remains subject to privacy/legal review before real-user release.
2. User creates credentials, verifies account if required, and sees field-level validation without stack traces.
3. App restores/establishes session and loads only that account's records; loading and failure states are clear.
4. User enters minimum profile fields, units, goals/preferences as a staged opt-in; unnecessary fields can be skipped.
5. User can log out, recover password and later delete/export the account.

**Acceptance:** AC-01–03, AC-24. Do not imply a confirmed account exists until the identity provider confirms it.

## UJ-02 — Goal configuration

1. User chooses a goal, activity context and available profile inputs, then may select either of the two existing formula variants provisionally or decline/no-target.
2. App validates age eligibility and positive/unit-consistent measurements; it does not infer physiological inputs or map gender identity to a formula constant.
3. If supported inputs are complete and the user selects a provisional variant, deterministic software logic returns the estimate and its inputs/units/formula version. It is not clinically precise. If declined, incomplete, unsupported or unsuitable, no calorie target is produced.
4. User may still food-log and use other non-target-dependent tracking without a target. Changing supported inputs recalculates and records effective target history/version.
5. User can optionally configure, edit, clear or decline calorie allocations by meal occasion; no universal meal clock/distribution or unreviewed numeric meal-size safety guardrail is imposed.

**Acceptance:** AC-04, AC-47. Calculation is deterministic, not ML; formula suitability review remains pending under RG-02.

## UJ-03 — Food discovery and meal logging

1. User searches by food/recipe name, ingredient or available tags and sees source/verification status.
2. User checks allergen/ingredient uncertainty, nutrition source, serving basis and available portion units.
3. User selects meal occasion (breakfast/lunch/dinner/snack/other), local date/time and quantity.
4. App calculates scaled nutrients from the source basis; user can edit, remove, save, later correct or create a custom food.
5. If no trustworthy record/portion is available, app explains limitation and does not invent nutrients.

**Acceptance:** AC-05–10.

## UJ-04 — Nutrition and progress review

1. User chooses today or historical date range in an explicit timezone.
2. App aggregates saved meal line items into calories/macros. It compares against an effective target only if one exists; without a target it shows actual intake and marks target/remaining amounts unavailable rather than inventing them.
3. User reviews source caveats, edits/deletes entries and sees recalculated totals. Numeric meal-size safety guardrails remain unavailable until RG-01 qualified nutrition review and owner approval.
4. Dashboard also summarizes workout and weight progress; no weight entry is required to view it or use other workflows.

**Acceptance:** AC-10–11, AC-23, AC-50.

## UJ-05 — Workout and training logging

1. User creates a dated session and optionally records duration, RPE and notes.
2. User adds ordered exercises, muscle groups and sets with reps/load/unit; adds more exercises/sets as needed.
3. App rejects invalid values and refuses to save an empty/incomplete session; user can correct entries.
4. User views history and transparent summaries based only on recorded values.

**Acceptance:** AC-12–13, AC-22.

## UJ-06 — Self-reported soreness and fatigue

1. In a subsequent release, user may report soreness, fatigue and/or sleep using clearly defined scales/units; this collection is deferred and is not a first-release workflow.
2. App labels them self-reported, permits skip/edit/delete and does not imply sensor validation.
3. If a future rule-based prompt is available, it identifies its input/rule and uncertainty.

**Acceptance:** AC-14, AC-26.

## UJ-07 — Contextual food recommendation

1. User requests next-meal candidates and selects meal occasion; app uses the user's optional calorie allocation for that occasion and local date/time without imposing a universal meal schedule.
2. Service derives only allow-listed nutrition context. No valid target means no invented calorie budget; non-target-dependent food logging remains available. Workout/recovery/weight data are not queried or passed to first-release ranking. First-party events/personal records never enter Release 1 shared-model training; individual personalization is a distinct use subject to approved scope and applicable privacy/consent requirements.
3. It generates candidates from a rights-cleared catalogue; hard filters remove known contraindicated/unsupported candidates and exclude unknown safety/nutrition evidence from safe ranking.
4. A trained model ranks eligible candidates. Deterministic nutrition/context handling uses only supported target/allocation context; unreviewed numeric meal-size guardrails are not applied or described as clinically validated.
5. New users receive preference-based/content-matched or transparent cold-start results; users receive trained model-personalized ranking only after meeting a threshold validated on development data and locked before final-test evaluation. Results explain their state and never imply learned personalization when the threshold is not met.

**Meal occasion requirement:** user-owner input expects lunch suggestions may be more substantial, snacks comparatively smaller, and dinner comparatively lighter; avoid a very heavy dinner. Exact portion/energy bands, time-of-day overrides, cultural variations and user controls are not inferred from OD-01/04/18; numeric safety bands and related advice remain gated by RG-01 pending qualified nutrition review and owner acceptance. Do not guess from model outputs.

**Acceptance:** AC-15–18, AC-21, AC-25, AC-45.

## UJ-08 — Recommendation explanation and feedback

1. User opens a result reason; app explains observable factors (preference, remaining budget, meal slot, source data) and uncertainty without unsupported health claims.
2. User can like/save, dismiss, report/correct or select an alternative where the feedback capability is enabled under separately approved data-collection/privacy controls.
3. Feedback attaches to the shown model version/exposure; missing feedback remains unknown, not negative preference. Release 1 feedback/personal records are excluded from shared-model training; analytics is optional/off by default and research is separate.

**Acceptance:** AC-19–20, AC-30.

## UJ-09 — Training/recovery guidance

1. Training/recovery coaching and recovery check-in collection are deferred; workout logging remains available as a separate P0 workflow.
2. Any later prompts must identify their evidence/rules and avoid claims of trained recovery or physiological measurement unless separately validated and approved.
3. If a later capability encounters missing/contradictory data or a medical/injury issue, it states its limitation and provides only qualified-reviewed escalation language.

**Acceptance:** AC-14, AC-22, AC-26, AC-45–46. Trained recovery model and training-aware food ranking are deferred.

## UJ-10 — Progress review and account history

1. User reviews date-filtered meals, goals, training, weight and recommendation history; weight logging is optional in frequency and no recent entry is required.
2. User corrects or deletes owned records and derived totals update.
3. User exports accessible account data or requests deletion; objectives include personal records, user-linked derived features and queued processing, and stale reprocessing is suppressed. App reports request status and only provider-verified backup expiry behavior; it does not promise immediate backup deletion.

**Acceptance:** AC-23–24, AC-27, AC-50.

## Approved India-first and date/time behavior

In UJ-02/UJ-03, use metric units by default and prioritize India-relevant catalogue content only when rights and actual source coverage support it. Do not infer individual diet/language/religion/region or claim exhaustive coverage; additional markets require separate scope approval. In UJ-03/UJ-04/UJ-05/UJ-10, preserve local-date/event-zone facts consistently: meals aggregate by saved local date; profile timezone changes affect future defaults/current display only; date-only records stay date-only; DST follows AC-55; historical targets are versioned and historical edits explicit/auditable (AC-53–AC-59).
