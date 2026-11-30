# ML-07 — first real Restrain model training

**2026-11-29 · Local experimental fitting and validation only.** The owner explicitly approved Restrain and the ML-06 experimental protocol in the ML-07 request. The final test sets remain locked. No Food.com/Japanese/first-party data were trained on, no production/model-distribution permission is inferred and no application/database/frontend work occurred.

## Authorization, data and execution

The approval is recorded in [ML07_TRAINING_AUTHORIZATION.json](ML07_TRAINING_AUTHORIZATION.json). The unchanged approved protocol has SHA-256 `6bad6c21bd8ed726c633f260eac3f6179c92d4e1021c57672d66ea9e8c248849` and original ID `ML06-RESTRAIN-v1-PROPOSED`; its filename/status were preserved as history, with the separate owner record supplying approval. `pre_fit_manifest.json` was written before the first actual fit.

Verified source: primary Restrain CSV SHA-256 `1f5c9f5015aa5709dae8dcbba1178b1e4fb4500b8a940f0aa60eb6b308b7edd1`; catalogue `10fa9ae16fdde2b4d2c1c8464e72632fbbfa47f9e7011a40cdbd9c7eba9a65d9`. The archived dataset/component licence, consent template, exposure metadata and minimized ML-06 artifacts matched their recorded checksums. No new rights/consent conflict was found relative to the accepted disposition. Dataset-level CC BY 4.0 attribution/change notices and personal-data/asset exclusions remain in force; local experimental model use is separate from public distribution or production deployment.

Attribution: Randle, Duarte, Maizey, Tzavella, Adams and Chambers (2022), Restrain Food Database, OSF wsqyn/drvms, CC BY 4.0. Changes comprise pseudonymization, minimized fields, fixed splits and experimental parameter fitting; no endorsement is implied. Original image licence variants and demographic/clinical columns are excluded.

The existing `data/ml06/qualification-v4/` data were reused without discovery or preprocessing reruns. Fit uses **13,068 training ratings only**. Validation cells contain **2,040 unseen-food**, **1,664 unseen-participant** and **269 both-unseen** ratings. The original Taste target remains 0–100 with zero a valid observation. No labels, negatives, timestamps, composition values or canonical food mappings were invented.

`read_validation_only` checks the partition marker before JSON decoding. It skips 4,459 test/cross-holdout rows without decoding their label payloads; source-file hashing is not test evaluation. Group assignments, user/food disjointness, duplicate absence and single-block participant membership were checked. The supplied 52 ten-food exposure blocks are preserved; none is a learned feature. Name vocabulary and parameters are fitted exclusively on training items/ratings. Categories use only the approved source SubCategory; an explicit name-only ablation measures operation without that category input.

## Measured validation results

| Model | Unseen-food MAE | RMSE | Unseen-person MAE | RMSE | Both-unseen MAE | RMSE |
|---|---:|---:|---:|---:|---:|---:|
| Global mean | 27.5656 | 28.6263 | 29.3269 | 32.7966 | 29.0287 | 29.9339 |
| Category mean | 27.0515 | 28.1205 | 29.1322 | 32.7003 | 28.6529 | 29.5175 |
| Regularized rating bias | 26.4065 | 27.4546 | 27.8585 | 31.5417 | 29.0287 | 29.9339 |
| Name-only regression | 27.0298 | 28.0972 | 28.8732 | 32.4004 | 28.4734 | 29.3768 |
| Name + category regression | 26.8862 | 27.9407 | 28.8887 | 32.4199 | 28.2935 | 29.1622 |

Cohort sizes: unseen food 2,040 rows / 1,275 participants / 62 food IDs; unseen person 1,664 / 219 / 393; both unseen 269 / 174 / 58. These denominators are not independent ratings. Source split seed remains `ml06-v1`.

Both content variants selected lambda 0.01 from the approved [0.01, 0.1, 1.0] grid, using unseen-food validation MAE. Fixed settings: 100 batch-gradient steps, step size 0.5, normalized binary features, fixed training-mean intercept, L2 penalty; no model refit on validation. Bias uses regularization 10 and 10 coordinate-descent iterations; category-mean shrinkage is 10. Five retained family models and six content-grid checkpoints correspond to nine distinct real fits. Total fit time was 41.66 seconds; full run including uncertainty and I/O was 329.39 seconds (5 min 29 sec).

**Conclusion:** The best content model does not beat rating bias on unseen foods (26.8862 versus 26.4065), and its 0.1653-point gain over the strongest statistical mean baseline is below the approved two-point practical target. Neither content model meets the intended useful-improvement condition. This is a valid negative/limited experimental finding, not a reason to change labels or open the final test.

MAE and RMSE tables use participant-macro aggregation: compute each person's mean absolute error and root mean squared error, then average people equally. Machine-readable output also includes event-micro MAE/RMSE and food-macro MAE. For the selected name+category model on unseen foods, event-micro MAE/RMSE are 27.2329/31.7498; rating bias has 26.7843/31.3213. These differ from participant-macro aggregation because people contribute unequal numbers of query ratings. The original VAS unit is retained throughout. These are validation-selected exploratory estimates; they do not establish confirmatory test success.

