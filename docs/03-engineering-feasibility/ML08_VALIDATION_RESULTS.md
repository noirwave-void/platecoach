# ML-08 — bounded model improvement and personalization

**2026-11-29 · Decision: NO-GO for nomination to final evaluation.** The completed bounded revision improves unseen-food error, but neither prediction nor personalization reaches the unchanged two-point practical-improvement target against the strongest applicable baseline. No further tuning was initiated. Final tests remain locked; production promotion remains unauthorized.

## Fixed scope and reproducibility

The owner authorized a validation-only revision. [ML08_PROTOCOL_AMENDMENT.json](ML08_PROTOCOL_AMENDMENT.json) was finalized before the first real revised fit; SHA-256 `40cd09afd1a42b98bec9c7acf4e0bc95af8fc575f545a26f51edb63b70f07118`. It preserves original protocol SHA-256 `6bad6c21bd8ed726c633f260eac3f6179c92d4e1021c57672d66ea9e8c248849`, ML-07 source/splits/artifacts and Restrain source SHA-256 `1f5c9f5015aa5709dae8dcbba1178b1e4fb4500b8a940f0aa60eb6b308b7edd1`. Source/licence/consent/exposure evidence hashes were rechecked. Nothing was acquired or requalified.

Training uses 13,068 human ratings on 399 source foods. Existing validation cells remain 2,040 unseen-food, 1,664 unseen-participant and 269 both-unseen ratings. 4,459 test/cross-holdout rows are skipped before label JSON decoding. No test prediction/performance is computed. No first-party, clinical, psychological, body-weight, workout or recovery features enter any model.

The bounded grid is **24 ridge + 4 Elastic Net + 6 residual-bias variants = 34 shared candidates**. The CG reference repeats one identical mathematical ridge configuration solely to audit the solver; it is not another searched candidate. Representation/regularization settings were not expanded after results. ML-07 global mean, category mean and rating-bias JSON artifacts are reused without refitting. The ML-08 pre-fit manifest records authorization, amendment, code/input hashes and Python version. Models and predictions remain Git-ignored at `data/ml08/restrain-validation-v1/`.

Attribution remains Randle, Duarte, Maizey, Tzavella, Adams and Chambers (2022), Restrain Food Database, OSF wsqyn/drvms, CC BY 4.0; adaptations comprise minimized/pseudonymized projections, transforms, splits and experimental fitting. Public model distribution is not authorized. No Supabase, database, frontend, paid service or unrelated application work occurred.

## Optimization and representations

TF-IDF vocabulary/document frequencies are learned on **unique training foods only**, not all items or validation interactions. Word features are lowercase unigrams/bigrams; character features are padded-name 3–5 grams. IDF is log((1+n)/(1+df))+1. Each family is L2-normalized, with equal family weights when concatenated; categories are training-only one-hot source SubCategory. Empty/unsupported vectors explicitly fall back to the training mean. No ingredient, cuisine, preparation, nutrition or catalogue identity is inferred from tokens.

Ridge now fits a free, unpenalized intercept by weighted centering and solves the positive-definite dual system. Identical food feature rows are aggregated with exact rating counts/means; their within-food residual variance is retained in the objective. This is an exact squared-loss reduction, not fabricated or replacement training labels. Cholesky and bounded conjugate gradient solve the same ridge problem. Elastic Net uses cyclic coordinate descent, a free intercept, a 2,000-sweep cap and an absolute KKT tolerance of 1e-6. Bias augmentation learns training-only regularized residual user/item effects; unavailable IDs have zero offsets. It is a source benchmark, not an assumed identity bridge to PlateCoach users/foods.

All 34 shared candidates met their declared convergence rule. Ridge maximum KKT residual across the 24 fits was 2.29e-14 (tolerance 1e-7). The CG audit converged in 17 iterations; its maximum prediction difference from Cholesky was 5.91e-9, versus the 1e-5 bound. Both reference objectives were 524.9124762893. This resolves ML-07's incomplete numerical convergence; it does not by itself certify a useful predictor.

| Selected optimizer / family | Convergence detail | Training objective | Fit seconds |
|---|---|---:|---:|
| word_category-elastic-0.001-0.8 | KKT 9.94e-07; iterations 1820 | 480.486933 | 5.805 |
| word_category-ridge-0.001 | KKT 6.35e-15; direct factorization | 495.172195 | 2.869 |

Elastic Net required 80–1,820 sweeps (maximum permitted 2,000); its worst KKT residual was 9.94e-07, within 1e-6. Residual-bias stages converged in 18–20 sweeps to maximum parameter change <=1e-7. All ridge/Elastic objective values, parameter counts, nonzero coefficients and timings are in the grid artifact. Bias-stage isolated timing was not instrumented. A read-only post-fit verification computes its exact sum-loss/L2 objective from saved parameters; the selected stage is 5,482,054.356545 (half sum squared residuals plus half penalty times squared bias norms). This sum objective uses a different normalization from the content objective and is not directly comparable. All six bias objectives are in `verification.json`.

