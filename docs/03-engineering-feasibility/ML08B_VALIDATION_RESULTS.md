# ML-08B — Food.com local experimental models

2026-11-29. **GO for the completed owner-authorized local research experiment; NO-GO for nominating the current models to final evaluation or product use.** Larger/richer source data gives a small cold-population content signal, but the tested models do not establish a useful individual-personalization improvement over properly calibrated baselines. No ML-09 fitting was initiated.

## Authorization, evidence and preserved inputs

The owner explicitly asserted acquisition of local-use rights during this run. [The assertion record](ML08B_OWNER_LOCAL_RIGHTS_ASSERTION.json) distinguishes that statement from an independently inspected grant; no further rights permission is requested here. Commercial use and public model distribution remain unapproved. The earlier [experimental disposition](ML08B_EXPERIMENTAL_DISPOSITION.md) and [protocol](ML08B_PROTOCOL.json) were pinned before any fitting and were not retroactively rewritten. Protocol SHA-256 `71c074f5c4813a446c75f59b5c689b3beae3cb86913a33acf0c0f714643a987e`; disposition SHA-256 `d7931370428f0904078451bea7801e8ff0544fd391d2ac7167b36cb4cf5389cb`.

Reused existing ML-05 partitions and quarantines: **522,517 raw recipes; 1,324,349 structurally valid interactions; 1,059,479 train; 132,435 validation; 132,435 locked test**. All original artifact hashes are unchanged. No download, old EDA or partition regeneration occurred. The existing raw recipe CSV was streamed solely to add absent name/preparation fields to the experimental feature projection, joined to the existing audited ingredient/nutrient projection through the retained HMAC namespace. No recipe IDs were equated with USDA identities. Archive SHA-256 `fa7910c9591997641448147809faa21b4bba539c01225fda2ab6b315b5f7527d`.

Strict experiments use interactions only, frozen before `2011-10-16T08:57:32+00:00`; validation ends before `2014-02-02T19:11:54+00:00`. Snapshot experiments reuse the existing quality-accepted set: **518,343 recipes; 1,051,044 training and 131,172 validation interactions**. Snapshot pruning is not presented as historically available eligibility. Strict and snapshot comparisons use different rows and must not be interpreted as a controlled content ablation across views. Within each view all models use identical histories/validation rows. Final tests were hashed for integrity only, never decoded, predicted or scored. All Restrain manifests and model/result hashes were verified before and after this experiment.

## Actual model comparisons

Stars retain their original **1–5** scale. MAE/RMSE below weight observed events equally; participant-macro MAE/RMSE weight people equally. Model selection was predefined on participant-macro validation MAE. Food.com errors are not directly compared with Restrain 0–100 VAS errors; the old two-point VAS threshold is not rescaled or reused as a Food.com acceptance threshold. No new practical success threshold is claimed after observing results.

### Strict temporal interaction-only validation (132,435 rows)

| Model | Event MAE | Event RMSE | Participant-macro MAE | Participant-macro RMSE |
| --- | --- | --- | --- | --- |
| global_mean | 0.511680 | 0.750237 | 0.605288 | 0.621446 |
| rating_bias | 0.448136 | 0.724373 | 0.563163 | 0.582390 |
| matrix_factorization | 0.448118 | 0.724382 | 0.563154 | 0.582387 |

### Snapshot-limited content validation (131,172 matched rows)

| Model | Event MAE | Event RMSE | Participant-macro MAE | Participant-macro RMSE |
| --- | --- | --- | --- | --- |
| global_mean | 0.509389 | 0.743474 | 0.598478 | 0.614574 |
| rating_bias | 0.445599 | 0.716529 | 0.555974 | 0.575146 |
| matrix_factorization | 0.445582 | 0.716538 | 0.555966 | 0.575144 |
| content_ridge | 0.493589 | 0.737316 | 0.585375 | 0.603404 |
| gradient_boosting | 0.458073 | 0.713139 | 0.589990 | 0.607591 |
| bias_content | 0.448468 | 0.714014 | 0.558992 | 0.578354 |
| mf_boost_0.25 | 0.454916 | 0.713290 | 0.581461 | 0.599324 |
| mf_boost_0.5 | 0.451784 | 0.713908 | 0.572956 | 0.591166 |
| mf_boost_0.75 | 0.448672 | 0.714992 | 0.564457 | 0.583104 |

Popularity is a positive-rating count used for retrieval, not a calibrated star predictor; assigning its counts to a fabricated 1–5 label would be invalid. Its ranking results are reported below. The three `mf_boost` candidates blend MF and boosting at the predeclared MF weights 0.25/0.5/0.75; no additional shared models are fitted for blending.