## Uncertainty and rating-block dependence

Each reported interval uses 10,000 seeded percentile bootstrap draws (seed 23). Participant resampling targets the approved participant-macro endpoint. Additional resampling of whole exposure blocks preserves all participants within each selected block, weighting their scores by participant count. Paired model-minus-reference comparisons use exactly the same query events and baseline-minus-model errors, so positive gain means improvement. Canonical food-group resampling supplies a secondary **food-macro** estimand; it is not mislabeled as participant-macro uncertainty. Leave-one-block-out effect ranges are reported without refitting.

| Name + category endpoint | Point | Participant 95% CI | Exposure-block 95% CI |
|---|---:|---|---|
| Unseen-food MAE | 26.8862 | [26.1134, 27.6750] | [25.9632, 27.8800] |
| Unseen-person MAE | 28.8887 | [27.7832, 29.9967] | [27.6265, 30.2003] |
| Both-unseen MAE | 28.2935 | [26.0993, 30.4991] | [26.0405, 30.4270] |
| Gain vs rating bias, unseen food | -0.4797 | [-0.8443, -0.1209] | [-0.9515, 0.0210] |
| Gain vs category mean, unseen food | 0.1653 | [0.0595, 0.2730] | [-0.0215, 0.3942] |

The unseen-food cohort covers 39 exposure blocks and 60 canonical food-name groups. Food-group macro gain versus category mean is 0.1484, 95% CI [−0.0490, 0.3856]; this uses a different weighting from participant macro. Leaving out one observed block at a time gives participant-macro gains of 0.0824–0.1929 over category mean. Full MAE/RMSE intervals and paired comparisons for every model/cohort are in `validation_results.json`. The wider dependence-aware intervals remove the apparent certainty suggested by participant-only resampling.

The split is participant-/food-disjoint as approved, but not exposure-block-disjoint: training and validation can share an exposure block. Cluster intervals and blockwise errors account for dependence; they do not prove prediction of a completely new exposure block. A future block-disjoint experiment would need a separately specified protocol and must preserve this run's locked tests. Multiple validation hyperparameter/calibration choices make these intervals exploratory rather than selection-adjusted significance tests.

## Personal feedback calibration

Support is selected by the fixed food-key hash, never its ratings. For validation users, three observed train-food support ratings are removed from the query set; all shared weights remain unchanged. The eligible sample is 205 participants / 979 query ratings, with 14 participants excluded for insufficient support/query observations. Zero-history and calibrated metrics are compared on the **same** queries. A three-support-rating mean is included as a simple personal statistical comparator. No first-party PlateCoach data or shared-model update is involved.

| Matched 205-user / 979-query calibration cohort | MAE | RMSE |
|---|---:|---:|
| Name-only regression: zero support | 28.5348 | 31.9022 |
| Name-only regression: three support ratings | 28.5375 | 31.9038 |
| Name + category regression: zero support | 28.5662 | 31.9254 |
| Name + category regression: three support ratings | 28.2980 | 31.7148 |
| Mean of three support ratings | 29.3449 | 33.7141 |

Name-only selected feedback shrinkage 10; name+category selected 1, using only validation queries. Name+category gain over its identical-query no-support version is **0.2682**, participant 95% CI [−0.1392, 0.6708], exposure-block CI [−0.1383, 0.6724]. It fails the proposed two-point personalization condition and the positive-lower-bound criterion. Gain versus the three-support mean is 1.0469, but the exposure-block CI [−0.4221, 2.6343] includes no improvement. No personalization success is claimed.

| Support ratings, same fixed query set | Name-only MAE | Name + category MAE |
|---|---:|---:|
| 1 | 28.5368 | 28.5809 |
| 2 | 28.5368 | 28.4169 |
| 3 | 28.5375 | 28.2980 |

The smaller-support rows use nested subsets of the original three support foods and never move support labels into the queries. They are sensitivity diagnostics, not extra shared-model fits.

## Error and generalization diagnosis

- **Coverage:** Name-only has 450 training features; only 47/62 unseen validation foods have a nonempty known vector, with known-token fraction 0.6769. Name+category has 460 features and 62/62 nonempty vectors (known-token fraction 0.7813), because source categories are known. Across all three validation cells, name-only has 553 rows with no known features. Unknown/empty inputs return the actual training mean **56.0797**, rather than inventing a preference.
- **Feedback reach:** Only 40/979 name-only queries and 266/979 name+category queries have nonzero vector similarity to any support food. The sparse, disconnected stimulus design and exact token representation limit inference-only personalization.
- **Overfitting/underfitting:** Rating-bias training MAE is 23.7481 versus 26.4065 on unseen foods and 27.8585 on unseen participants, illustrating the loss of source ID information at cold start. Content training MAE is approximately 27.8154 for both selected variants. Their slightly lower validation-food error is not proof of no overfitting, because cohort food mixtures differ. Larger L2 penalties move predictions toward the mean and worsen validation error; the best lambda is at the lower grid boundary. Training-gradient norms after the approved fixed 100 steps are 0.3110 (name-only) and 0.2623 (name+category), so numerical convergence was **not** demonstrated. Limited capacity/coverage and incomplete optimization are plausible causes; no unapproved extra optimization/refit was performed.
- **Block variation:** Name+category unseen-food blockwise MAE ranges 21.2061–37.6901 across the 39 represented exposure blocks. Blocks contain different foods, so this is heterogeneity, not a demographic explanation. There is no held-out-block predictive claim.