Shared ridge fits took 2.844–5.062 seconds each; Elastic Net 0.323–5.805. Total run time was 172.21 seconds, including all fits, validation, calibration and uncertainty. Selected pure model inference was 0.0414 ms/item; augmented model 0.0435 ms/item. These are warm local in-process measurements including TF-IDF computation, excluding application/network overhead. Saved model sizes are 56,888 and 253,607 bytes respectively.

Resolving convergence is not itself a generalization result. ML-07 also used different binary features and a fixed intercept, so the observed accuracy change cannot be attributed solely to more accurate optimization. Objective values across different penalties/families are not directly comparable evidence of generalization. Selection uses unchanged unseen-food validation MAE, excluding non-converged fits.

## ML-07 versus ML-08

All following MAE/RMSE values are participant-macro, in the original 0–100 Taste scale. Event-micro and food-macro errors remain in the machine-readable artifacts.

| Model | Unseen-food MAE | RMSE | Change vs ML-07 best content MAE |
|---|---:|---:|---:|
| ML-07 global mean | 27.5656 | 28.6263 | — |
| ML-07 category mean | 27.0515 | 28.1205 | — |
| ML-07 rating bias (reused) | 26.4065 | 27.4546 | — |
| ML-07 binary name only | 27.0298 | 28.0972 | — |
| ML-07 binary name + category | 26.8862 | 27.9407 | — |
| ML-08 best pure: word/category Elastic Net | 26.4511 | 27.5821 | 0.4351 lower |
| ML-08 best overall: word/category ridge + bias | 25.3141 | 26.3688 | 1.5721 lower |

The best augmented model uses ridge lambda 0.001 plus training-only residual bias estimates; the best pure model uses Elastic Net lambda 0.001 and L1 ratio 0.8. Their selection was by unseen-food validation MAE, not by final-test outcomes. The two-point condition is measured against the strongest applicable baseline, **not** against the weaker global mean or the previous weaker content model.

| Representation (best ridge lambda 0.001) | Training dimensions | Supported unseen-food names | Unseen-food MAE |
|---|---:|---:|---:|
| word | 819 | 47/62 | 26.7554 |
| char | 6479 | 62/62 | 26.9385 |
| word_char | 7298 | 62/62 | 26.8565 |
| category | 10 | 62/62 | 27.0527 |
| word_category | 829 | 62/62 | 26.5093 |
| word_char_category | 7308 | 62/62 | 26.5753 |

Character features increase nonempty unseen-food coverage from 47/62 to 62/62, yet do not beat word TF-IDF accuracy. Known term fractions are 49.26% for word unigram/bigram features and 75.05% for character grams. Category presence gives full nonempty source coverage but requires independently compatible metadata at production inference. Nonempty orthographic coverage is not proof of semantics or canonical food identity. Completely empty/unknown vectors fall back to training mean 56.0797; no nutrient or preference evidence is invented.

## Validation dependence and selection risk

The best augmented model improves unseen-food MAE over rating bias by **1.0924 points**. Exposure-block 95% CI is **[0.6033, 1.5991]**; the ML-08 familywise sensitivity interval is **[0.2139, 1.9765]**. This is evidence of an improvement on reused validation data, but its point gain is below **2.0**. The best pure content model does not beat rating bias on this cohort (MAE 26.4511 versus 26.4065).

Bootstrap resamples whole exposure blocks, preserving participant-weighted paired errors, with 10,000 draws and seed 23. Source blocks remain the same 52 disconnected ten-food components. The unseen-food cohort contains 39 of those blocks. Supplemental participant and canonical-food-group intervals are stored separately, with food-group weighting explicitly a different estimand. These intervals do not prove generalization to unseen exposure blocks: the approved data split is participant-/food-disjoint, not block-disjoint.

The amendment counts 34 shared candidates and 160 forecast/calibration settings across the two fixed support panels: Bonferroni alpha=0.05/194 is a sensitivity analysis for this ML-08 family. Extreme adjusted bootstrap quantiles rely on very few tail draws and should not be treated as precise confidence guarantees. Neither this adjustment nor a positive interval erases adaptive reuse of validation across ML-05–08. Models were not refitted on validation, the threshold was not lowered, and no ranking negatives were manufactured.

