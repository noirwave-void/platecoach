# ML-09 individual content preferences

**NO-GO for final evaluation.** On 33,080 unseen-recipe ratings, the individual model gained 0.0011 stars over rating bias. With five personal ratings the gain was 0.0062. Both fell below the prespecified 0.02-star target. Popularity also won the retrieval comparison. Final tests stayed locked.

One snapshot-limited Food.com iteration used the frozen ML-08B statistical biases and training-only projection of sparse name, ingredient, category and keyword TF-IDF. The individual model uses 24 projected text coordinates and 26 reported numeric and missingness coordinates. Each block is unit normalized. A user vector fits squared rating residuals with ridge penalty 5. Its dot product with a recipe vector weights the user’s prior residuals by regularized content similarity. For few-shot users, a shrunken scalar offset and a ridge fit to the remaining support residuals use only earlier support ratings. Zero history falls back to the population/item prediction. Source user IDs apply only inside the research dataset.

The direct primal or dual solver fit 127,704 profiles on 1,051,044 ratings in 40.54 seconds. Maximum absolute normal-equation residual was 7.60e-14 against a 1e-7 limit. Validation used 131,172 rows. The run took 166.28 seconds. Saved weights were written under ignored data/ml09/individual-v1. No source-specific latent factors were refitted.

## Validation on the original 1–5 scale

Errors below weight participants equally. The five-star constant diagnoses how strongly the source’s rating skew rewards predicting a high value on MAE. It cannot discriminate among candidates. Intervals are exploratory paired participant bootstraps on reused validation.

| Cohort | Ratings | Personal MAE / RMSE | Bias MAE / RMSE | Five-star MAE | MAE gain vs bias [95% CI] |
|---|---:|---:|---:|---:|---|
| all | 131172 | 0.5555 / 0.5753 | 0.5560 / 0.5751 | 0.4207 | 0.0004 [0.0002, 0.0007] |
| known_user_known_item | 65853 | 0.4290 / 0.4744 | 0.4305 / 0.4738 | 0.2934 | 0.0015 [0.0003, 0.0025] |
| known_user_unseen_item | 25137 | 0.5093 / 0.5354 | 0.5128 / 0.5372 | 0.3794 | 0.0035 [0.0008, 0.0060] |
| new_user | 40182 | 0.5971 / 0.6070 | 0.5971 / 0.6070 | 0.4627 | 0.0000 [0.0000, 0.0000] |
| unseen_recipe | 33080 | 0.5624 / 0.5722 | 0.5635 / 0.5728 | 0.3965 | 0.0011 [0.0003, 0.0019] |
| both_unseen | 7943 | 0.5867 / 0.5890 | 0.5867 / 0.5890 | 0.4043 | 0.0000 [0.0000, 0.0000] |
| indian_snapshot_tag | 1709 | 0.4975 / 0.5092 | 0.4974 / 0.5080 | 0.3806 | -0.0001 [-0.0041, 0.0038] |

## Personalization

Each panel reserves its first N chronological supports at every support count and requires three later queries. All methods see the same supports and queries. The descriptive popularity-to-stars comparator bins historical positive counts and estimates a training-only shrunken mean for each bin. The mapping was specified after the primary fit. Each scalar comparator receives the same shrunken support residual offset.

| Reserved | Used | People | Queries | Personal MAE | Bias MAE | Popularity MAE | Five-star MAE |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 0 | 400 | 4860 | 0.5130 | 0.5130 | 0.5661 | 0.3881 |
| 3 | 1 | 400 | 4860 | 0.5007 | 0.5037 | 0.5499 | 0.4022 |
| 3 | 3 | 400 | 4860 | 0.4773 | 0.4830 | 0.5215 | 0.4103 |
| 5 | 0 | 241 | 3828 | 0.4685 | 0.4685 | 0.5279 | 0.3205 |
| 5 | 1 | 241 | 3828 | 0.4558 | 0.4581 | 0.5083 | 0.3360 |
| 5 | 3 | 241 | 3828 | 0.4316 | 0.4367 | 0.4777 | 0.3474 |
| 5 | 5 | 241 | 3828 | 0.4225 | 0.4287 | 0.4620 | 0.3570 |
| 10 | 0 | 113 | 2653 | 0.4552 | 0.4552 | 0.5247 | 0.2796 |
| 10 | 1 | 113 | 2653 | 0.4346 | 0.4380 | 0.4959 | 0.2920 |
| 10 | 3 | 113 | 2653 | 0.4042 | 0.4112 | 0.4579 | 0.3038 |
| 10 | 5 | 113 | 2653 | 0.3865 | 0.3955 | 0.4324 | 0.3096 |
| 10 | 10 | 113 | 2653 | 0.3708 | 0.3784 | 0.4039 | 0.3227 |
| 20 | 0 | 41 | 1772 | 0.3947 | 0.3947 | 0.4751 | 0.2041 |
| 20 | 1 | 41 | 1772 | 0.3781 | 0.3818 | 0.4506 | 0.2246 |
| 20 | 3 | 41 | 1772 | 0.3611 | 0.3684 | 0.4211 | 0.2515 |
| 20 | 5 | 41 | 1772 | 0.3456 | 0.3548 | 0.3986 | 0.2615 |
| 20 | 10 | 41 | 1772 | 0.3211 | 0.3300 | 0.3639 | 0.2697 |
| 20 | 20 | 41 | 1772 | 0.3168 | 0.3256 | 0.3509 | 0.2932 |