| Unseen-food source category | Rows | Name-only MAE | Name + category MAE |
|---|---:|---:|---:|
| Bakery (savoury) | 102 | 26.4353 | 26.2339 |
| Bakery (sweet) | 457 | 27.1775 | 27.0227 |
| Biscuits | 205 | 24.6404 | 24.7312 |
| Confectionery | 272 | 29.0714 | 29.5561 |
| Desserts | 27 | 25.2657 | 25.1715 |
| Fruits | 72 | 26.5731 | 25.3054 |
| Savoury snacks | 121 | 30.8636 | 31.5492 |
| Takeaway (chain) | 214 | 27.0966 | 26.8352 |
| Takeaway (generic) | 371 | 27.0738 | 26.8441 |
| Vegetables | 199 | 27.9020 | 27.3544 |

Category effects are not uniformly favorable: source savoury snacks and confectionery remain difficult, while fruit improves with source-category information. Dessert has only 27 validation rows. These categories are not nutrient guarantees or verified India-relevant coverage. Complete category/block denominators and RMSEs are preserved in the machine-readable results.

Content regression learns coefficients on fixed binary name/category features; it is genuine supervised fitting, not a claimed learned neural embedding or a deterministic rule presented as ML. Name-only inference requires no source user/food identity. Rating-bias IDs are a benchmark: unknown user/item offsets fall back to zero and cannot support a production claim for unseen identities. No-input/unseen-token content inference returns the training mean; this is a preference prior, not a personalized or nutrition-safe recommendation.

The source is UK food-image taste judgments from a selected ten-food task. Its observed preference variability does not establish consumed foods, nutritional suitability or Indian food behavior. Category metadata available in Restrain is not yet a verified USDA category mapping. Lexical overlap is not canonical identity, recipe/portion equivalence or production transfer. Nutritional/allergen/eligibility checks remain independent; regression does not alter deterministic nutrition values or reverse exclusions. This run makes no ranking claim using unrated foods, and computes no unsupported negative-preference metrics.

## Reproduction, artifacts and tests

```powershell
$env:PYTHONPATH='backend/src'
backend/.venv/Scripts/python.exe -u -m platecoach_ml.train_restrain --output data/ml07/<new-run-directory>
backend/.venv/Scripts/python.exe -m platecoach_ml.diagnose_restrain --experiment data/ml07/<new-run-directory>
backend/.venv/Scripts/python.exe -m pytest backend/tests/test_ml07.py backend/tests/test_ml06.py backend/tests/test_ml05.py backend/tests/test_foodcom_qualification.py backend/tests/test_recommendation_pipeline.py backend/tests/test_nutrition_domain.py -q
```

The runner rejects existing output directories, altered source/artifact/protocol checksums, other datasets and scope beyond validation. Private JSON model artifacts, prediction records, grid results and manifests live under ignored `data/ml07/restrain-validation-v1/`. JSON reload predictions were checked against runtime predictions. Artifact/attribution restrictions remain local-only. No fitted data/model rows were added to Git.

New files: `backend/src/platecoach_ml/train_restrain.py`, `diagnose_restrain.py`, `backend/tests/test_ml07.py`, the authorization record and this report. `ContentRidge.vector` now sorts its feature keys for deterministic floating-point accumulation. No dependency was installed; Python 3.11.6 standard library performs fitting/bootstrap. The environment records pytest 9.2.0 and requests 2.34.2, with no NumPy training dependency.

**Tests:** 38 focused ML/domain tests passed before real fitting. They cover approval/split guards, source scales, blocked test decoding (using an invalid test-label payload), participant-macro and clustered metric math, matched-query comparisons, model serialization, unknown-input fallback and independent eligibility behavior. The model code has not been changed during fitting. The post-fit diagnostic computes training gradients/coverage only and performs no refits or final-test evaluation. SQL/application integration tests were not invoked in this ML-only task.

## Recommended next iteration

Keep final tests locked and retain rating bias as an experimental source benchmark, not a deployable catalogue ranker. Prioritize a revised validation-only protocol for (1) convergence-controlled ridge fitting with an explicitly fitted intercept and training-objective checks, (2) train-only character/subword or carefully reviewed food-name normalization to improve unseen-token coverage, and (3) an inference-only shrunken user residual/intercept as a fair personalization baseline before more complex kernels. Reuse these data/splits; do not start another dataset search or manufacture mappings. A later block-disjoint study would be a separate sensitivity protocol, not a retroactive rewrite of this run.

Local experimental fitting was authorized and completed. **No model promotion, final-test opening, production transfer or clinical/nutrition efficacy claim is justified by these results.** No owner action is needed to finish this completed increment. The next requested model-development increment should explicitly pin any changed optimizer/features/protocol before fitting. M0/R-45 and all unrelated release gates remain unchanged.

