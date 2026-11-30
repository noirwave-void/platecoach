# UCI Recipe Reviews and User Feedback — Candidate Audit

**Checked:** 2026-11-27  
**Disposition:** Experimental candidate only. Not selected as the production nutrition recommender dataset, not downloaded in this audit, and not used to train or evaluate a model.

## Source facts (UCI repository metadata)

UCI identifies dataset 911 as *Recipe Reviews and User Feedback*, donated 2023-10-23, with 18,182 instances, 15 features, and missing values. It describes recipe review comments with user identifiers, recipe identifiers/names, a timestamp, engagement counts, a 1–5 star field where zero means no rating, and review text. UCI lists the dataset license as Creative Commons Attribution 4.0 (CC BY 4.0) and requests citation to Ali, Matuszewski and Czupyt (2023), DOI `10.24432/C5FG95`.

The documented columns are `num_records`, `recipe_number`, `recipe_code`, `recipe_name`, `comment_id`, `user_id`, `user_name`, `user_reputation`, `created_at`, `reply_count`, `thumbs_up`, `thumbs_down`, `stars`, `best_score`, and `text`. UCI notes that `text` and at least one additional field may contain missing values; the detailed variable table marks review text as missing-capable. The UCI summary's 15-feature/18,182-row figures are repository metadata, not a local-file recount.

## Fit to PlateCoach

| Criterion | Audit finding |
|---|---|
| Preference signal | A nonzero star rating is an explicit review rating. A zero explicitly means no rating; it is not a negative rating. Comment/vote/reply counts are engagement with a review and are not recipe consumption. |
| Interaction linkage | UCI supplies user and recipe identifiers, rating and timestamp, so it may support an exploratory user–recipe-rating task after examining repeat rates, chronology, duplicate semantics and missingness from the actual file. |
| Food/nutrition coverage | The documented schema has no nutrient composition, ingredients, portions, dietary/allergen fields, meal occasion, or recipe instructions. It cannot by itself support calorie/macro-aware eligibility, serving scaling or nutrition-grounded explanations. |
| Candidate universe / representativeness | `recipe_number` is documented as a placement on a site's top-100 recipe list. This is a narrow, popularity/curation-selected universe, not an exhaustive catalogue. UCI metadata does not establish Indian recipe coverage or representativeness. |
| Labels | `stars` can be audited as an ordinal explicit rating, but it is not a PlateCoach next-meal choice, preparation/consumption, satisfaction after recommendation, or nutrition-goal-fit label. Zero is missing/not-rated, never a synthetic negative. `best_score` is a site comment-ranking score, not a user preference label. |
| Provenance / rights | UCI lists CC BY 4.0 and provides a citation. The UCI metadata page does not fully document the original recipe-site source/collection method or establish all underlying user-generated-content rights, privacy, commercial, derived-model and recipe-display uses. Obtain and review the complete source/provenance and underlying terms before any training or product use; attribution alone does not resolve the chain of rights. |
| Privacy | User names and free-text comments are included according to the published variable list. Do not ingest/publish these fields by default; assess data minimization, personal information and permitted handling before acquisition. |

## Recommendation

Retain UCI #911 as an **experimental candidate** for reviewing explicit review-rating behavior or a limited offline ranking-method experiment only if provenance, rights, privacy and label fitness are approved. It is **not sufficient alone** for the production PlateCoach recommender: nutritional candidate attributes and Indian coverage are absent from its documented fields, and its rating task differs from selecting a nutritionally suitable next meal. Any future combination with a separate rights-cleared food catalogue needs defensible recipe-ID mapping and compatible use rights; do not assume names can be joined reliably. No rating-to-binary conversion, unobserved-negative sampling or recipe enrichment is approved by this audit.

## Evidence and limitations

- UCI dataset page and variable definitions: [Recipe Reviews and User Feedback, dataset 911](https://archive.ics.uci.edu/dataset/911/recipe%2Breviews%2Band%2Buser%2Bfeedback%2Bdataset).
- UCI citation/license metadata: same page; UCI lists CC BY 4.0 and DOI `10.24432/C5FG95`.
- Accessed 2026-11-27. The CSV was not downloaded, so no local schema/null/duplicate/temporal/profile statistics were calculated. Rights-chain claims and underlying website terms remain unresolved. Dataset selection and algorithm remain open.