Snapshot MF improves participant-macro MAE over rating bias by only **0.0000081** stars (user-bootstrap 95% CI **[-0.0000247, 0.0000401]**). Boosting lowers event RMSE from 0.716529 to 0.713139, while worsening event MAE, participant-macro errors and cold-start performance. The additive bias/content model also trades slightly better event RMSE for worse MAE. This is a metric tradeoff, not demonstrated preference-recommendation superiority.

All intervals use 2,000 seeded participant bootstrap draws. Participants and recipes are cross-dependent; this bootstrap does not account fully for recipe dependence, repeated validation use or model/cohort selection. Intervals are exploratory, not acceptance guarantees. Both sources still have distinct collection/label semantics.

## Cold-start and Indian-tagged results

| Snapshot cohort | Rows | Rating-bias macro MAE | Pure-content macro MAE | Boosting macro MAE | Best predefined model |
| --- | --- | --- | --- | --- | --- |
| unseen_recipe | 33080 | 0.563511 | 0.560975 | 0.630837 | content_ridge |
| known_user_unseen_item | 25137 | 0.512757 | 0.538238 | 0.525582 | rating_bias |
| new_user | 40182 | 0.597110 | 0.619613 | 0.640705 | rating_bias |
| both_unseen | 7943 | 0.586673 | 0.571351 | 0.678871 | content_ridge |
| indian_snapshot_tag | 1709 | 0.497408 | 0.569532 | 0.522077 | matrix_factorization |

On **33,080 unseen-recipe ratings**, pure content gains just **0.002536** macro MAE over rating bias, CI **[-0.000436, 0.005439]**. On the narrower **7,943 both-unseen ratings**, it gains **0.015322**, CI **[0.012396, 0.018231]**, against the population prior. This small conditional signal does not establish individual personalization or a practically sufficient product benefit. Known-user/unseen-item content-only regression discards useful user-history offsets and performs worse; the additive hybrid still does not establish a material advantage.

Indian performance uses the source's final Indian category/keyword tag, not verified cuisine identity, ethnicity or country. Snapshot Indian evaluation has 1,709 ratings from 793 people. Pure content is worse than rating bias by 0.072124 macro MAE; MF's 0.000040 gain has CI spanning zero. Actual PlateCoach Indian-catalogue transfer is unmeasured.

## Personalization on identical future-query panels

The first three/five chronological ratings are permanently reserved support, with at least three later query ratings. Tied support/query boundary times are excluded. All support precedes all queries, every support count uses exactly the same query rows within its panel, and shared weights never update. Offsets use only support residuals with shrinkage 5. No query label enters calibration. This measures inference-only offsets; MF latent-vector fold-in and per-user ingredient interactions were **not** tested.

| Reserved support panel | Model | Support 0 | 1 | 3 | 5 |
| --- | --- | --- | --- | --- | --- |
| 3 | global_mean | 0.551870 | 0.538690 | 0.513286 | — |
| 3 | rating_bias | 0.512995 | 0.503720 | 0.483000 | — |
| 3 | matrix_factorization | 0.512995 | 0.503720 | 0.483000 | — |
| 3 | content_ridge | 0.529708 | 0.519724 | 0.496335 | — |
| 3 | gradient_boosting | 0.561024 | 0.543417 | 0.512382 | — |
| 3 | bias_content | 0.511119 | 0.502492 | 0.481912 | — |
| 3 | mf_boost_0.25 | 0.549017 | 0.533488 | 0.504863 | — |
| 3 | mf_boost_0.5 | 0.537010 | 0.523558 | 0.497396 | — |
| 3 | mf_boost_0.75 | 0.525003 | 0.513631 | 0.490071 | — |
| 5 | global_mean | 0.502301 | 0.487526 | 0.461806 | 0.449394 |
| 5 | rating_bias | 0.468485 | 0.458122 | 0.436716 | 0.428737 |
| 5 | matrix_factorization | 0.468485 | 0.458122 | 0.436716 | 0.428737 |
| 5 | content_ridge | 0.483062 | 0.471994 | 0.447607 | 0.437774 |
| 5 | gradient_boosting | 0.525731 | 0.505874 | 0.472648 | 0.457068 |
| 5 | bias_content | 0.467998 | 0.458676 | 0.437293 | 0.429629 |
| 5 | mf_boost_0.25 | 0.511420 | 0.493923 | 0.463451 | 0.449759 |
| 5 | mf_boost_0.5 | 0.497108 | 0.481972 | 0.454339 | 0.442529 |
| 5 | mf_boost_0.75 | 0.482796 | 0.470028 | 0.445396 | 0.435542 |

Snapshot panel 3: **400 people / 4,860 queries**. Bias/content gain over equally calibrated rating bias: **0.001088**, CI **[-0.001085, 0.003383]**. Panel 5: **241 people / 3,828 queries**; corresponding gain **-0.000893**, CI **[-0.003635, 0.001955]**. Regularized offsets help statistical baselines too: three-support baseline MAE 0.512995 → 0.483000; five-support panel 0.468485 → 0.428737. These panels have different people/queries and must not be compared as a single support-count curve.

