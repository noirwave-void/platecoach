# ML-06 — alternative qualification and training readiness

**2026-11-29. Recommended source: Restrain's minimized individual Taste ratings. Actual fitting: NO-GO until the owner approves the source-specific rights disposition and proposed evaluation protocol.** Restrain supplies a credible licensed experimental candidate; this is not production approval or a demonstrated useful model. No real model was fitted. No Supabase, application database, deployment, frontend, outreach or paid service work occurred. Food.com preprocessing remains untouched.

## Recovery and evidence

The previous Restrain process (session 13594) had exited with an object-storage read timeout; no active Python downloader was found. Earlier incomplete attempts wrote no final rating file. Existing UCI/Japanese files and metadata were preserved. `scripts/acquire_ml06.py` resumed only missing curated files, follows redirects without consuming their bodies, retains `.part` progress, checks safe HTTP-range resumption and verifies published byte counts/SHA-256. An existing invalid final file is preserved and rejected, not overwritten. No `.part` files remained after successful recovery. No image assets, 340 MB image-heavy survey PDF, raw survey export, Shiny image archive or Japanese demographic questionnaire were downloaded.

`data/raw/ml/ml06/` retains original bytes, OSF node/file/licence listings, source conversion script, QSF consent template, catalogue/data dictionary and acquisition logs. `data/ml06/qualification-v4/qualification.json` contains measured statistics, integrity results, source/code/catalogue checksums and output hashes. v1–v3 are earlier local qualification increments; v4 is authoritative. All raw/generated artifacts remain ignored by Git. ZIP CRC verification passed; OSF rating/catalogue/consent files match publisher SHA-256. UCI's archive has a retained local hash and valid ZIP CRC, not a separately published reference checksum.

| Original artifact | Bytes | SHA-256 |
|---|---:|---|
| Restrain primary ratings | 10,104,381 | `1f5c9f5015aa5709dae8dcbba1178b1e4fb4500b8a940f0aa60eb6b308b7edd1` |
| Restrain validated catalogue | 96,614 | `10fa9ae16fdde2b4d2c1c8464e72632fbbfa47f9e7011a40cdbd9c7eba9a65d9` |
| Restrain QSF consent/survey template | 8,868,142 | `701d8a76a248b72028ae9a98e9c6bae147822a3508cee56355bd875efadb11d4` |
| UCI ZIP | 2,114,088 | `aff630962b32fb8e8fc43ba8eddf79c45e2ae70321e81dda383c95f04887b77f` |
| Japanese responses | 3,956,784 | `347c5d7dc2f60e4c09b0c0f359a7b12a03457daed2c9eeda05d97194b91d2403` |

## Actual qualification matrix

| Measured quantity | Restrain | UCI Recipe Reviews | Japanese liking |
|---|---:|---:|---:|
| Raw rows | 21,500 | 18,182 | 178,304 |
| Raw participants/reviewers | 2,150 | 13,812 | 199 |
| Raw food IDs | 520 | 100 | 896 |
| Accepted users | 2,150 | 12,420 | 199 |
| Accepted food IDs | 520 | 100 | 896 |
| Accepted distinct rating pairs | 21,500 | 15,795 | 178,304 |
| Matrix density (accepted users × foods) | 1.9231% | 1.2717% | 100.0000% |
| Median ratings/person | 10.0 | 1.0 | 896 |
| Median ratings/food | 41.0 | 132.0 | 199.0 |
| Original rating scale | 0–100 VAS | 1–5 stars (0 excluded) | 1–8 ordinal |
| Missing preference labels | 0 | 0 (1,696 unrated zeros) | 0 |
| Exact duplicate excess | 0 | 0 | 0 |
| Repeated user–food ratings removed | 0 | 691 | 0 |

Restrain Taste distribution, original units:

| Range | Actual count |
|---|---:|
| 0–0 | 1,398 |
| 1–24 | 3,600 |
| 25–49 | 2,874 |
| 50–74 | 5,878 |
| 75–99 | 5,534 |
| 100–100 | 2,216 |

Restrain mean 55.8947, median 61, range 0–100; 1,398 observed zeros are valid dislikes/low taste, **not** missing labels. All chosen identity/name/category/rating fields are present. The source combined file has 20,990 missing DietaryRestrictions values; that entire field is excluded, not filled.

