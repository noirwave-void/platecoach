# M0 Nutrition Recommendation Data Allowlist

**Release boundary:** nutrition-only. This allowlist applies to recommendation request parsing, server context query, feature engineering, training, inference and ranking. It is not permission to train on first-party user events. No dataset/model is selected.

## Allowed request controls

- Authenticated request date (local_date) and IANA timezone (time_zone).
- Meal occasion label: breakfast, lunch, dinner or snack.
- Optional user-entered dietary preference/portion controls, subject to validated product rules.
- Identity is a trusted server-derived value from verified JWT sub, used only for user-scoped database filtering and never accepted from request body/query.

## Allowed recommendation context, only when source and purpose are approved

- Effective calorie and macronutrient targets (not raw weight or profile measurements).
- Saved food/meal nutrient totals for the selected local date, counted once.
- Explicit dietary restrictions and allergen exclusions required as hard filters.
- User-controlled food preferences and permitted nutrition recommendation feedback.
- Rights-cleared candidate food/recipe nutrients, ingredients, meal-occasion labels and provenance/quality metadata.
- Model/version and non-personal operational outcome metadata.

## Explicitly prohibited

- Weight records, raw body measurements, workout sessions, exercise/set data, training load, intensity, perceived exertion, fatigue, soreness, sleep or recovery measures.
- Recovery check-ins (collection itself is deferred).
- Any join, query, view, RPC, feature, training row, inference payload, ranking input or fallback rule using prohibited values.
- First-party personal events or records for Release 1 shared/general model training or fine-tuning.
- Client-supplied user_id as an authority, targets/remaining budget as canonical facts, unverified food nutrient values, or model-generated nutrition values.

## Enforcement points

1. Request schema uses strict unknown-field rejection; workout/weight/recovery fields are not declared.
2. FastAPI derives subject from a verified JWT; target and meal context are server-derived, not client-supplied.
3. Recommender role has no access to protected workout/weight/recovery objects. RLS remains enabled for nutrition data.
4. Database audit rejects indirect function/RPC/view paths and ownership/role escalation; denied-query tests attempt actual direct reads.
5. ML schemas and feature allowlist are versioned separately; split/rights/model evaluation are later M3 tasks.
6. CI must scan recommendation modules/contracts for prohibited feature names and run database security tests whenever migrations change.

## No-result state

No target, no approved rights-cleared catalog, unavailable model, or no eligible candidates must produce an explicit unavailable/no-result state. No deterministic demo ranking may be represented as a trained recommendation.

## Current M0 verification

The TypeScript API contract and FastAPI request model are additive scaffolding. No recommendation queries, feature pipeline, dataset, or trained model exist in this M0 change. PostgreSQL role/catalog and denied-query verification did not execute because local PostgreSQL tooling and the runtime role/schema are absent. This gate remains open.