Strict panels contain 403/244 people and 4,891/3,856 queries. Snapshot new-user evaluation contains 29,428 people; only 400 (~1.36%) have sufficient activity for panel 3. Review frequency/voluntary participation and future-activity cohort selection limit transfer to newly onboarded PlateCoach users. Real review labels are not synthetic feedback, but their collection is not equivalent to an onboarding preference elicitation study.

## Retrieval and catalogue coverage

No missing-cell or unobserved-negative training labels were made. Retrieval selects 64 users by seeded hash and their first observed validation rating >=4; each query has one observed positive. Every model scores the **full publication-eligible catalogue** excluding training-seen recipes. Unrated candidates have unknown relevance. Recall here is one-positive hit rate, and NDCG discounts that positive's rank; these do not measure all user-relevant foods, causal satisfaction or exposure-adjusted utility.

| Snapshot retrieval model | Recall@10 | NDCG@10 | Distinct recommended | Coverage of candidate union | Full-catalogue score ms/query |
| --- | --- | --- | --- | --- | --- |
| global_mean | 0.000000 | 0.000000 | 10 | 0.00204% | 1.57 |
| popularity | 0.015625 | 0.004517 | 13 | 0.00266% | 3.59 |
| rating_bias | 0.000000 | 0.000000 | 64 | 0.01307% | 10.11 |
| matrix_factorization | 0.000000 | 0.000000 | 80 | 0.01634% | 69.03 |
| content_ridge | 0.000000 | 0.000000 | 13 | 0.00266% | 1.59 |
| gradient_boosting | 0.000000 | 0.000000 | 56 | 0.01144% | 2626.16 |
| bias_content | 0.000000 | 0.000000 | 65 | 0.01328% | 13.37 |
| mf_boost_0.75 | 0.000000 | 0.000000 | 79 | 0.01614% | 2690.70 |

Snapshot mean candidates/query: **464,605**; candidate union **489,523**. Popularity retrieves one of 64 positives at rank ten; all other tested models retrieve zero in this small sample. Strict mean candidates are 468,325; popularity is likewise 1/64 and all other models 0/64. This bounded sample cannot establish model ranking superiority or general catalogue coverage. Coverage is across these 64 slates, not all users. Nonzero values are not nutrition-safety evidence. Strict candidates can include structurally valid but snapshot-ineligible records; that run is not a serving system.

Nutritional/eligibility constraint violations are **unmeasurable**, not zero: no verified personal nutrient targets, portions, allergen constraints or historical content versions are available. Existing deterministic safety/eligibility calculations remain separate and their synthetic contract tests pass.

## Features, convergence and costs

Features: hashed name words, whole ingredient strings, category and keyword tokens; training-only TF-IDF; nine reported nutrients, three preparation durations and reported serving counts, log-coded and scaled on unique training foods only. Neutral zero plus an explicit missingness indicator encodes an unavailable numeric feature; no replacement nutrient/portion value is asserted. Review text, descriptions/instructions, images, author names, final review counts/aggregated ratings and prohibited health/workout features are excluded. Boosting combines 24 train-fitted SVD coordinates, 26 numeric/missingness coordinates and four history features; each training history feature uses only prior events, while validation history stays frozen to training.

**Snapshot limitation:** current names/ingredients/categories/durations/nutrients can differ from what existed at earlier prediction times. Train-only vocabularies do not cure this content-version leakage. These models are explicitly snapshot-limited and cannot substantiate strict historical deployment claims.

| Fit stage | Strict seconds | Snapshot seconds | Status |
| --- | --- | --- | --- |
| Rating bias | 1.059 | 0.730 | 14 sweeps, converged <=1e-6 |
| Matrix factorization | 9.390 | 9.210 | 10 observed-loss SGD epochs, bounded; no certificate |
| Content + residual ridge + TF-IDF/SVD | — | 18.074 | Both ridge solves reach 300-iteration cap |
| Gradient boosting | — | 22.978 | 60 fixed rounds; early stopping disabled |

**Convergence caveat:** both ridge fits hit the maximum budget without an independently recorded KKT/tolerance certificate. Do not call them fully optimized or attribute all negative results to dataset/feature limits. MF objectives decrease but its budget is also not a convergence proof; the small training improvement does not transfer to validation. No grid was extended after results. A reported negative bounded result is not proof that optimized MF, richer user/content interactions or another solver cannot help.