| Rating | UCI raw rows | Japanese raw rows |
|---|---:|---:|
| 0 | 1,696 | 0 |
| 1 | 280 | 18,638 |
| 2 | 232 | 13,176 |
| 3 | 490 | 17,516 |
| 4 | 1,655 | 20,641 |
| 5 | 13,829 | 28,250 |
| 6 | 0 | 25,474 |
| 7 | 0 | 20,505 |
| 8 | 0 | 34,104 |

Complete distributions, all column missingness, source schemas and split diagnostics are preserved in qualification.json. UCI and Japanese files have no empty/NA values under the adapter sentinel check; zero-rating meanings remain source-specific. No missing labels or nutrients were imputed.

Restrain's primary CSV contains 54 columns, including an index column; its validated catalogue has 28. Only source participant/food keys, original Taste, name and SubCategory enter the adapter. Model exports have no demographics, BMI/weight, hunger, eating-disorder/diet questionnaires, perceived health/nutrition, consumption frequency, reaction times or final aggregate outcomes. Its original source participant account keys are HMAC-pseudonymized, never exposed as model inputs or published in reports. Pseudonymization is not an anonymity guarantee. The combined original public CSV is retained solely as restricted provenance evidence.

UCI's ZIP contains one 6,092,654-byte CSV with 15 columns including an unnamed index, user/recipe/comment identifiers, names, timestamp, stars, review text and post-interaction statistics. Text, names of people, reputation, votes, reply counts, ranking position and comment scores are excluded. First timestamp-ordered valid user–recipe rating is retained; repeats are not averaged. No nutrition/ingredients/serving data exists in that file. Japanese CSV has seven columns (`sub_ID`, `sex`, `BMI`, `img`, `res_L`, `res_T`, `res_H`); only liking is audited as preference, other ratings are not predictor inputs. No Japanese training export is produced.

**Individual signal:** 2,149/2,150 Restrain participants have varying taste ratings and a within-person range of at least ten VAS points; all 520 foods show differing individual ratings. This is a real subjective taste signal, not evidence of consumption, choice, nutrition correctness or model performance. Each person rated exactly ten foods; the bipartite graph has **52 disconnected components, each containing ten foods**. Collaborative filtering cannot learn a common ordering between these blocks from co-ratings alone. UCI has 10,872 of 12,420 accepted reviewers with only one retained rating and only 542 with varying ratings, making personal preference learning weak. Japanese liking is a complete 199 × 896 matrix but lacks a usable licensed descriptive bridge in the acquired files.

## Licence, provenance, consent and bias

**Source attribution:** Restrain: Randle, Duarte, Maizey, Tzavella, Adams and Chambers (2022), OSF wsqyn/drvms; UCI: Ali, Matuszewski and Czupyt (2023), DOI 10.24432/C5FG95; Japanese: Kojima et al. (2025), OSF krgh3. Captured/recovered 2026-11-29; changes are minimized projections, pseudonymization, filtering and split assignment. Attribution/derivation notices must accompany any later permitted shared artifact.

**Restrain:** The actual [validation node](https://api.osf.io/v2/nodes/wsqyn/) and [catalogue node](https://api.osf.io/v2/nodes/drvms/) both link to OSF licence `563c1cf88c5e4a3877f9e96a`, whose fetched text is **CC BY 4.0**. This is dataset/component-level evidence, independently of the article's open-access licence. The primary-analysis CSV is the authors' published cleaned sample; the supplied R conversion script documents exclusions. The QSF consent template explicitly anticipates public release of anonymized data; its debrief describes future research use. No separate commercial-use prohibition was found in the inspected template. That is evidence of intended sharing, not blanket consent to repurpose personal/clinical profiles.

Within licensor authority, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode.en) permits commercial reuse and adaptations, subject to attribution, licence/change notices and other conditions. Therefore minimized ratings/text descriptors are a defensible **experimental training proposal**, rather than an unlicensed scrape. Derived-model distribution still needs a documented attribution/derivation decision and confirmation it does not expose personal rows or unlicensed assets; privacy/personality rights are not waived by CC BY. No owner or external legal/privacy approval is fabricated here. Do not infer a noncommercial restriction merely from research wording, or claim the inspected template resolves every applicable downstream right.

The catalogue's image `UsageLicence` values are 367 CC0, 89 CCbySA and 64 CCby. Its own dictionary defines this as the **image** licence. Those counts do not replace the component's CC BY data licence, and vague `CCbySA` labels do not establish exact image licence versions. Images/CLIP and their redistribution are excluded from this proposal. Catalogue mean taste, rating counts, SDs and health-related aggregates are excluded from predictors.

