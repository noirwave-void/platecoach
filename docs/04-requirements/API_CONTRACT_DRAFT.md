# API Contract Draft

**Status:** Technology-neutral, illustrative contract. No routes, HTTP framework, API gateway or auth provider are selected. Request/response examples use placeholders, not actual user data.

## Contract-wide rules

- All private routes require a verified session; derive `account_id` from its trusted identity claim. Reject client-selected owner IDs.
- JSON errors use a stable envelope: `{ "error": { "code": "VALIDATION_ERROR", "message": "...", "field_errors": {}, "request_id": "..." } }`.
- Use ISO-8601 instants with offset and explicit local date/timezone for daily workflows. Numeric measures include units and basis.
- Paginate lists; bound request/body size; validate server-side; use idempotency keys for retryable create/feedback operations.
- Errors: 400 invalid input, 401 missing/invalid session, 403 forbidden, 404 absent/other-owner resource (avoid leaking existence), 409 conflict/stale revision, 422 domain validation, 429 rate limit, 500 generic request ID. Never return stack trace/secrets.
- Mutations return canonical saved representation and revision/version. Sensitive fields are excluded from logs.

## Resource contracts

| Method / path | Purpose | Request/response essentials |
|---|---|---|
| `POST /v1/auth/signup` | Create 18+ account | Provider flow; require explicit adult eligibility attestation and notice acceptance. Proposed gate stores attestation status/time only, not DOB or identity documents; mechanism remains blocked for public registration pending RG-06 privacy/legal review. The identity provider owns credentials. |
| `POST /v1/auth/session`, `DELETE /v1/auth/session`, `POST /v1/auth/recovery` | Sign-in/out/recovery | Provider-managed secure session; do not return privileged DB credentials. |
| `GET /v1/me` | Restore minimal account/profile | Auth subject, session state, setup-complete flags; no other user's data. |
| `GET/PUT /v1/profile` | Read/update profile | Explicit units/timezone and necessary profile fields. |
| `GET/POST/PATCH/DELETE /v1/goals` | Effective goal history | Inputs, optional target status (`calculated` or `no_target`), reason/status where no target, formula version/effective date; calculations remain deterministic. Decline/no-target never blocks non-target-dependent logging/tracking. |
| `GET /v1/foods?query=&occasion=&cursor=` | Search permitted catalogue | Stable IDs, ingredient/allergen state, nutrition source/basis/quality, portion options, license/display eligibility. |
| `POST/GET/PATCH/DELETE /v1/custom-foods` | User-entered food | Source/basis/nutrients; clearly tagged user-provided; values and unit validation. |
| `POST/GET/PATCH/DELETE /v1/meals` | Dated meal records | Local date/timezone, occasion, line items (food ID or custom-food ID, quantity/unit); response includes saved nutrient snapshots/provenance and deterministic totals. |
| `GET /v1/nutrition/daily?date=&timezone=` | Daily totals | Target version, totals, remaining values, completeness flags and itemized source state. |
| `GET /v1/nutrition/history?from=&to=&timezone=` | Period summary | Paginated/day-grouped actual records; no unsupported interpolation for missing days. |
| `POST/GET/PATCH/DELETE /v1/workouts` | Authorized workout management | Create, retrieve, edit and delete the authenticated user's session history, including session time/duration, optional RPE, exercises, muscles and ordered sets; enforce owner scoping and atomic save semantics. These workout routes are separate from the food recommendation service. |
| — (no Release 1 route) | Recovery check-ins | Collection is deferred; any later API requires separate scope/owner review and must remain isolated from first-release food ranking. |
| `POST/GET/PATCH/DELETE /v1/weight-logs` | Required P0 weight history | Date/time, value and unit; allow edit/delete, explicit same-local-date replacement, no daily cadence or recent-entry gate; exclude from food ranking by default. |
| `GET/PUT/DELETE /v1/preferences/meal-distribution` | User meal allocation | Optional per-occasion kcal budgets; user-controlled/editable/deletable; aggregate cannot exceed daily calorie target; unallocated calories remain available; no universal meal schedule/distribution. |
| `POST /v1/recommendations/food` | Get next-meal ranking | Request context sample below; server derives user data and model. |
| `POST /v1/recommendations/{exposure_id}/feedback` | Approved feedback capability (collection separately gated) | Item ID + action enum + optional reason; only owner can act; idempotent; no-click is unknown. Real-user collection requires separate authorization/privacy review. Release 1 personal events are excluded from shared/general-model training. |
| `GET /v1/recommendations/history` | View own prior results | Paginated exposures, selected date/time, model version and feedback state. |
| `POST /v1/account/export` | Start export | Export accessible account records: profile, meals, weight history, workouts, preferences and other applicable personal records; returns request ID/status and securely delivered expiring link. |
| `DELETE /v1/account` | Start account deletion | Objectives cover profile, meals, weight, workouts, preferences, feedback, user-linked derived features and relevant queued processing; invalidate sessions and suppress stale jobs/re-imports. Preserve only demonstrably necessary and legitimately retainable data with purpose/access/retention documented. Return status and provider-verified backup expiry caveat; do not promise immediate backup deletion. |
| `GET/PUT /v1/preferences/privacy` | Optional analytics choice | Analytics status is separate and defaults off; record purpose/notice version and withdrawal state. Does not authorize research or shared-model training on first-party events. Analytics activation and real-user processing remain blocked pending RG-05 privacy/legal review. |
| `GET /v1/progress/summary?from=&to=&timezone=` | Personal summary | Aggregates only own saved data and marks missingness/date range. |