| Validation cohort | ML-07 rating bias MAE | ML-08 pure MAE / RMSE | ML-08 augmented MAE / RMSE | Augmented gain vs strongest applicable baseline, block CI |
|---|---:|---|---|---|
| validation_food | 26.4065 | 26.4511 / 27.5821 | 25.3141 / 26.3688 | 1.0924 [0.6033, 1.5991] |
| validation_user | 27.8585 | 27.8125 / 31.5626 | 27.7694 / 31.5769 | 0.0891 [0.0023, 0.1755] |
| validation_both | 29.0287 | 27.7554 / 28.6315 | 27.8434 / 28.6967 | 0.8096 [0.3289, 1.3078] |

The strongest reference for both-unseen is category mean (28.6529), not rating bias (29.0287). The augmented model's unseen-person gain is only 0.0891 and its ML-08 familywise sensitivity interval includes zero. Both-unseen gain is 0.8096, also below two points and not robust to the multiplicity sensitivity. All cohort MAE/RMSE block confidence intervals and supplemental participant/food-group intervals are preserved locally.

## Matched-query personalization ablations

All bases—including the original statistical baselines—receive identical support/query partitions, residual methods, shrinkage and kernel representation. Query labels are used only for evaluation; no query rating enters an individual offset or similarity correction, and shared weights never update. The primary shrinkage is fixed at 5; strengths 1 and 10 are sensitivity settings, not substitutes chosen after seeing a favorable query outcome. Zero support returns the base prediction. Missing feature support returns the base population fallback rather than inventing personal evidence.

Panel 3 preserves the original ML-07 three-support query panel (205 people, 979 queries). Panel 5 requires five support ratings **plus at least three remaining queries**; all five support foods are permanently excluded from every query condition, including zero/one/three support. It contains 111 people and 407 queries; 108 validation participants are excluded. Do not compare the two panels' scores as if they were the same people/foods.

| Fixed query panel | Model / method (shrinkage 5) | Support 0 MAE | Support 1 | Support 3 | Support 5 |
|---|---|---:|---:|---:|---:|
| Panel 3 | Rating bias / offset | 27.5774 | 27.3663 | 26.6929 | — |
| Panel 3 | ML-08 pure / offset | 27.5677 | 27.3307 | 26.6371 | — |
| Panel 3 | ML-08 augmented / offset | 27.5232 | 27.2775 | 26.6052 | — |
| Panel 3 | ML-08 augmented / similarity | 27.5232 | 27.5029 | 27.3137 | — |
| Panel 5 | Rating bias / offset | 27.1198 | 26.8336 | 26.1882 | 26.1783 |
| Panel 5 | ML-08 pure / offset | 27.1518 | 26.8645 | 26.2185 | 26.2082 |
| Panel 5 | ML-08 augmented / offset | 27.1041 | 26.7866 | 26.1775 | 26.1336 |
| Panel 5 | ML-08 augmented / similarity | 27.1041 | 27.0370 | 26.9716 | 26.7864 |

The same panels contain all global/category-mean and rating-bias calibration results, RMSEs and strengths 1/10 sensitivities in `validation_results.json`; no favorable sensitivity replaces the predeclared strength 5. Panel-5 three-support and five-support differences use the exact same 407 queries.

The regularized offset is more useful than similarity weighting here, but most of the gain is also available to equally calibrated baselines. For example, three-support augmented-content offset calibration gains **0.0877** over equally calibrated rating bias, block 95% CI **[−0.0136, 0.2027]**. Its improvement over its own zero-support model is 0.9180, still below two points, with selection-adjusted sensitivity including zero. Five-support gain versus equally calibrated rating bias is **0.0448**, CI **[−0.1720, 0.2800]**. This is not evidence of a useful new personalization advantage.

The ML-07 best three-support name/category calibration MAE was 28.2980; ML-08's augmented offset gives 26.6052 on the same query panel, an improvement of 1.6928. But a fair current comparator with the same support improves to 26.6929, leaving only the 0.0877-point advantage above. Comparing against an uncalibrated or weaker baseline would overstate the learned model benefit.

## What limits performance?

| Source category, unseen-food cohort | Rows | ML-07 best content MAE | ML-08 augmented MAE |
|---|---:|---:|---:|
| Bakery (savoury) | 102 | 26.2339 | 25.2739 |
| Bakery (sweet) | 457 | 27.0227 | 25.1584 |
| Biscuits | 205 | 24.7312 | 23.4041 |
| Confectionery | 272 | 29.5561 | 26.9195 |
| Desserts | 27 | 25.1715 | 22.3357 |
| Fruits | 72 | 25.3054 | 22.6250 |
| Savoury snacks | 121 | 31.5492 | 30.4626 |
| Takeaway (chain) | 214 | 26.8352 | 25.1570 |
| Takeaway (generic) | 371 | 26.8441 | 25.7879 |
| Vegetables | 199 | 27.3544 | 26.3720 |

Category gains are heterogeneous and sample sizes differ: dessert has only 27 query rows. Details are diagnosis, not a new category-specific tuning search. Converged ridge and Elastic Net remove numerical nonconvergence as the main explanation. Character coverage improves while accuracy does not, so simple vocabulary presence is not the remaining key bottleneck. Known-user residual effects help more than richer spelling features; matched-user offsets help baselines almost as much as content models.