Content sees **233,225 unique training recipes**. All 21,477 unseen validation foods have at least one known pre-hash token; mean token fraction is **99.3882%**. Hash collisions remain possible. High lexical coverage is not semantic or food-identity validation. Fresh feature encoding plus pure-content prediction on 32 real foods takes **0.2575 ms/food** in this local batch check; it reproduces cached predictions exactly. Empty/no-permitted-input content calls fall back to mean **4.674755**. Unknown hashes can collide, so unsupported semantics cannot reliably be detected from nonzero features alone.

Total run: **511.77 s**. Strict retrieval took 14.68 s; snapshot retrieval 353.20 s. Saved bundles: strict 53,942,722 bytes; snapshot 145,740,769 bytes. Reported content lookup costs assume already encoded source recipes; fresh feature computation is measured separately. Boosting scores a whole catalogue in about 2.63 s/query, before application/network overhead. These costs are not production latency guarantees. The Windows core-discovery warning fell back to logical cores; threadpool limits remained two. No paid infrastructure was used.

## Combined learning and PlateCoach transfer

On existing metadata only, **494/520 Restrain food names** contain a Food.com training name word; word overlap is **94.80%**, with **123 exact normalized name overlaps**. **Zero identity mappings** were created. These are spelling statistics, not evidence of equal food/portion/preparation or cross-source performance. No Restrain fitting or rating merge occurred.

A shared tokenizer/encoder with separate domain-specific heads, scales and evaluations is technically plausible. Food.com ingredient/nutrient richness could support a content branch; Restrain supplies a distinct controlled rating task. Food.com stars reflect voluntary reviewer behavior; Restrain Taste labels have a different elicitation process and population. Normalizing numbers cannot establish that the targets are interchangeable. Neither dataset supplies first-party PlateCoach preference or verified recipe-to-USDA links.

New PlateCoach users have no Food.com latent/user ID. With no feedback they can receive only population/content predictions; support ratings can yield their own private residual calibration. New recipes can be encoded from genuine inference-available metadata using `content_predict`; missing ingredient/category metadata and verified serving-basis differences remain explicit. Content-plus-history models require appropriate local user history, and collaborative source IDs alone do not transfer. Nutrient features cannot be blindly matched between reported per-serving recipes and per-100g USDA foods.

## Reproducibility, tests and ML-09 recommendation

Models/data remain ignored under `data/ml08b/foodcom-private-validation-v1/`; source outputs and all Restrain artifacts are unchanged. Dependencies are pinned in `backend/requirements-ml08b.txt`: Python 3.11.6, numpy 2.2.6, scipy 1.15.3, scikit-learn 1.6.1, joblib 1.5.1, threadpoolctl 3.6.0. Seed 23, settings, input/code hashes, attribution and timings are in the pre-fit and run manifests. Do not unpickle untrusted external models; these bundles are local generated artifacts.

Verification passes **1,577,853 saved validation prediction round trips**, exact metric recalculation, unchanged source/Restrain hashes and **32 fresh-input content prediction round trips**. One initially detected float32 fallback-precision mismatch was corrected in the inference/verification helper, with a nonrepresentable-mean regression test; no learned weights changed or models refitted. **50 focused automated tests pass**; two warnings are confined to the all-missing synthetic numeric fixture, with finite correct fallback behavior. All four new modules compile. No application/database tests or hosted actions were performed.

```powershell
$env:PYTHONPATH='backend/src'
$env:LOKY_MAX_CPU_COUNT='2'
backend/.venv/Scripts/python.exe -m pip install -r backend/requirements-ml08b.txt
backend/.venv/Scripts/python.exe -u -m platecoach_ml.train_foodcom_ml08b --output data/ml08b/<new-directory>
backend/.venv/Scripts/python.exe -m platecoach_ml.diagnose_foodcom_ml08b --experiment data/ml08b/<new-directory>
backend/.venv/Scripts/python.exe -m platecoach_ml.foodcom_cohort_report --experiment data/ml08b/<new-directory>
backend/.venv/Scripts/python.exe -m pytest backend/tests/test_ml08b.py backend/tests/test_ml08.py backend/tests/test_ml07.py backend/tests/test_ml06.py backend/tests/test_ml05.py backend/tests/test_foodcom_qualification.py backend/tests/test_recommendation_pipeline.py backend/tests/test_nutrition_domain.py -q
```

**Recommendation:** retain Food.com as the owner-authorized local research benchmark; do not nominate the current models or open final tests. The small both-cold population gain and richer inputs warrant considering Food.com for ML-09, but size and token coverage alone did not improve individual taste prediction. Before feature enrichment or joint-source learning, predeclare a Food.com-specific practical target and test **one convergence-controlled inductive user/content model** against rating bias and identical calibrated baselines, preserving snapshot limitations and locked tests. User-by-ingredient/content interactions or explicit latent fold-in address a missing mechanism in these tested models more directly than adding generic attributes. This is a proposed next increment, not an automatically started tuning round. M0, R-45 and release gates remain unchanged; no owner action is required to finish this completed experiment.
