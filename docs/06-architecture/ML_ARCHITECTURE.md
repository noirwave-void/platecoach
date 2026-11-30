# PlateCoach — Nutrition Recommender ML Architecture

**Release boundary:** a genuinely trained/evaluated food recommender is P0 for the first usable release. First-party PlateCoach events/personal records are excluded from Release 1 shared/general-model training or fine-tuning. Workout/recovery data are excluded from the entire first-release recommendation path. No dataset, model, labels, evaluation result or metric currently exists in this checkout. Data rights are a hard dependency, not a reason to fabricate samples.

## Flow

```mermaid
flowchart LR
  SRC[Rights-cleared external source] --> MAN[Source/license manifest + immutable checksum]
  MAN --> RAW[Restricted raw snapshot]
  RAW --> VAL[Schema, rights, quality and India coverage audit]
  VAL --> CLEAN[Deterministic normalization + provenance]
  CLEAN --> FEAT[Versioned nutrition-only features]
  FEAT --> SPLIT[Leakage-safe train / validation / locked test]
  SPLIT --> BASE[Random, popularity and simple non-ML baselines]
  SPLIT --> TRAIN[Train candidate model]
  TRAIN --> EVAL[Metrics, uncertainty, coverage, cold-start and safety]
  BASE --> EVAL
  EVAL --> REVIEW[Owner acceptance before test results are opened/promoted]
  REVIEW --> REG[Immutable artifact + manifest/version]
  REG --> API[FastAPI CPU inference]
  API --> FILTER[User-specific hard filters + nutrition context]
  FILTER --> RESULT[ranked eligible meals, reason and provenance]
  PERSONAL[Permitted current user's preferences/history] --> FILTER
  WORK[Workout/recovery store] -. forbidden .-> FEAT
  WORK -. forbidden .-> API
```

## 1. Data ingestion and rights control

No model build begins until a source decision records original owner/license/access and permitted uses independently for downloading, processing, training, model/artifact distribution, inference, content display, caching and deletion of derived records. Public access does not prove commercial/training rights. Keep source versions immutable, with source URL, acquisition/review date, license text/hash, allowed-use decision, schema snapshot, checksum and raw-file custody. Do not add restricted raw files to public Git. Stop if interaction semantics, nutrition provenance, or output/model use rights are unclear.

Initial data pipeline uses rights-cleared **external** records only: validate columns/IDs/timestamps, label meaning, duplicates, missingness, nutritional unit/serving, recipe linkage, geographic/locale coverage, temporal ranges, user/recipe eligibility and license-specific constraints. Keep rejected rows/reasons and transformation lineage reproducible. Store data versions and manifests independent of user identity.

### Data dependency status

The repository assessment reports no Food.com files or selected rights-cleared alternative in this checkout. The Food.com dataset is not mandatory. Candidate selection remains open; rights and India-relevance must be reviewed from original source terms and actual schemas. No metrics or row counts are claimed here.

## 2. Feature boundary

The permitted shared-model training features come only from the cleared external dataset and approved non-personal catalogue/nutrition data. Candidate feature families to evaluate after data audit include known preference/interaction signals, food/recipe category/ingredient text represented with basic NLP (e.g. TF-IDF if justified), recipe nutrient values/basis/portion, and objective fit to a user's explicit nutrition targets/preferences at serving time. Feature definitions depend on fields and valid labels actually available.

The serving request uses a strict allowlist: effective nutrition target state/version, logged food totals for saved local date, explicit eligible food exclusions/allergen restrictions, selected occasion, local date/locale and supported portion controls. The server derives the logged totals and restriction state from authorized data. Workout session/exercise/set/load/duration/intensity/RPE, weight history, soreness, fatigue, sleep, recovery and user free-text health claims are absent from request schema, feature pipeline, joins and database grants. Weight remains independently accessible tracking data; it is not a first-release ranker feature.

First-party feedback and personal records may support that user's own recommendation context only under approved purpose/privacy/consent behavior. They never update shared parameters/embeddings/weights or enter shared training in Release 1. Optional analytics remains off by default and separate; any future change requires distinct owner and privacy/governance review.

## 3. Evaluation and trained model selection

Do not choose algorithm/labels before data profiling. First identify whether ratings, saves, clicks, purchases, consumption, or implicit events mean preference; they are not interchangeable. Do not synthesize negative labels or equate consumption with preference. Select an algorithm compatible with the course/available data after source review; a scikit-learn candidate ranker is the initial implementation option, not a pre-approved model. Baseline ranking and deterministic filters remain separately measured.