Selected pure content training MAE is 26.0330 versus unseen-food 26.4511; augmented training MAE is 23.5160 versus 25.3141. The larger augmented gap is consistent with fitting source-specific user/item effects. Cohort compositions differ, so this is diagnostic rather than an unbiased estimate of overfitting. Increasing character/category ridge regularization from 0.001 to 1 worsens training MAE from 26.3853 to 28.3670 and unseen-food MAE from 26.5753 to 27.5317, consistent with underfitting at stronger shrinkage. All six ridge representation winners sit at the predefined weakest penalty; this boundary result does not authorize extending the grid. These observations cannot disentangle capacity, missing descriptors and genuine preference variation.

The primary evidence points to **limited individual preference information and weak semantic/context features**, compounded by the disconnected exposure design. Dataset size is a secondary constraint: 13,068 training ratings correspond to only 399 unique food designs, and the five-support panel has only 111 usable people. Within-food training rating SD is 30.54 VAS points, showing large individual disagreement. This is not proof of erroneous labels or irreducible noise: genuine person/context differences remain unobserved. Both tested shared model families are linear; nonlinear capacity is not ruled out, but the resolved optimizer and broader character coverage did not deliver the target. No automatic new capacity/tuning search follows this result.

The strongest unseen-food result is conditional on existing source participants with training history, because its augmented user offsets can be available there. In unseen-person and both-unseen cohorts those source-user offsets are unavailable and correctly default to zero. A new PlateCoach user does not inherit another person's source ID; personalization requires their own permitted explicit evidence. Shared feature overlap is not verified food/portion identity. Source categories are not yet a reviewed USDA category mapping, Indian-food performance is unmeasured, and nutritional/allergen eligibility remains independent of taste regression.

## Artifacts, tests and decision

```powershell
$env:PYTHONPATH='backend/src'
backend/.venv/Scripts/python.exe -u -m platecoach_ml.train_ml08 --output data/ml08/<new-directory>
backend/.venv/Scripts/python.exe -m platecoach_ml.diagnose_ml08 --experiment data/ml08/<new-directory>
backend/.venv/Scripts/python.exe -m platecoach_ml.verify_ml08 --experiment data/ml08/<new-directory>
backend/.venv/Scripts/python.exe -m pytest backend/tests/test_ml08.py backend/tests/test_ml07.py backend/tests/test_ml06.py backend/tests/test_ml05.py backend/tests/test_foodcom_qualification.py backend/tests/test_recommendation_pipeline.py backend/tests/test_nutrition_domain.py -q
```

New implementation is confined to `revised_content.py`, `train_ml08.py`, `diagnose_ml08.py`, `verify_ml08.py` and `test_ml08.py`, plus the amendment/report/tracking records. No new dependency was installed; fitting and resampling use Python 3.11.6 stdlib. `pre_fit_manifest.json`, all 34 model JSONs, `validation_results.json`, selected predictions, both support-panel prediction files, supplemental diagnostics, `verification.json` and `run_manifest.json` remain ignored. Reloaded models retain original-scale predictions; source and ML-07 artifacts are checksum-pinned. Full JSON artifact hashes can vary across reruns because fit timings are recorded; numeric parameter hashes exclude timing metadata in the verification record.

Executed verification passes all original/ML-08 manifest hashes, pre-fit code hashes, unchanged protocol/split inputs, 34 model export/load checks, 7,946 selected-model prediction round trips and metric recalculations. All 25 primary panel-3 settings use identical 979 query events matching ML-07; all 35 primary panel-5 settings use identical 407 events. It performed zero refits and skipped the same 4,459 holdout rows before decoding. `verification.json` separately hashes supplemental diagnostics created after the original run manifest.

**Automated tests: 43 focused tests passed.** New checks cover training-only IDF, character coverage, exact Cholesky/CG agreement, free-intercept/KKT convergence, Elastic Net, source fit guards, serialized predictions, unsupported fallback, calibration immutability/query-label independence and equality of aggregated versus individual-rating objectives/gradients. Existing final-test decoding, split and nutrition eligibility tests remain passing. No application/database suite was run in this ML-only increment.

**NO-GO for nomination to final evaluation.** The bounded experiment produced better models but missed the fixed practical target and did not establish a new personalization advantage. Preserve the run and stop tuning. The evidence supports a project decision about whether richer nonclinical food/context descriptors or broader within-person cross-block preference evidence are attainable under existing rights and constraints. This does not initiate data collection, another discovery cycle, model tuning, final-test evaluation or deployment. No further owner action is needed to finish ML-08; M0/R-45 and release gates are unchanged.
