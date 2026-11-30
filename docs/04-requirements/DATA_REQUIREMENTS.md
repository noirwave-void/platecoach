# Data Requirements and Acquisition Framework

**Status:** All four DATA requirements are in the owner-approved P0 baseline. Dataset/provider-neutral; no dataset is selected and no real-user data is authorized for collection.

## Data principles

- Capture a field only when needed for an approved workflow; document purpose, owner, sensitivity, source and retention.
- Keep imported/catalogue data distinct from user-entered values and model-inferred outputs.
- Preserve source attribution, license terms, version, retrieval date, units, portion basis, preparation state and transformation lineage.
- Missing, unknown, estimated and measured are distinct states. Never impute unknown allergy safety or fabricate nutrient values.
- Dates, time zones, serving measures, weight/load units and locale must be explicit.
- Data rights for model training, serving results, caching, displaying content and retaining derived features must be assessed separately.

## Owner-approved Release 1 collection and lifecycle constraints

- Development and testing use synthetic data and appropriately licensed external datasets. Do not collect real-user production data until applicable RG-04/RG-05/RG-06 privacy reviews and RG-07 provider checks pass and separate owner authorization exists; this does not authorize participant research or production deployment.
- Release 1 shall not use first-party PlateCoach user events or personal records to train/fine-tune a shared/general model. Preferences and eligible interaction history may support only that individual's own recommendation experience within approved scope and applicable privacy/consent requirements. Do not silently reuse personalization data for analytics, research or shared-model training.
- Analytics is optional and off by default, with a separate consent decision. Research remains separate and requires its own authorization. The approved feedback capability is not authorization to collect real-user events; real-user data collection remains blocked by applicable RG-04/RG-05/RG-06/RG-07 gates and separate owner authorization.
- Account export covers accessible account records, including profile, meals, weight history, workouts, preferences and other applicable personal records. Deletion objectives cover these records, feedback, user-linked derived features and relevant queued processing. Prevent stale pipelines, queued work or re-imports from reintroducing deleted records.
- Preserve only demonstrably necessary and legitimately retainable data, with purpose/access/retention documented. Keep model-version metadata and non-personal lineage separate from user-identifiable records. Since first-party personal-event training is excluded in Release 1, deletion does not imply retraining a shared model; any future personal-data training requires separate review.
- Do not promise immediate deletion from backups. Document backup expiry/deletion behavior only from the selected provider's verified capability. Do not invent retention periods, backup windows, data region, support access or provider guarantees; RG-04 privacy/legal review and RG-07 provider verification remain pending.

## First-release food recommender data boundary (owner-approved)

Workout sessions, exercises and sets are first-release tracking records accessible through authorized workout services and applicable user data export/deletion. Recovery measurements/check-ins are not required in the first-release scope and require separate scope review before collection. Workout/recovery records are prohibited from first-release food-recommendation ranking/training inputs. Do not join them to recommendation events for feature generation, include them in ML training exports, or expose them in the nutrition recommender API context. Any later ML use of personal workout/recovery data requires suitable data, applicable usage rights and consent, privacy/governance and feasibility review, defensible validation, and a separate model acceptance decision.

## Stable data requirement IDs

| ID | Requirement | Acceptance |
|---|---|---|
| DATA-001 | Workout records are user-owned P0 data available through authorized workout CRUD/history and account export/deletion; workout/recovery data are excluded from first-release recommendation and ML queries, features, training, inference and ranking. Recovery check-in collection is deferred. | AC-31, AC-45 |
| DATA-002 | Weight records support create/history/edit/delete and user export/deletion; no daily cadence is required, and weight is not a first-release recommendation feature absent a separate requirement, consent and validation. | AC-24, AC-27, AC-50 |
| DATA-003 | Meal allocation preferences are optional user-controlled kcal budgets per named occasion, editable/deletable and distinct from the daily target; configured values cannot exceed the daily target in aggregate and unallocated calories remain available; no universal schedule or distribution is inserted. | AC-18, AC-47 |
| DATA-004 | Training/evaluation sources require documented rights and provenance. Release 1 excludes first-party PlateCoach personal events/records from shared/general-model training. Individual recommendation personalization is distinct and permitted only within approved scope and applicable privacy/consent requirements. Analytics is separate, optional and off by default; research requires separate authorization. Track purpose/consent status and withdrawal/downstream handling without asserting legal approval. | AC-17, AC-33, AC-48, AC-51 |

## Conceptual data classes

| Class | Required fields/quality | Ownership / sensitivity |
|---|---|---|
| Account and consent | Provider subject ID, status, verified contact as needed, service notice version, optional analytics consent (default off), purpose/status/version/time and withdrawal event where applicable | Identity; highly restricted; legal basis/notices pending RG-05 privacy/legal review |
| Profile/goals | Units, effective goal, target version/effective date; only necessary demographics/measurements | User-owned, sensitive |
| Preferences/restrictions | explicit preference, allergen/exclusion, scope (ingredient/category), user-entered timestamp; absent is unknown | User-owned, safety-critical |
| Catalogue food/recipe | stable source ID, source/license, name/ingredients, locale/cuisine/meal tags, availability, portion/serving definition | Shared content rights vary |
| Nutrient observation | nutrient name/value/unit/basis/preparation/source/version/date/conversion method/quality status | Provenance-critical |
| Meal/line item | owner, date/time/timezone, occasion, food reference or snapshot, quantity/unit, nutrient snapshot, origin and edit history policy | User-owned, sensitive |
| Workout records | owner, timestamp/timezone, duration, exercise/muscle group, ordered sets/reps/load/unit/drop flag, optional RPE | User-owned, health-adjacent |
| Weight log | owner, local date/time, weight/unit, create/edit/delete provenance | User-owned, sensitive; optional frequency, mandatory P0 capability, included in export/deletion |
| Recovery check-in | owner, timestamp, scale version and optional note | Deferred; if separately approved later, sensitive and self-reported |
| Meal distribution preference | owner, occasion key, optional kcal budget, version/effective time | User-owned; editable/deletable; aggregate configured budgets ≤ daily target; unallocated remainder is unrestricted; separate from daily goal |
| Recommendation exposure | owner, context version/minimized snapshot, eligible item IDs, ranking/reason, model version, output/fallback, time | User-linked behavioral data |
| Feedback | owner, exposure/item, action, time, consent/purpose | User-linked preference data |
| Model/data manifest | source/license approval, dataset version/hash, transform code, feature schema, split, metrics, artifact/model version; keep non-personal lineage separate from user identity | System-controlled; Release 1 has no first-party personal-event training |