Freeze before test use: recommendation task, eligible candidate universe, split, relevance label, approved HR@10 definition, baselines, aggregation level, uncertainty method, segment/coverage reporting and pass threshold. Use a leakage-safe user/time design appropriate to source; prevent a held-out event contributing to popularity or user features. Preserve one locked test set, and do not tune on it. Report all users/cohorts/data coverage and uncertainty, not only an aggregate. If the ranker fails to improve on the agreed baseline or violates coverage/safety criteria, report honestly and keep trained recommender release blocked; deterministic fallback does not satisfy ML-002.

No metric/threshold is asserted here. ML-004 requires threshold and evaluation plan approval before final-test outcomes are seen (AC-33/38).

### Proposed measurable Release 1 model-acceptance gate

These are architecture acceptance criteria, not results. They preserve ML-004/ML-005 and make the required evidence auditable. The owner must approve the absolute threshold and evaluation protocol before the locked test is opened.

1. **Rights and provenance:** 100% of included dataset sources and fields have a versioned record of rightsholder, license/terms, acquisition date, checksum and explicit permitted purposes covering acquisition, processing, training, evaluation, inference, and any artifact/content distribution. Any source with an unclear or incompatible right is excluded. Every model input row maps back to an immutable source record and transformation version.
2. **Label quality:** label meaning and event-generation process are documented per source; the event is shown to be a defensible preference/relevance signal for the stated ranking task. Consumption, view, rating, save and missing interaction are not treated as interchangeable. No synthetic labels or fabricated negatives. Ambiguous, invalid or unmapped labels are excluded and counted; the validation report identifies coverage and label noise/limitations. An independent label-audit sampling method and acceptance rubric are fixed before test lock.
3. **Leakage-safe partitions:** assign each source interaction to exactly one partition and assert zero duplicate interaction IDs across train/validation/test. Training-only vocabularies, popularity counts, features, normalization, candidate eligibility and sampled-unobserved generation are fitted without validation/test events. Use per-user chronological holdout for warm-start evaluation; all earlier events may inform that user's profile, but held-out/future events may not. Add a separate user-disjoint cold-start cohort so no identity history crosses its training partition. Report both cohorts separately. Test code must fail if a held-out interaction appears in any fit/query artifact.
4. **Comparable baselines:** compare the trained model against fixed-seed random Level 0 and training-interactions-only popularity Level 1 on the same eligible candidate universe, temporal split and deterministic hard filters. Fit all baseline counts on training rows only. Report user-level HR@10 (primary), NDCG@10, Recall@10, paired 95% bootstrap confidence intervals, catalogue coverage, diversity, eligible-user/candidate coverage, and cold-start/warm-start results. State candidate sampling and that unobserved candidates are not known negatives.
5. **Ranking performance:** proposed pass rule: the final model meets the pre-registered absolute HR@10 threshold, and the lower bound of the paired 95% bootstrap confidence interval for model-minus-Level-1 HR@10 is above zero on the locked test. Set the absolute threshold and minimum practical gain from development/validation evidence, record and owner-approve them before test access. If the owner selects a different comparison rule, document it before lock. If criteria fail or data is insufficient, do not promote or claim successful ML.
6. **Nutrition eligibility:** a curated adversarial test suite checks allergies/restrictions, unknown ingredient/allergen status, incomplete nutrient/portion provenance, no-target and exhausted-budget behavior, and meal-context constraints. Require 100% of expected hard exclusions on that suite; zero candidates bypassing deterministic eligibility. Ranking metrics do not substitute for this gate. Unknown safety data remain ineligible when the applicable constraint requires certainty.
7. **Isolation:** automated schema, pipeline and API contract checks assert no workout/recovery field, join, table grant, training export, feature, inference input or ranking payload; weight history is also excluded from the ranker. The FastAPI DB role has no workout/weight/recovery grants and cannot read those tables. Require zero such references in reviewed allow-lists/serialized payloads and successful denied-query tests; account isolation is separately tested for A/B.
8. **Reproducibility and lifecycle:** a clean rerun with the recorded code/data/dependency/seed/split manifests reproduces the feature schema, baseline/model metrics and artifact hash (or an explicitly documented deterministic tolerance when platform math prevents byte identity). Every immutable artifact hash matches its manifest; an unapproved model cannot serve. Test activation of a new version, health check, disable, and rollback to the prior accepted artifact. Preserve the manifests and evaluation report.