The five-support gain over equally calibrated bias was 0.0062 [0.0031, 0.0092]. At twenty supports it was 0.0087 [0.0014, 0.0153], based on only 41 people. Cross-panel differences include selection of more active reviewers.

## Full-catalogue retrieval

| Query sample | Model | Recall@10 | NDCG@10 | Unique recommendations | Coverage |
|---|---|---:|---:|---:|---:|
| replication | popularity | 0.01562 | 0.00452 | 13 | 0.0027% |
| replication | bias | 0.00000 | 0.00000 | 64 | 0.0131% |
| replication | personal | 0.00000 | 0.00000 | 172 | 0.0351% |
| known | popularity | 0.01953 | 0.00875 | 14 | 0.0029% |
| known | bias | 0.00000 | 0.00000 | 83 | 0.0169% |
| known | personal | 0.00000 | 0.00000 | 628 | 0.1280% |

The 64-user replication reproduced ML-08B’s one popularity hit at rank ten and zero bias hits. Only 24 users had prior training history. Each target was confirmed eligible after publication-time and training-seen exclusions. A single observed four- or five-star recipe competes with about 464,605 candidates. Other relevant recipes are unknown. The implementation takes exact top ten with stable item-index tie breaking. Rating bias mostly orders by item bias because its user offset is constant within a query. Clipping can create ties. A scalar calibration similarly gives popularity no individual ordering signal. On 256 known users, personalized rankings expanded coverage to 628 recipes but retrieved zero observed positives, versus five for popularity. Mean candidate count was 460,518. Median full-array personal scoring latency was 42.8 ms, excluding eligibility and top-ten selection. No impression or dislike labels were manufactured.

## Feature availability and transfer

Of 518,343 eligible source recipes, 516,668 have ingredients, 517,594 a category, 501,144 keywords and 6,198 a source Indian tag/category. An exact tag audit found 91,242 with a listed preparation method or equipment term. Other recipes have unknown method coverage. Cook/prep/total durations were missing on 80,534 / 2 / 1 recipes, and serving count on 180,931. All nine retained reported nutrient fields have numeric values after eligibility filtering. Reported composition is source per serving, without independent row-level verification. Cuisine and ingredients can transfer only where genuine metadata exists. ML-08B found a known token in all 21,477 unseen validation recipe vectors. No historical content versions or independent PlateCoach nutrient mappings were available.

Reuse the existing cross-source feasibility check: 494/520 Restrain names share a Food.com training word and 123 have an exact normalized name match. Restrain lacks the corresponding ingredient/preparation vectors. A common name encoder with separate target heads is feasible. Cross-domain prediction gains remain unmeasured. Restrain’s 0–100 Taste scale and two-point gate remain separate from Food.com reviewer stars. Local-use authority follows the ML-08B owner assertion. Commercial and broader research clearance were not established.

**Next evidence.** More positive stars alone are a poor investment. The smallest informative next design is a within-person choice between two feasible, observed alternatives with contrasting ingredients or preparation, plus an independent later choice for evaluation. Log both exposures and allow an explicit neither response. Sample size for a practical gain would need a power calculation from a pilot. This is a study design proposal only.

Run in the Python 3.11 project environment with PYTHONPATH=backend/src using python -m platecoach_ml.ml09 and python -m platecoach_ml.ml09_popularity. The trainer requires a fresh output directory to protect existing artifacts. The protocol and code hashes are in prefit.json. The focused ML/domain suite passed 52 tests with two existing synthetic missingness warnings.