## Nutritional catalogue and portion requirements

For every nutrient value used in a recommendation, store the source identifier and version, retrieved/effective date, numeric value, unit, basis (e.g. per 100 g, stated serving, package label), portion conversion and raw/cooked/preparation state where known. A recipe must map ingredients to nutrient references with quantities and serving yield to state a per-serving value. If serving weights/yield or matching are unavailable, expose that uncertainty and exclude the value from strict budget claims. User-entered custom food records should preserve the entered source/basis, allow correction and never masquerade as third-party-verified.

Quantity scaling uses a deterministic formula over compatible units/bases; conversion and rounding policy will be specified in implementation design and verified against tests. No ML should calculate basic nutrient totals.

## Acquisition decision framework

Before use, each dataset/provider candidate must be assessed for:

1. Original rights, access conditions, commercial/training/inference/display/cache/redistribution permissions and source-content rights.
2. Actual schema/field presence, provenance, versions, missingness, duplicates, unit integrity, portion/yield coverage and update frequency.
3. Relevant geography, Indian regional foods, vegetarian/non-vegetarian coverage, local naming/transliteration, household units, packaged vs cooked foods and dietary diversity.
4. Interaction/user preference signal, timestamp semantics, item linkage, rating/implicit label meaning and suitability for leakage-safe held-out evaluation.
5. Quality sampling and correction/maintenance process, pricing/rate limits, API stability, offline access and exit/export path.
6. Compatibility of licensing when joining sources. A public download is not a commercial license.

### Candidate disposition from Iteration 3 (not selected)

- Food.com: interaction/content benchmark candidate; Kaggle record lists license unspecified; actual CSVs absent in this checkout; direct terms/rights and feature audit required.
- USDA FoodData Central: potential nutrient reference source (CC0); does not supply personalized interaction labels; India coverage needs empirical audit.
- Open Food Facts: packaged-food candidate with ODbL/DbCL/CC BY-SA obligations; quality and Indian coverage sample required.
- RecipeNLG: recipe text candidate only after official terms and underlying-source rights review; no preference labels.
- FitRec: UCSD page restricts to academic use and prohibits commercial use/redistribution absent permission; not a product model data source under present evidence.
- UCI HAR / NHANES: activity classification/survey references, not gym workout/recovery outcomes or preference labels.

See sourced details in `docs/03-engineering-feasibility/DATA_ML_FEASIBILITY.md`. No combination has been legally or technically approved.

## Feedback-driven future data acquisition

The approved recommendation-feedback capability does not authorize real-user event collection. Any real-user event collection (for example, recommendation exposure or explicit rating/save/dismiss/report) remains subject to separate owner authorization and privacy review, purpose definition, minimization, retention/deletion propagation and separation from research. In Release 1, these events must not train/fine-tune a shared/general model. Do not fabricate negative events, scrape communities, infer sensitive traits or treat consumption as preference. Any future change to the shared-model training exclusion requires a separate owner decision and rights/consent/privacy review.

## Downstream lifecycle and processing gates

RG-04 governs retention, export/deletion, derived personal features, queued processing and backup disclosures; RG-05 governs purposes, consent and withdrawal; RG-06 governs the 18+ mechanism; RG-07 verifies selected-provider capabilities. All remain pending. Synthetic/local development and appropriately licensed external datasets remain the permitted planning/development data basis; none of this authorizes real-user or research collection. See `RELEASE_GATE_REGISTER.md`.

## Approved India-first coverage and temporal data semantics (OD-01/18)

India is the initial intended market. Data acquisition/catalogue review prioritizes India-relevant foods/recipes and serving information only to the extent supported by rights-cleared sources and actual measured coverage. Record observed locale/cuisine/serving coverage and gaps; do not promise every language/cuisine/item, infer individual preference, or treat market selection as legal/privacy/provider approval. Metric units default. Other countries need separate future scope approval.

Timed user events retain UTC instant, IANA event timezone and resolved offset; preserve original local wall time when needed. Meals persist entered `local_date` and event zone; daily nutrition aggregates by saved `local_date`. Profile timezone changes do not rewrite historical dates. Date-only meal/weight/workout stays date-only. Repeated DST times require explicit offset/occurrence; nonexistent local times are rejected, not shifted. Weight remains one current entry/user/local date with explicit edit/replace, optional cadence and no access gate. Goal versions include formula/version, inputs/provenance, effective date/time and timezone; historical comparison uses the then-effective version. Corrections are explicit and auditable. These semantics do not select a provider/database.
