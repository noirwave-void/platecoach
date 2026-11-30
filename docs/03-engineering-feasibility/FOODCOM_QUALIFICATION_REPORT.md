# Food.com Recipes and Reviews — qualification

**PC-ML-DATA-001 · 2026-11-28 · local qualification only**

**Recommendation: not qualified for PlateCoach training at present.** Retain as a technically promising explicit-preference research candidate. Original-source rights, historical recipe-feature availability, serving normalization and catalogue/safety linkage remain unresolved. This audit approves neither experimental training nor a deployable model. No fitted model, ranking result, release-gate approval or physiological outcome is claimed.

This assesses Kaggle **`irkaal/foodcom-recipes-and-reviews`**, not `shuyangli94/food-com-recipes-and-user-interactions`. Their counts, schemas and reported licences must not be interchanged. Earlier repository Food.com rights research concerned the latter; it does not establish this snapshot's licence.

## Custody, provenance and source evidence

- The owner-provided download is `data/raw/ml/foodcom/archive (2).zip`. It is read in place and preserved. Acquisition time, downloader, exact Kaggle version and scrape software/date are not supplied by the ZIP; filesystem timestamps are not a provenance substitute.
- CSVs are the inspected audit source. Parquet copies are inventoried and checksummed, but not decoded: the existing environment has neither pandas nor a Parquet engine. No claim of CSV/Parquet semantic equality is made. There is no README, licence text, data dictionary or scrape manifest inside the four-member ZIP.
- Candidate listing: [Kaggle / irkaal](https://www.kaggle.com/datasets/irkaal/foodcom-recipes-and-reviews). **Reported listing licence: CC0 / Public Domain.** The listing returned no readable metadata through web retrieval; direct page and API requests returned HTTP 404 in this session. Consequently the current licence/version was not independently captured from Kaggle. Secondary corroboration is [the UPC thesis discussing this exact listing](https://upcommons.upc.edu/server/api/core/bitstreams/d5d0f515-c9db-4bcf-ab28-d6dad5764cb7/content); it is evidence of a reported label, not a rightsholder grant.
- Original content comes from Food.com contributors and the platform. A platform/uploader label does not establish authority over all recipe prose, reviews, images, personal data, database extraction, model training or model distribution rights.
- Food.com's own recipe footer links to the [Discovery visitor agreement](https://corporate.discovery.com/visitor-agreement/). A direct HTTP 200 copy was retained locally. It allows personal noncommercial display/printing and limits further reproduction/distribution. Applicability at historical extraction, upstream authority and intended PlateCoach uses remain unresolved. No legal conclusion that all factual ingredient/nutrient values are copyrighted is inferred.
- Record separate determinations for acquisition/retention, local processing, training, evaluation, inference, derived models/embeddings, redistribution, and content display. **All Food.com permitted-use decisions remain unresolved, not approved.** No permissions outreach or requests were initiated.
- Raw/generated data and source-page captures remain under Git-ignored `data/`. Only scripts, synthetic parser tests and aggregate documentation belong in Git. No real-user PlateCoach records were accessed or used.

The checksummed machine-readable evidence is `data/qualification/foodcom-v1/run-01/statistics.json` and `transfer_diagnostics.json`. Public-page captures live in their parent directory. Their contents are local audit evidence, not approved serving data.

## Actual file and EDA results

| File | Uncompressed bytes | SHA-256 |
|---|---:|---|
| recipes.csv | 704,213,964 | `7d564e2fabb9d50d101c4605bddec2612b5e10225778ab015ab68490452788c2` |
| recipes.parquet | 178,723,234 | `9f591abe9f8d1c691bbc630b0431ec6613f09fabe93f1789af87a06484aae9fb` |
| reviews.csv | 496,098,450 | `3c0023cb8c01d626b6790f5203c74e95a755a6a47f5e2e20fbf8175d3334fd4b` |
| reviews.parquet | 173,762,142 | `439da8db7c7af03a368c41957cb56fb6e4f43f0786aa744ecd816a6f959748f0` |

ZIP: 758,217,627 bytes; SHA-256 `fa7910c9591997641448147809faa21b4bba539c01225fda2ab6b315b5f7527d`.

**Schema:** CSV fields are serialized strings. IDs are parsed/grouped as keys; rating and nutrient columns are validated numerically; timestamps are normalized to UTC. R vector fields require explicit parsing.

Recipes (28 columns): `RecipeId`, `Name`, `AuthorId`, `AuthorName`, `CookTime`, `PrepTime`, `TotalTime`, `DatePublished`, `Description`, `Images`, `RecipeCategory`, `Keywords`, `RecipeIngredientQuantities`, `RecipeIngredientParts`, `AggregatedRating`, `ReviewCount`, `Calories`, `FatContent`, `SaturatedFatContent`, `CholesterolContent`, `SodiumContent`, `CarbohydrateContent`, `FiberContent`, `SugarContent`, `ProteinContent`, `RecipeServings`, `RecipeYield`, `RecipeInstructions`.

Reviews (8 columns): `ReviewId`, `RecipeId`, `AuthorId`, `AuthorName`, `Rating`, `Review`, `DateSubmitted`, `DateModified`.

| Quantity / integrity check | Actual count |
|---|---:|
| unique_recipe_ids | 522,517 |
| duplicate_recipe_id_excess | 0 |
| unique_review_users | 271,907 |
| unique_review_recipe_ids | 271,678 |
| duplicate_review_id_excess | 0 |
| exact_duplicate_review_excess | 0 |
| duplicate_user_recipe_excess | 0 |
| orphan_review_rows | 19 |
| reviews_before_recipe_publication | 1,399 |
| valid_explicit_interaction_rows | 1,324,349 |
| valid_unique_user_recipe_pairs | 1,324,349 |
| valid_users | 234,559 |
| valid_recipes | 265,662 |
| recipes_without_valid_interactions | 256,855 |
| indian_valid_interactions | 12,692 |
| indian_valid_users | 6,091 |
| indian_recipes_with_valid_interactions | 2,953 |

No duplicate recipe ID means exact duplicate recipe records are also zero. Recipe duplicates under different IDs/near-identical recipes were not semantically deduplicated. No duplicate review ID, exact review record or reviewer–recipe pair was observed. Exclusion categories can overlap; do not sum them without an exclusive row-level ledger.

| Rating | Raw reviews | Valid explicit interactions |
|---|---:|---:|
| 0 | 76,248 | 0 |
| 1 | 16,559 | 16,552 |
| 2 | 17,597 | 17,583 |
| 3 | 50,279 | 50,161 |
| 4 | 229,217 | 228,812 |
| 5 | 1,012,082 | 1,011,241 |

Five-star ratings are 76.36% of valid ratings. Both review timestamps parse on all rows and **all DateModified values equal DateSubmitted**. The snapshot records no later edits; that does not establish the absence of historical edits.

| Missing field | Rows |
|---|---:|
| recipes.RecipeYield | 348,071 |
| recipes.CookTime | 82,545 |
| recipes.RecipeServings | 182,911 |
| recipes.AggregatedRating | 253,223 |
| recipes.ReviewCount | 247,489 |
| recipes.Keywords | 17,237 |
| recipes.RecipeIngredientQuantities | 3 |
| recipes.RecipeCategory | 751 |
| recipes.Description | 5 |
| recipes.Images | 1 |
| reviews.Review | 214 |

Fields omitted from the missingness table have zero matches to the audit sentinel set. `character(0)` is an additional R empty-vector representation, not a scalar sentinel. The v1 parser conservatively rejects it as unsupported and records an empty/unknown feature list; sampled ingredient parse failures were `character(0)`. Parse-failure counts must not be represented as proof of corrupted nonempty lists.

| Ingredient/nutrition quality | Rows |
|---|---:|
| ingredients_nonempty | 520,298 |
| ingredients_all_named | 520,298 |
| quantity_length_mismatch | 407,537 |
| quantities_have_missing_element | 180,758 |
| ingredients_quantities_complete_aligned | 86,077 |
| complete_macros | 522,517 |
| all_nine_nutrients_valid | 522,517 |
| zero_calories | 3,111 |
| positive_servings | 339,606 |
| indian_category | 241 |
| indian_keyword | 5,998 |
| indian_union | 6,239 |
| indian_complete_macros | 6,239 |
| invalid_publication_timestamp | 0 |
| RecipeIngredientParts_parse_failure | 2,219 |
| RecipeIngredientQuantities_parse_failure | 20 |

Only 16.47% have complete aligned parsed ingredient/quantity vectors. All nine nutrient columns are finite/nonnegative on all rows, but 3,111 report zero calories. This is numeric completeness, not validated composition.

| Nutrient (reported per serving) | Median | P95 | P99 | Maximum |
|---|---:|---:|---:|---:|
| Calories | 317.1 | 1,305.8 | 3,642.0 | 612,854.6 |
| FatContent | 13.8 | 75.6 | 208.1 | 64,368.1 |
| SaturatedFatContent | 4.7 | 30.2 | 84.9 | 26,740.6 |
| CholesterolContent | 42.6 | 291.5 | 684.4 | 130,456.4 |
| SodiumContent | 353.3 | 2,217.1 | 5,569.0 | 1,246,921.1 |
| CarbohydrateContent | 28.2 | 136.8 | 476.6 | 108,294.6 |
| FiberContent | 2.2 | 12.7 | 27.1 | 3,012.0 |
| SugarContent | 6.4 | 71.1 | 299.7 | 90,682.3 |
| ProteinContent | 9.1 | 54.1 | 95.6 | 18,396.2 |

The maximum 612,854.6 kcal and other extreme values require quality quarantine/review. No arbitrary clinical threshold, replacement or outlier clipping was applied. Nonfood categories also exist: Bath/Beauty (650), Household Cleaner (251), Homeopathy/Remedies (129); at least these 1,030 category-tagged entries need exclusion/review before food ranking, and this is not an exhaustive nonfood detector. Current structural interaction counts have **not** applied those future food-eligibility exclusions.

| Sparsity (valid interactions) | Users | Reviewed recipes |
|---|---:|---:|
| count | 234,559 | 265,662 |
| median | 1 | 2 |
| p90 | 5 | 9 |
| p95 | 12 | 15 |
| p99 | 71 | 49 |
| max | 8,834 | 2,718 |
| one | 168,174 | 106,288 |
| under_5 | 208,174 | 204,063 |

Mean events/user: 5.646; mean events/reviewed recipe: 4.985. 71.70% of valid users have just one interaction; 88.75% have fewer than five. Density across valid users × all recipes: 0.00108056%; sparsity 99.99891944%. Recipes without valid interactions: 256,855. Ingredient-count median 7, P95 15, maximum 44 under conservative parsing.

| Time field (UTC) | Minimum | Maximum |
|---|---|---|
| recipe_publication | 1999-08-06T00:40:00+00:00 | 2020-12-22T22:12:00+00:00 |
| review_submission | 2000-01-25T21:44:00+00:00 | 2020-12-28T03:23:48+00:00 |
| review_modification | 2000-01-25T21:44:00+00:00 | 2020-12-28T03:23:48+00:00 |

Indian category: 241; exact Indian keyword: 5,998; union: **6,239 / 522,517 (1.19%)**. All have numerically complete macros. There are 12,692 valid Indian-tag interactions from 6,091 users on 2,953 Indian-tag recipes; many tagged recipes therefore have no qualifying feedback.

Proposed global chronological diagnostics (not a frozen training export):

| Partition | Time interval, UTC | Rows |
|---|---|---:|
| train | before 2011-10-16T08:57:32+00:00 | 1,059,479 |
| validation | 2011-10-16T08:57:32+00:00 inclusive to 2014-02-02T19:11:54+00:00 exclusive | 132,435 |
| test | 2014-02-02T19:11:54+00:00 inclusive onward | 132,435 |

Missingness counts use the exact sentinels empty string, `NA`, `N/A`, `NULL`, `null`, `NaN`; list-element `NA` is assessed separately. Finite nonnegative nutrition is a numeric-quality check, not nutritional accuracy or plausible portion certification. Present zeros remain zeros. Quantiles use the lower observed order statistic; no interpolation.

**Valid explicit interaction** means a present pseudonymous reviewer and review key; integer rating 1–5; parseable timezone-aware submission; matched recipe with a parseable publication timestamp; and submission on/after publication. It is a structurally usable observed rating, **not proof of consent, consumption, health benefit, nutritional suitability or a clinically sound preference**. Rating 0 is excluded as unrated/ambiguous, never made a dislike. Invalid/unmatched rows remain in the audit database for counting, not prediction features. Duplicate review keys/pairs must be resolved before any final training export; counts here describe rows unless expressly labelled unique pairs.

Food.com's [submission guidelines](https://www.food.com/guidelines) say preparation is not required to review a recipe. Thus even a five-star review is a preference/review signal, not evidence of actually cooking/eating it. The highly selected reviewer population and positive-rating skew limit generalization. Source dates end in December 2020, so contemporary India-first behavior is not evidenced.

**Indian cuisine** is measured conservatively as exact case-insensitive `Indian` in category or parsed keywords. This is publisher/contributor tagging, not verified cultural authenticity, Indian user geography, regional diversity or India-complete nutrition coverage. Ingredient words such as curry, cumin or coriander alone are not cuisine labels. A review of regional dishes, preparation variants, portion sizes, vegetarian/Jain restrictions and local ingredient names is still needed; no participant evidence was collected.

## Nutrition measurement basis

Food.com is a **reported per-serving source**, not a per-100g source and not a vector of percentage daily values like another Food.com research format. Do not divide its nutrient columns by `RecipeServings` again.

Local source evidence SHA-256: recipe-page capture `e8aa8f7cf2c5d92312921eb2892db944f77e59badaf4451b3c643c58e1455fed`; linked visitor-agreement capture `0c2f9896d4efde7f6b726bbdcafb0cceb37aa48d74e9ca351fb8256a477cabae`. These are public-page evidence captures, excluded from model inputs.

Direct source cross-check: [recipe 38, Low-Fat Berry Blue Frozen Dessert](https://www.food.com/recipe/low-fat-berry-blue-frozen-dessert-38), HTTP 200. Its embedded page state reports `servingSize: 1 (225) g`, `servingPerRecipe: 4`, calories 170.9, total fat 2.5 g, carbohydrate 37.1 g and protein 3.2 g. These match the downloaded row (four servings). JSON-LD also matches the nutrient values and a four-serving yield. This supports the per-serving interpretation; it is **one source spot-check, not row-level verification for 522,517 recipes**. The page capture and checksum are preserved outside Git.

Expected units are kcal for calories; g for fat, saturated fat, carbohydrate, fiber, sugar and protein; mg for cholesterol and sodium, consistent with source-page units. Preserve unit evidence in a future approved adapter. CSV column names alone are not sufficient unit/basis evidence for every row.

The CSV does not retain a structured serving gram weight. `RecipeServings` is a count; `RecipeYield` is often missing or free text, not a reliable mass. A source page may contain gram weight while the snapshot omits it. Rows without reliable servings/yield require explicit basis review; one cannot derive per-100g composition, whole-recipe nutrients, portion conversions or ingredient mass by guessing. Ingredients and quantities are separate R vectors; mismatch and missing-element counts preclude blindly zipping them into authoritative food amounts. Units are not a separate structured quantity field. Present complete macro vectors still need outlier and portion review before use in deterministic calculations.

## Join and PlateCoach feature compatibility

`reviews.RecipeId -> recipes.RecipeId` is the correct relationship. 1,401,963 of 1,401,982 review rows join (99.9986%); chronological and label checks still reduce usable interactions. Reviewer `AuthorId` is not the recipe ID or recipe-author relationship. Names are not join keys. The measured duplicate/orphan/publication checks above determine structural reliability; never fill orphan recipe nutrients from an unrelated same-name food. Keep source/version namespaces in recipe identities.

| Existing contract / catalogue need | Dataset evidence and disposition |
|---|---|
| External user/recipe/rating/timestamp | Present; labels can support taste/preference ranking after rights and semantic review. Source user keys are pseudonyms for offline grouping only. |
| `nutrition-candidate-v1` candidate ID, source/version, basis and calorie/macro vector | Column mapping is Calories→calories_kcal, ProteinContent→protein_g, CarbohydrateContent→carbohydrate_g, FatContent→fat_g. Source/version and validated basis must be attached; numeric completeness alone does not authorize import. |
| Canonical USDA serving catalogue | Existing catalogue has 13,648 foods, 13,588 complete vectors, per 100g and source-specific FDC IDs. Food.com has recipes, different identifiers, serving units and source rights. **No authoritative direct ID bridge exists.** Lexical ingredient matches below are possible review candidates only; approved links remain zero. |
| Ingredient/allergen exclusions and dietary guarantees | Ingredient text is useful for research representation, but has no certified allergen/dietary ontology, cross-contact evidence or complete normalized mass links. Unknown evidence must fail applicable hard safety filters. Do not infer safe vegan/gluten-free/allergen status from cuisine or absent tokens. |
| Meal occasion | Category/keywords are noisy content metadata; not the requesting user's chosen occasion. Any ontology mapping needs review, unknowns preserved. |
| Current target/consumed/remaining vector | Absent. Do not synthesize a Food.com user's body measurements, targets, diary or meal timing. PlateCoach's permitted personal request context remains serving-only and excluded from shared-model fitting. |
| Feedback helpfulness, saves, portion suitability | Ratings do not equal these first-party actions. No mapping to consumption, recommendation exposure or nutritional correctness. |

This audit does not change `prepare_candidates`, the existing rights-gated `training_example`, database schemas, Supabase or frontend. Recipe serving support could eventually use an explicit native serving unit with a validated `FoodBasis`, independently of gram-based USDA foods; such an adapter is **proposed, not implemented or approved**. Recipe content snapshots would need new source/version provenance and a reviewed catalogue identity; do not overwrite USDA nutrients or treat name overlap as composition equivalence.


### Catalogue transfer and temporal cohorts — measured

| Diagnostic | Actual count |
|---|---:|
| catalogue_normalized_names | 13,444 |
| unique_normalized_ingredients | 7,308 |
| exact_ingredient_name_candidates | 113 |
| approved_ingredient_links | 0 |
| recipes_with_any_exact_ingredient_name_candidate | 235,782 |
| recipes_with_all_ingredient_names_exact_candidates | 1,363 |
| valid_duplicate_pair_excess | 0 |
| unique_review_id_conflicting_versions | 0 |
| validation_users_unseen_in_train | 29,981 |
| test_users_unseen_before_test | 76,355 |
| test_recipes_unseen_before_test | 9,107 |
| validation_pairs_seen_in_train | 0 |
| test_pairs_seen_before_test | 0 |
| valid_rows_with_complete_macros | 1,324,349 |
| modified_before_submitted | 0 |

Only 113 / 7,308 unique parsed ingredient strings exactly match a whitespace/case-normalized USDA food description (1.55%). 235,782 recipes have at least one such lexical candidate, but only 1,363 have all parsed ingredient names match; neither statistic establishes verified ingredients, mass quantities, nutrient equivalence or allergen safety. No links are promoted. Catalogue snapshot SHA-256: `807ef595f62ebab09ba3924108ac8fea650ebb8eccc0ab3f5c11ad33bef107df`.

The 29,981 validation and 76,355 test cold users are users whose first valid interaction occurs in the respective interval. The 9,107 test recipes have no valid interaction before the test boundary; this is interaction cold start, not necessarily newly published content. Pair overlap is zero because reviewer–recipe pairs are unique in the snapshot. Cohorts are diagnostics on structural labels, before food/safety/rights eligibility filtering.

## Transfer to new users and unseen items

- **Transferable item representations:** rights-cleared, normalized ingredient tokens, cuisine/category, validated serving nutrients, missingness flags and cooking duration where parsed. Fit vocabulary, transformations and scaling on training data only; unseen ingredients/categories map to explicit unknowns. The generated research projection omits duration for now; it does not silently create this feature.
- **New PlateCoach user:** an external user embedding/ID has no counterpart. An item-content model, train-only population prior and explicit permitted food preferences can support cold start. The user's remaining nutrition budget is evaluated deterministically at serving time; this dataset cannot teach personalized calorie needs.
- **Unseen recipe:** content features can score it without a learned item ID only when content, rights, basis and safety eligibility are known. Collaborative filtering alone cannot transfer to it. Test temporal unseen-item cohorts separately; available catalogue foods without reviewed recipe/ingredient links are not labelled by this dataset.
- **External historical preference profile:** aggregate only earlier permitted ratings/content at prediction time; no reviewed item, future rating or later edit may enter its own profile. A new user with no history gets the cold-start path. First-party PlateCoach records never enter this shared training/profile-fitting dataset.
- Category/ingredient/macro preferences are hypotheses to evaluate, not demonstrated improvements. No exercise, weight, recovery, medical inference or sensitive proxy features are permitted.

## Minimization and leakage controls implemented

`scripts/qualify_foodcom.py` streams CSV members using Python 3.11 stdlib into a local audit SQLite database and a compressed research-only recipe projection. It does not call the training builder, approve rights or fit anything.

The projection excludes recipe `AuthorId`/`AuthorName`, images, recipe instructions, descriptions, aggregate ratings and review counts. The audit event table contains recipe key, keyed-HMAC reviewer/review keys, original rating and normalized timestamps plus a one-way row digest for exact-duplicate diagnostics. It has **no author names, original author IDs or review text**. Review keys/digests are diagnostic-only and must be dropped from a later model input export. The locally generated 32-byte HMAC key stays outside Git. Pseudonyms remain potentially linkable personal data, not an anonymization guarantee; restrict access and decide retention before any wider use. Original raw files are preserved as requested.

Prediction-time inputs must exclude `Review`, `Rating` of the query event, `DateModified`, review IDs/digests, author identities, `AggregatedRating`, `ReviewCount` and any final-snapshot popularity. DateModified is used only to bound label availability, not as a predictor. Earlier ratings may build an as-of user preference profile after approval, and population popularity must be computed exclusively from the allowed training partition. Do not use recipe-description text that can include later editorial/personal additions without historical provenance. Do not export first-party PlateCoach data.

## Proposed chronological evaluation — design, not executed model evaluation

1. Freeze archive hash, schema, label meanings, duplicate policy, code version, rights decision and feature allowlist. Keep explicit 1–5 ratings; pre-register **rating >=4 as positive relevance** for top-K evaluation (a proposed mapping, not invented labels). Ratings 1–3 retain their observed ordinal meaning for any explicitly chosen rating task; absent/zero ratings are not negatives. No global future-based k-core pruning.
2. Use **global chronological boundaries**, reported in the actual-statistics section, with all equal timestamps on the same side. Conservative label availability is `max(DateSubmitted, DateModified)` for the final exported rating; unknown modification times require review/exclusion rather than a claim of historical certainty. Original submission cannot safely date a rating edited later. Never randomly split review rows.
3. Chronological next-new-recipe task: use first observable user–recipe interaction, resolve conflicting duplicate versions conservatively, and exclude a pair from novel-item validation/test if already observed in earlier history. Do this with time-aware processing, not by choosing a final/future rating for an earlier event. Retain repeat-preference evaluation separately if justified. Recompute final counts and cutoffs after the approved exclusions; current boundaries/counts are diagnostics, not locked artifacts.
4. Train on times before the validation boundary; tune on the middle interval. Before locked-test access, freeze the complete protocol and owner-approved thresholds. A permitted final refit may use train+validation only with a newly pinned artifact; test begins at its fixed boundary. No test labels, counts, vocabularies, item filtering based on future interaction volume or tuning enter fitting. The held-out interval spans 2014–2020; report year-by-year drift, and pre-register query timing/positive-label horizon before locking the evaluation. EDA here examines data quality and aggregate rating distribution; no model test scores were opened.
5. At each evaluation query use recipes published by that query time, lawful and quality-eligible with available content; exclude earlier user-seen items for the novel-item task. Apply the same candidate/filter policy to every method. Use the full eligible catalogue if practical; if sampled ranking is necessary, fix and publish candidate sets/seed/size and report it as sampled. Unobserved items are unknown relevance, not fabricated negative training labels.
6. Warm users have permitted earlier history; genuinely new users have none. Report users first appearing after each boundary, temporal unseen recipes, warm-user/new-item and new-user/new-item intersections separately. Add a pre-registered stable-hash user-disjoint cohort (hash user before seeing labels), with all their events excluded from parameter fitting. Report no-history and explicitly permitted support-history modes separately. Do not pool Food.com reviewer IDs with PlateCoach identities.
7. **Historical-content limitation:** publication dates exist but recipe ingredients/nutrients/keywords are final snapshots with no edit history. A publication cutoff alone cannot prove that current content existed at the historical event. Strict content-feature leakage-free certification therefore requires original versioned content/as-of snapshots or a defensible immutable-field audit. Until then, call any such experiment retrospective with snapshot leakage risk; an interaction-only as-of benchmark may avoid final content/aggregates but cannot establish unseen-item nutrition transfer. No currently qualified leakage-free deployable training split is claimed.

Proposed comparisons on identical candidates: seeded random; train-only observed-positive popularity (smoothed with train-only evidence); existing deterministic nutrition fallback when genuine request context exists; ingredient/category content similarity using only prior positive preferences; and a simple rights-cleared item/user bias or collaborative rating model as an offline reference. Only then compare a content-aware ranker capable of new-user/new-item transfer. No algorithm is selected as winner. Food.com lacks logged targets/restrictions, so do not fabricate them to make a nutrition baseline look measured on users; use a separately marked deterministic adversarial test fixture for the filter layer.

| Metric | Definition / required denominator |
|---|---|
| NDCG@10 | Binary relevance from held-out observed ratings >=4; DCG=sum(rel_i/log2(i+1)) through rank 10, divided by ideal DCG for eligible held-out positives. Pre-register any graded variant separately. Macro-average user results; exclude and count users without eligible positives rather than silently treating their IDCG=0 as success. |
| Recall@10 | Distinct eligible held-out positive recipes retrieved in top 10 / all eligible held-out positive recipes for that user/window. Report positive retention after candidate filtering. |
| HR@10 (existing primary contract) | Fraction of evaluable users with at least one eligible held-out positive in their top 10. Keep this contract alongside NDCG/Recall; absolute threshold and minimum practical gain remain unapproved. |
| Catalogue coverage | Distinct recommended recipe IDs / distinct candidates eligible for at least one query in that cohort; also report fraction of the full source catalogue and the approved serving catalogue addressable at all. |
| User/candidate coverage | Fraction of source/cohort users actually evaluable, queries producing any result, full-10 slate rate, candidate counts, cold-start proportions and quality/safety exclusions. Do not hide excluded users. |
| Nutritional constraint violations | Returned candidates failing any applicable deterministic calorie/macro budget, portion, allergen or dietary rule / returned candidates, plus affected-slate rate. Unknown required safety data count as ineligible, never as safe. Zero bypasses required in an adversarial fixture; absence of Food.com targets/restrictions makes actual user-level nutrition compliance unmeasurable here. No-target/no-eligible states reported separately. |
| Additional checks | Intra-list content diversity, long-tail/Indian-tag exposure, ordinal MAE/RMSE only for a separately defined explicit-rating task; runtime and artifact footprint after a legitimate fit. |

Use paired user-level bootstrap 95% confidence intervals for method differences with a fixed seed, and report distributions/cohort sample sizes. Repeat random seeds where stochastic methods require it. Ranking metrics are preference metrics under missing-not-at-random observational exposure, not causal utility, unbiased dislikes or nutrition efficacy. Metric thresholds, relevance mapping and cohort design require approval before locked-test scoring. No values for these metrics are invented or reported as measured.

## Disposition and next objective

The candidate is useful for investigating explicit taste preferences with source recipe linkage; it is not an India-complete nutrition catalogue, a calorie-target dataset or evidence of nutritional constraint satisfaction. **Hold training** pending original-source permitted-use evidence, definitive licence/version capture, row-level serving/quality policy, historical-feature availability and approved evaluation protocol. Do not request permissions automatically. No owner action is needed to reproduce this audit; future rights and model-acceptance decisions remain owner actions. Database development can continue independently without importing Food.com.

Next exact objective: finalize the per-use rights/provenance determination without outreach unless separately instructed, then approve a historical-content/serving qualification and label/split protocol before any experimental training export. If rights or historical suitability cannot be established, select another rights-cleared external interaction source. M0 remains incomplete, R-45 remains production-blocking and RG-01–RG-07 remain pending.

## Reproduction and verification

```powershell
backend/.venv/Scripts/python.exe scripts/qualify_foodcom.py --output data/qualification/foodcom-v1/run-01
backend/.venv/Scripts/python.exe scripts/foodcom_transfer_diagnostics.py --audit data/qualification/foodcom-v1/run-01
backend/.venv/Scripts/python.exe -m pytest backend/tests/test_foodcom_qualification.py -q
backend/.venv/Scripts/python.exe -m pytest backend/tests -q
```

Use a new output directory for a rerun; the audit refuses to overwrite an existing database. Random HMAC keys and gzip timestamps mean rerun artifact hashes can differ; source hashes, logical counts and definitions should remain stable. The audit uses the existing Python **3.11.6** environment and adds no dependencies. An initial repeated-join diagnostic run was cancelled for performance; the final sequential-pass diagnostic completed successfully and asserts consistency against the primary audit. Both scripts passed `py_compile`. No Supabase/frontend files were changed by this iteration. No dataset/model data are added to Git. `git check-ignore` confirmed the raw ZIP, SQLite audit, recipe projection and HMAC key are ignored; `git ls-files data` returned no tracked data files.

Parser checks: **10 passed** after correcting an overescaped test literal in the initial test run (initial result 1 failed/9 passed). Full backend suite: **83 passed, 1 skipped, 1 existing deprecation warning**. Additional actual-data checks confirmed aggregate/rating/split counts agree and all 522,517 generated recipe rows exclude the named author/review/aggregate fields; `verification.json` records checks and code hashes outside Git. These checks validate parser/numeric/date semantics and existing backend behavior; they do not validate licence rights, historical content or nutritional correctness. SQL runtime/RLS checks remain outside this task. `git diff --check` on the tracking documents still reports Markdown trailing spaces and EOF blank lines in the existing diff; it is not claimed clean, and unrelated historical formatting was not normalized.

Initial Git inspection failed with `fatal: detected dubious ownership in repository at 'C:/Users/sinha/OneDrive/Desktop/_Hub/PROJECTS/platecoach'`, owner `BUILTIN/Administrators`, current user `LAPTOP-S8DFKT32/sinha`. A command-scoped `-c safe.directory=...` then read branch `fresh-main` and the many existing modified/untracked paths. Global Git configuration was not changed, no cleanup/staging/reset occurred, and existing work was preserved.