No dataset, metric, baseline, fitted model or successful outcome is currently available. The project-owner decisions still needed are the absolute HR@10 threshold/minimum practical gain, the final split/cohort and bootstrap protocol, and approval of this proposed pass rule; these must be recorded before the final test is opened.

## 4. Candidate generation and online inference

1. Authenticate request and derive subject.
2. Load target/no-target, local date, actual saved-meal nutrition totals and user-controlled hard restrictions through nutrition-only data access.
3. Retrieve only licensed, eligible catalogue candidates, with stable source/provenance IDs and nutrition basis. Exclude incomplete/unusable candidate nutrition when a strict budget comparison depends on it.
4. Apply deterministic hard filters for allergies/exclusions, target/no-target behavior, allowable meal occasion and reviewed portion/meal safety rules. Unknown allergen safety is not treated as safe. Avoid recommending additional food after applicable goals or exhausted budget according to approved behavior. No calorie target is fabricated.
5. Rank remaining candidates with the pinned model and validated nutrition-only features. Return explanation reason codes tied to actual inputs, source/provenance, model version/fallback state and limits. No candidates means no recommendation.
6. Optionally persist recommendation exposure/feedback only after purpose and consent gates; it is user-owned, exportable/deletable, never shared-model training input in Release 1.

## 5. Cold start and personalization

- New user/no history: use explicit, permissioned profile/preferences, goal/remaining nutrition and selected meal occasion with an eligible trained model only where those features are supported. Label state as cold-start/preference-based, not learned-personalized.
- Sparse user history: use a validated minimum signal threshold set on development/validation data and reported before test. Do not imply learned preference below threshold.
- Sufficient permitted history: blend/derive an individual user context only if valid signals and privacy/consent support it. Personalization is not shared-model fine-tuning.
- Missing targets, no valid candidate, unknown restrictions, model outage or data/license status unresolved: explicit no-target/no-recommendation/unavailable state or a clearly labeled deterministic fallback allowed by requirements. Never silently fall back while claiming ML.

## 6. Training, artifact and versioning

Training is an offline Python CLI/CI workflow, not a public endpoint. Run from a clean environment; pin dependency versions and random seeds; log dataset/version/checksum/license manifest, feature-schema version, code commit, filtering/transformation version, split identifiers, baseline/model config, environment, outputs and evaluation. Artifact names are immutable. Model manifest records artifact SHA-256, framework versions, model card, metrics, limitations, allowed feature schema and acceptance state. Keep non-personal model lineage separate from user IDs. Track active model ID in system-controlled metadata; activation is an explicit deployment release and rollback points at a prior immutable accepted version.

Start with a manifest and immutable files to keep ₹0 and low complexity. MLflow OSS can later provide run/registry UI and version aliases, but requires artifact/backend storage and security/operations. Do not deserialize untrusted pickle/joblib artifacts; scikit-learn warns that model persistence is version-sensitive and formats have security/compatibility tradeoffs. Verify hash/signature and exact dependency environment; assess `skops` or ONNX compatibility when actual estimator is known.

## 7. Monitoring and rollback

Monitor operational latency/error, model version, no-result/fallback rate, catalogue coverage, schema drift and prediction-distribution changes using minimized/redacted data. Do not log health profiles, food text, targets, weight, session token or direct identifiers by default. No online learning. A trigger initiates review and offline retraining on a new rights-cleared dataset version; deployment needs new evaluation and owner approval. Roll back to a known accepted artifact if integrity, latency, safety, coverage or drift checks fail; disable trained ranking and show an honest unavailable/no-recommendation state if no prior approved version is safe.

## Release blockers

- Dataset/rightsholder and intended-use clearance, suitable real interaction labels, schema/coverage and provenance.
- Leak-safe split plus actual baselines/model evaluation and uncertainty; threshold fixed before locked test.
- Owner model acceptance and applicable RG-01/02/03/04/05/07 evidence before gated production behavior.
- Account isolation, recommendation allowlist, no workout access/data flow, export/deletion lifecycle and operational rollback tests.

Official implementation references: [scikit-learn persistence](https://scikit-learn.org/stable/model_persistence), [MLflow registry](https://mlflow.org/docs/latest/ml/model-registry/). These describe tools only; they do not establish PlateCoach model results or approval.