For `POST /v1/goals`, target calculation may use age in years (eligibility is separately 18+), height in cm, weight in kg, one of the two existing provisional Mifflin–St Jeor variants, a supported activity factor (1.2, 1.375, 1.55, 1.725, 1.9) and goal (`loss`, `maintenance`, `gain`). Current equations are `10*kg + 6.25*cm - 5*age + 5` or the same expression with `-161`; TDEE is BMR × factor, loss is TDEE − 500 kcal, gain is TDEE + 300 kcal, maintenance is TDEE, and macros are 30%/40%/30% divided by 4/4/9 kcal per gram. Do not round intermediates. These are not clinically precise targets. The user may decline/no-target; unsupported, incomplete or unsuitable inputs return no target and do not block food logging/applicable tracking. Do not infer physiological inputs or map gender identity to constants. Production goal-target calculation is blocked pending RG-02 qualified nutrition review and owner acceptance; see `RELEASE_GATE_REGISTER.md`.

## Recommendation request example

```json
{
  "meal_occasion": "dinner",
  "local_date": "YYYY-MM-DD",
  "timezone": "Area/Location",
  "portion_preference": "light",
  "exclude_food_ids": [],
  "request_idempotency_key": "client-generated-opaque-value"
}
```

The food recommendation service reads only allow-listed nutrition context. If no valid target exists, it must not invent a calorie budget; it may return only otherwise-supported non-target-dependent results or a transparent no-target/fallback state. First-party preferences/history may support the individual's own recommendations within approved scope and applicable privacy/consent requirements; first-party events/records are excluded from Release 1 shared/general-model training. Workout/recovery data are never queried/passed to first-release ranking. Analytics is optional/off by default; research remains separate. Workout and weight services retain their authorized data operations. Account export/deletion manages applicable account records, feedback, user-linked features and relevant queued work, suppresses stale reprocessing/re-imports, separates non-personal model lineage from user identity, and reports only provider-verified backup behavior.

## Recommendation response example

```json
{
  "exposure_id": "opaque-id",
  "generated_at": "ISO-8601 timestamp",
  "personalization_state": "personalized | preference_based | cold_start | fallback | unavailable",
  "model_version": "version-or-null",
  "items": [
    {
      "food_id": "licensed-catalogue-id",
      "rank": 1,
      "portion": {"amount": 1, "unit": "serving", "basis": "catalogue serving"},
      "nutrition": {"calories_kcal": null, "protein_g": null, "carbohydrate_g": null, "fat_g": null},
      "provenance": {"source": "source-id", "version": "version", "quality": "verified | estimated | incomplete"},
      "reason_codes": ["PREFERENCE_MATCH", "BUDGET_FIT"],
      "warnings": []
    }
  ],
  "fallback_reason": null
}
```

Values above are schema placeholders, not sample metrics or a promise of catalog contents. `items` may be empty; if so, include an explanatory reason and never silently relax hard constraints.

## Backend and model boundaries

CRUD services validate ownership and domain rules. Deterministic nutrition code computes targets and portion totals. The recommendation orchestrator derives nutrition-only context, retrieves eligible candidates, applies hard filters and nutrition/meal-slot rules, calls a pinned ML ranker with a versioned allow-listed nutrition feature schema, constructs reason/provenance output and records exposure. Authorized workout services retain create/retrieve/edit/history/delete access; account export and deletion cover applicable workout records. These services are separate from the food recommendation path, which must not query workout/recovery records or accept workout/recovery request fields. Workout/recovery fields are excluded from first-release feature exports and model inference. Recovery check-in routes are deferred. Offline training/publishing is not exposed through user routes. Model registry/admin actions require separate privileged access and audit. The API rejects unsupported `workout_context` and `recovery_context` fields rather than silently using them.

## Approved event-time and India-first contract semantics (OD-01/18)

Timed records distinguish `occurred_at_utc` (UTC instant), `event_timezone` (IANA identifier), `resolved_offset`, and original local wall time when needed to disambiguate/audit. Invalid zones and nonexistent DST wall times are rejected; repeated times require explicit offset/occurrence; do not silently shift. Date-only values use `local_date` and applicable timezone context with no UTC instant.

Meal writes/reads preserve entered `local_date` and event timezone. Daily nutrition groups records by saved `local_date`; changing profile timezone does not rewrite historical meal dates. Any alternate-zone view is explicit and does not change event facts. Weight uses selected local date/context and one current entry per date with explicit edit/replacement. Workout stores actual performed time only when known; otherwise date-only. Goal versions retain formula/version, inputs/provenance, effective date/time and timezone; daily comparisons use the version effective on saved local date; no-target remains no-target; retroactive correction is explicit/auditable.

India is the initial intended market: metric default; surface India-relevant food/recipe/serving content only when rights and actual source coverage allow. Do not imply exhaustive coverage or infer individual preference. Other markets are not implicitly enabled. No provider/database is selected. See AC-52–AC-60.
