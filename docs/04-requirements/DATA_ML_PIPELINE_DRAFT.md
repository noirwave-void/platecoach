# Data Ingestion, ML Training and Inference Pipeline Draft

**Status:** Design-level workflow only. No ingestion, training, model artifact, labels or evaluation result currently exists in this checkout.

## Development data and Release 1 user-event boundary

Development/testing starts with synthetic data and appropriately licensed external datasets. No real-user production data collection or public deployment is authorized until applicable RG-01–RG-07 gates pass and separate owner authorization exists; see `RELEASE_GATE_REGISTER.md`. Release 1 shared/general-model training/fine-tuning excludes all first-party PlateCoach user events and personal records. Individual recommendation personalization is distinct and may use eligible preferences/history only within approved product scope and applicable privacy/consent requirements. Analytics is optional/off by default; research remains separately authorized. Do not silently repurpose individual personalization context.

## Food-catalogue ingestion into Supabase PostgreSQL

This is a distinct post-M0 implementation deliverable (planned under M2), not an authorization to acquire data, provision Supabase or start M1/M2. The selected application platform has one canonical catalogue in Supabase PostgreSQL; do not introduce another durable application database.

1. Require a separately approved source and intended-use rights for storage, transformation, display, serving and any other relevant purpose before acquisition. Record the source, terms/license evidence, permitted purposes, retrieval date/version, attribution, steward and review decision.
2. Stage a pinned immutable raw source snapshot in access-controlled, non-public staging with a manifest and cryptographic checksum. Staging is pipeline input, not a second application catalogue. Never commit datasets, credentials or secrets to Git.
3. Validate file/schema/encoding, source identifiers, uniqueness and duplicates, missingness, locale/units, nutrient basis, preparation state, serving/portion conversions, recipe yield, image rights and field-level provenance. Preserve raw values and provenance; do not infer unknown units or fabricate values.
4. Produce a machine-readable validation report with accepted, rejected and quarantined counts and reasons, plus a human review record for rights, ambiguous units, conversions and safety-sensitive fields. Unknown or invalid values remain unknown or excluded from eligible use.
5. Normalize in versioned, reproducible transformations. Assign source/catalogue version and field-level provenance. Make promotion idempotent and transactional; require reviewed rights-cleared status and passing validation before records become eligible in the canonical Supabase PostgreSQL catalogue. Keep rollback/version history and promotion audit evidence.
6. Use Supabase Storage only for food images or other assets when needed and permitted; store asset source, rights, hash and catalogue linkage in PostgreSQL. No asset is assumed licensed by association with a nutrition record.
7. Synthetic/dummy catalogue rows are allowed only in isolated development/testing, clearly marked and segregated. Enforce a promotion guard that rejects them; never populate the production catalogue with synthetic or dummy records.

## Offline ML ingestion and preparation

1. Register source, original terms/license evidence, allowed uses, retrieval date/version, attribution and data steward. Hard-stop if training, evaluation, display or serving rights are unclear.
2. Download/API-ingest a pinned immutable raw snapshot into access-controlled staging only after rights approval. Record URI/source manifest/hash; do not commit datasets or secrets to Git. This is the separate ML training-data flow and must not be confused with promoting application catalogue records.
3. Validate schema/required columns, encoding, identifiers, timestamp/timezone semantics, duplicates, missingness, nutrition units, per-serving/portion data and content rights. Produce audit report without changing raw source.
4. Normalize user/item IDs, units, names/ingredients and event meaning in versioned transforms. Preserve raw value and provenance. Separate training features from user-facing content/recipes; unresolved records remain excluded/unknown.
5. Create approved train/validation/test splits by time and user. Derive vocabulary, normalization, popularity and learned features only from training data. Hash split manifests and assert no temporal leakage.
6. Fit simple candidate rankers and baselines from actual observations; record seeds/config/dependencies, compute HR@10/Recall@10/NDCG@10, uncertainty, coverage, cold/warm cohorts, diversity and constraint/data coverage. Store actual output table/report; no fabricated labels.
7. Owner reviews external-source rights, quality, baseline, model card and release threshold before model version moves to deployable state. Do not include first-party personal events in Release 1 shared-model training.

## Online recommendation flow

1. Authenticate request and derive account identity from trusted session.
2. Validate meal occasion, local date/timezone, permitted individual-personalization context/purpose, request size and whether a valid calorie target exists. A decline/no-target state must not block non-target-dependent food logging/tracking or lead to an invented budget.
3. For first-release food recommendation, fetch only necessary current profile/goals, food rules, meals/intake, explicit food preferences and permitted nutrition-related interaction/feedback records. That path must not query or join workout or recovery tables. Authorized workout application services and user-data export/deletion services may query workout records for their respective purposes, but those reads must not flow into recommendation feature engineering or model jobs.
4. Generate candidates from approved content catalog and optional collaborative retrieval.
5. Apply hard restrictions and minimum nutrient/portion-quality filters; retain reasoned exclusion counts, not sensitive payload logs.
6. Compute deterministic nutrient portions and context suitability only from supported target/context. User allocation is configurable/declinable; do not apply unreviewed numeric meal-size guardrails or describe it as clinically validated. If safe suitability cannot be established, withhold the affected recommendation.
7. Call the pinned model to score eligible candidates; model outage, no candidates or cold start returns honest fallback/empty state.
8. Attach source/portion uncertainty, explanation reason codes, model version and personalization state; any real-user event persistence requires separate authorization and approved purpose/privacy controls. First-party records are excluded from shared-model training.
9. Emit redacted latency/error/coverage/fallback metrics; never include profile/nutrition raw payload in ordinary logs.

## Model service interface (technology-neutral)

**Request:** authenticated subject reference (server-side, not client-selected), nutrition-only context feature schema version, candidate IDs/features already deemed eligible, explicit model version/rollout selection, correlation ID. The schema is an allow-list and must reject workout, exercise, set, RPE/intensity, soreness, fatigue, sleep, recovery or derived training/recovery fields. This inference restriction does not remove authorized workout CRUD or account export/deletion access elsewhere in the product.

**Response:** model version, ranked candidate IDs, scores/ranks, supported reason metadata, warnings/fallback status, artifact/schema hash, timing. Model service has no authority to add candidates, relax restrictions, mutate profile or return another user's data. It must reject incompatible feature schema/model version and expose health/readiness for monitoring.

## Retraining, monitoring and rollback

Monitor quality/coverage/fallback rate, latency/errors, catalog/nutrient freshness and drift from approved external reference data; any real-user analytics is off by default and requires its own consent. Retrain only after a documented review trigger such as an approved new external dataset or quality drift. Do not use first-party PlateCoach events/personal records for Release 1 shared-model training. Validate against frozen test/safety suite; compare with active version and baselines; owner approves promotion. Keep prior immutable model and one-step disable/rollback. No P0 online learning or autonomous retraining.

## Deferred training-aware intelligence gate

No workout/recovery data may be introduced into food ranking until suitable training/recommendation data exists; data-use rights, applicable consent/privacy/governance and technical/product feasibility are reviewed; features and labels are defensible; leakage-safe evaluation is designed; the candidate measurably improves on the nutrition-only baseline; and a separate explicit model acceptance review approves the change. Data capture for workout tracking does not constitute permission for ML training.