The [Restrain article](https://orca.cardiff.ac.uk/id/eprint/154425/7/rsos.220923.pdf) describes consent/ethics approval and a UK online validation sample, excluding dietary restrictions/allergies and selecting one image per food type. Presentation was randomized across ten-food sets. This explains the disconnected exposure graph and limits generalization to India, dietary-restricted users and actual consumption. No historical per-event chronology is supplied by the cleaned rating table. Food category and perceived nutrition are not measured nutrient quantities. These paper-derived observations are methodological context, not this task's participant research or clinical claims.

**UCI:** [Publisher licence](https://archive.ics.uci.edu/dataset/911/recipe+reviews+and+user+feedback+dataset) is CC BY 4.0, with stars zero explicitly unrated. It is a secondary archive of public recipe comments on a selected top-100 universe, not a direct participant-consent study. Original platform/content rights and consent scope were not established by the CSV or publisher metadata. Excluding review prose narrows use but does not prove all upstream rights. Its genuine numeric ratings can support a small benchmark if separately approved; it is not the recommended transfer dataset. Parsed times range 2021-02-11 to 2022-10-13, but 14,542/15,795 retained interactions fall on 2021-06-03. The supplied field purports to be creation time; this clustering does **not** prove fabrication, but meaningful interaction chronology is unverified. Future-selected top-100 membership is an additional selection bias.

**Japanese:** Actual [OSF node metadata](https://api.osf.io/v2/nodes/krgh3/) has no licence relationship and `node_license=null`; the downloaded README explains fields/scales but supplies no reuse grant. The [paper](https://journals.plos.org/digitalhealth/article?id=10.1371/journal.pdig.0001044) reports online consent/ethics approval, Japanese adult recruitment, food-image ratings and public anonymized data. Its CC BY **article** licence is not assumed to license these OSF data or Food-Pics images. The paper's 1–8 liking/tastiness/health questions match the downloaded matrix. Demographic/mental-health questionnaire data were not acquired separately and are not used. Dataset-level commercial training and derived-model rights remain unresolved, so no further Japanese acquisition or training adapter activation is proposed.

## Catalogue transfer and feature evidence

All **520/520 Restrain food IDs join its own source catalogue**, with zero food-name/SubCategory disagreements across the 21,500 rows. This is a confirmed source-descriptor join, not a USDA identity mapping. Its 520 IDs have 516 distinct names; same-name/token-equivalent variants are assigned to the same food holdout group.

| Transfer screen against local USDA descriptions | Restrain food IDs | UCI recipes | Japanese image IDs |
|---|---:|---:|---:|
| Confirmed canonical identities | 0 | 0 | 0 |
| Ambiguous normalized lexical candidates | 33 | 3 | 0 |
| Unmapped identities (no normalized candidate) | 487 | 97 | 896 |
| At least one shared meaningful name token | 457 | 100 | 0 |
| No name/shared token | 63 | 0 | 896 |

Restrain shared name-token screening coverage is 457/520 (87.88%); **not** verified semantic/ingredient/nutrition coverage. The 33 ambiguous candidates each have one normalized string match, still insufficient to certify identity. Japanese IDs have no food-name field.

USDA screening uses only case-normalized, non-stopword name tokens; an exact normalized phrase/token match remains **ambiguous identity evidence**, even when unique. No mapping was promoted, and no nutrient values, ingredient composition, cuisine or preparation method was fabricated. Detailed per-item evidence is retained locally in `*_transfer.json`. Shared tokens are a reproducible representation available for both source food names and PlateCoach food/recipe names; token presence is not proof of equivalent recipes, portions or ingredients. Catalogue search was read-only against the local compact file, with its checksum recorded. No application catalogue files were changed.

| Potential feature | Restrain and actual inference availability |
|---|---|
| Food name/category | Names and source SubCategory are known. PlateCoach candidates have names; category use requires an explicit reviewed category mapping. A name-only ablation is mandatory so success cannot depend on unavailable USDA categories. |
| Ingredients | Not supplied by these source rating tables. Name tokens are never renamed ingredient tokens or used to certify allergens. |
| Cuisine/preparation | No authoritative structured fields in the ratings. Do not infer Indian authenticity or cooking method from a label and present it as source truth. No verified Indian cohort is available. |
| Nutrition | Catalogue contains qualitative fat/sugar/salt codes and perceived/aggregate ratings, not validated kcal/gram composition or serving basis. These are excluded. Deterministic eligibility requires independent verified PlateCoach composition. |
| Explicit preferences/feedback | New users with zero input get population content priors, not invented personalization. Named food likes can reweight matching known tokens. Three permitted same-user explicit ratings can supply inference-only residual calibration; no shared-model update is allowed. |
| Image features | Deliberately excluded: neither consistent inference inputs nor required asset rights are established. |

## Modelling suitability and six readiness questions

| Candidate | Source permission for real training | Unseen foods | New users | Production inference inputs | Leakage-safe evaluation | Production blockers |
|---|---|---|---|---|---|---|
| **Restrain — selected proposal** | Component CC BY supports minimized-data reuse; owner rights/protocol acceptance still required before execution. | Name-based content regression can score unseen descriptors; usefulness unproven. CF alone cannot. | Prior with zero history; calibration only with permitted explicit food preferences/ratings. | Name tokens are available. Category ablation/mapping required; no images or source nutrition. | Cross-sectional participant/food-disjoint splits are executable; no chronology claimed. | UK visual-rating/omnivore selection, sparse per-user exposure, no verified nutrition/allergens/India transfer, untested model and pending privacy/release gates. |
| UCI | Publisher CC BY; upstream consent/platform scope unverified; not selected for initial fit. | Recipe-title tokens possible; only 100 selected recipes, no ingredients. | Most reviewers have one rating, giving little identifiable preference signal. | Recipe names may transfer; actual food identity and nutrient linkage absent. | Timestamp partitions implemented diagnostically; chronology and top-100 selection limit strict claims. | Sparse positive-skewed reviews, rights provenance, historical-content selection and nutrition gaps. |
| Japanese | **No:** dataset reuse grant unresolved. | Numeric image IDs have no semantic bridge in acquired files. | Matrix could support source-user calibration if lawful; no current PlateCoach transfer evidence. | No licensed non-image labels/features supplied; image route excluded. | Dense group splits possible in principle, without invented timestamps; no fitting allowed. | Dataset/asset rights, missing descriptive bridge and cultural/image dependence. |

Collaborative filtering is a within-source baseline, not a new-item solution. Regularized name/category content prediction is the strongest first candidate. A hybrid may add within-user source history but must beat a content-only ablation. Pairwise learning can derive observed within-person orderings (excluding ties) from actual Taste ratings; do not create comparisons with unrated foods. It is not the first experiment because blocks and ten observations/person limit cross-food evidence. All comparisons remain hypotheses; no actual predictive metric exists.

## Approval-ready first experiment

The exact proposal is [ML06_RESTRAIN_PROTOCOL.json](ML06_RESTRAIN_PROTOCOL.json), with pinned source/catalogue hashes, seeds, split rules, metrics, practical gain and independent safety checks. **It is a proposed protocol, not an approval record.**

| Restrain partition | Observed ratings | Participants | Food IDs |
|---|---:|---:|---:|
| train | 13,068 | 1,703 | 399 |
| validation_food | 2,040 | 1,275 | 62 |
| validation_user | 1,664 | 219 | 393 |
| validation_both | 269 | 174 | 58 |
| test_food | 1,922 | 1,171 | 59 |
| test_user | 1,760 | 228 | 399 |
| test_both | 261 | 160 | 59 |
| unused_cross_holdout | 516 | 327 | 121 |

Counts are rating rows, not independent samples. Participant/food counts overlap intentionally across orthogonal experiment cohorts; user/food-disjointness is defined relative to the training cell. The fixed participant split has 1,703 training users and 228 test users; test-food holdout has 59 source food IDs. No model scores were opened.

UCI timestamp-only diagnostic partitions: 12,624 train / 1,582 validation / 1,589 test, with boundaries 2021-06-03T11:03:47Z and 2021-06-03T11:06:38Z. These are **not** certified event-chronology splits; publication availability and top-100 selection remain unverified. Do not use them to claim historical generalization. Japanese group counts in qualification.json are structural diagnostics only, not permission to train.

Fit shared parameters on train-user × train-food only. Tune exclusively on the three validation cells; reserve all three test cells. Crossed validation-user/test-food and test-user/validation-food cells remain unused. There is no timestamp generation. Fit name vocabulary/scaling/regularization only on training content/labels; do not use final per-food means/counts or questionnaire/health outcomes. Publication-time inference from ML-05 is not misapplied to cross-sectional data.

First comparison: global and shrunken category mean baselines, regularized rating bias, content cosine, L2 content regression (name-only and name+category ablation), and optional hybrid. Ranking-only scores are not misrepresented as raw VAS forecasts. Primary endpoint is participant-macro MAE on **unseen foods**, in 0–100 Taste units; secondary RMSE, food-macro error, cold-user error and feature coverage. Proposed practical gain is **at least two VAS points** over the best validation-selected statistical/non-ML mean baseline, with a positive paired participant-bootstrap 95% lower bound (10,000 draws, seed 23). This threshold is a proposal, not a demonstrated clinical effect or prior owner decision.

For held-out participants, report zero-history performance separately from three-rating support calibration. The observed-only `calibration_queries` implementation is executed: validation_user has 205 eligible / 14 excluded participants (615 support and 979 query ratings); test_user has 215 eligible / 13 excluded (645 support and 1,050 query ratings). Of those test users, 190 have at least four query candidates. Both-new calibration is much smaller: 20 eligible / 140 excluded test participants, 72 query ratings; report that selection limitation rather than hide it. No calibrated predictions have been made. Support is selected by food hash, never rating; only that participant's observed train-food ratings may be used, and query food/ratings remain disjoint. Do not update shared parameters. Require at least three query ratings for calibrated evaluation; report excluded participants. No actual PlateCoach first-party data is involved.

Ranking candidates are only observed held-out foods for that participant, not 520 assumed negative foods. Proposed positive relevance is Taste >=75 (derived from real labels, not fabricated choices); report sensitivity without tuning on test. Use NDCG@3/Recall@3 only when at least four observed query candidates and an eligible positive exist. Recall@10 on ten or fewer candidates is trivial and not an acceptance criterion. Report original-scale errors even when ranking is not evaluable. No historical exposure/impression log or randomized product utility is inferred. Eligibility/allergen/nutrient-budget violations require zero bypasses in separate fixtures; real Restrain user nutrition compliance is unmeasurable.

Source success does not establish production transfer. A later production claim needs verified shared-feature coverage, independently valid nutrition/portion/allergen evidence, India-relevant testing, consent/privacy constraints and all applicable gates. No release gate is closed here.

## Implementation, tests and next execution

- `scripts/acquire_ml06.py`: bounded resumable downloads, preservation and checksum checks.
- `platecoach_ml/alternatives.py`: three qualification readers; minimized Restrain/UCI adapters, stable source-scoped HMAC identities, original scales, duplicate handling, group/time splits, exposure graph, missingness and lexical transfer evidence. Japanese output is qualification evidence only, not a training bundle.
- ML-05 core reused/extended for explicit 0–100 source scales, group-fit guards, name-token features and named-preference inference. Default Food.com 1–5 behavior is retained.
- `platecoach_ml/content_regression.py`: guarded statistical means and L2 content-regression candidate with inference-only residual feedback. It has only been fitted to synthetic fixtures.
- `backend/tests/test_ml06.py`: recovery preservation/corruption checks, field allowlists, zero-rating semantics, deterministic disjoint groups, no false mapping promotion, train-only vocabulary, source-scale baselines, local-only feedback and fit refusal.

**Executed:** 35 focused ML/nutrition tests passed. The initial new group test used a fixture with no validation-food hash bucket (one failed, 33 passed); fixture corrected to contain all fold types, then 34 passed; adding the calibration contract produced the final 35 passing tests. Synthetic baselines/regression were exercised; real-source fit guard refused before fitting. Full application/database suites were deliberately not invoked in this ML-only workstream. Exact data checks verified all Restrain source catalogue joins and zero descriptor disagreements. No new dependency was installed.

```powershell
backend/.venv/Scripts/python.exe -u scripts/acquire_ml06.py restrain_primary.csv restrain_stim_order.csv restrain_nirates.csv
$env:PYTHONPATH='backend/src'
backend/.venv/Scripts/python.exe -m platecoach_ml.alternatives --output data/ml06/<new-directory>
backend/.venv/Scripts/python.exe -m pytest backend/tests/test_ml06.py backend/tests/test_ml05.py backend/tests/test_foodcom_qualification.py backend/tests/test_recommendation_pipeline.py backend/tests/test_nutrition_domain.py -q
```

**Final disposition:** GO to review the Restrain experimental proposal; **NO-GO to actual fitting now**, because owner acceptance of the source-rights disposition and protocol is outstanding. The shortest next step is that specific approval, followed by one Restrain **validation-only**, name-only versus name+category experiment with the specified baselines. Keep tests locked. If the owner cannot accept the minimized CC BY/consent basis, do not restart broad discovery: resolve that precise internal privacy/rights question or use a separately authorized, consented rating study on an existing rights-cleared food-name panel. Such a study is a future option, not authorized collection, and must explicitly cover intended training/model use and separate per-user feedback purposes. No permission outreach is requested or initiated.
