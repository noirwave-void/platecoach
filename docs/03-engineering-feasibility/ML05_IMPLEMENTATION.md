# ML-05 — qualification resolution and executable preparation

**2026-11-29 · Decision: NO-GO for actual model fitting.** Local preprocessing and synthetic implementation tests are authorized and implemented. Real model fitting, test scoring, distribution and product use remain blocked by source rights and owner-approved evaluation protocol. No Supabase, deployment, frontend or unrelated feature work occurred. Prior database evidence is preserved; this iteration closes neither M0 nor R-45.

## Rights determination

The existing [qualification audit](FOODCOM_QUALIFICATION_REPORT.md) remains the empirical baseline; its EDA was not rerun. Current public research did not resolve upstream rights. The [exact Kaggle candidate](https://www.kaggle.com/datasets/irkaal/foodcom-recipes-and-reviews) again yielded no readable licence metadata. Reported CC0 remains a report, not a captured original-source grant. The previously captured [linked visitor agreement](https://corporate.discovery.com/visitor-agreement/) restricts reproduction/distribution beyond personal noncommercial display; current web retrieval returned 403. No owner was contacted and no permissions request initiated.

[CC0 legal code](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en) covers rights the affirmer can waive and explicitly disclaims third-party rights clearance. Therefore:

| Intended use | Food.com disposition |
|---|---|
| Local qualification/preprocessing | Owner-authorized audit purpose only; not a source-rights approval or permission to redistribute. |
| Research training/evaluation | Unresolved original-source rights; research status is not an automatic exemption. No real fitting allowed in this iteration. |
| Derived models/embeddings/distribution | Unresolved; a CC0 listing alone does not establish training provenance or model/artifact rights. |
| Commercial inference/content display | Unresolved and not approved; no production import or model promotion. |

Alternative candidates were investigated from primary publisher pages, without acquisition or fitting:

| Candidate | Licence evidence and legitimate use scope | PlateCoach suitability |
|---|---|---|
| [UCI Recipe Reviews and User Feedback](https://archive.ics.uci.edu/dataset/911/recipe+reviews+and+user+feedback+dataset) | Publisher expressly states CC BY 4.0. This is a concrete licensed alternative, unlike a citation-only release. The [licence](https://creativecommons.org/licenses/by/4.0/legalcode.en) permits commercial sharing/adaptation within licensor authority, with attribution/change notices; other rights still require review. | Published metadata: 18,182 instances, top-100 recipe-list placement, user/recipe/comment IDs, timestamps, stars 1–5, zero unrated. Published fields lack ingredients, nutrition and servings. Stronger licence evidence; prioritize file-level provenance/label/coverage audit next. Not yet approved or a complete transferable nutrition dataset. |
| [UCI Restaurant & Consumer Data](https://archive.ics.uci.edu/dataset/232/restaurant+consumer+data) | Publisher states CC BY 4.0; explicit user–restaurant ratings and cuisine preferences. Review source-specific attribution/provenance before use. | Published rating file has 1,161 instances with 0/1/2 ratings, not Food.com's label semantics; no event timestamp in that rating schema. Restaurant-level task, no recipe nutrition. Useful licensed methodological candidate, unsuitable as a direct chronological recipe-training replacement. Profile weight/height/religion fields must be excluded. |
| [MovieLens 32M](https://files.grouplens.org/datasets/movielens/ml-32m-README.html) | Original README permits research with conditions and restricts commercial/revenue-bearing use without permission. Not a permissively licensed commercial alternative. No request initiated. | Movie ratings cannot establish recipe taste, Indian cuisine or nutrition transfer. At most an independently authorized research benchmark; not selected. |

No source was silently approved. UCI dataset counts above are **publisher metadata**, not local measurements. Even a licensed ingredient-only catalogue is not an interaction-label replacement.

## Executable implementation

New package `backend/src/platecoach_ml/` uses the existing Python 3.11 environment and stdlib only:

- `prepare.py`: verifies hashes of the prior audit SQLite and recipe projection, reads them without modifying source archives, applies configurable proposed engineering quarantines, handles review versions/conflicts/repeated pairs, orders interactions globally, emits chronological partitions, train-only sparsity counts and a versioned/hash-pinned manifest. Outputs refuse existing directories and must be under ignored `data/`.
- `core.py`: guarded popularity, regularized global/user/item rating bias, binary ingredient/category cosine preference baseline and a fixed-weight hybrid; MAE/RMSE, NDCG@10/Recall@10/HR, catalogue coverage and cohort summaries; publication-time candidates, eligibility filters and an independent slate-violation auditor.
- `experiment.py`: checksum-verifying frozen-train runner for strict or explicitly limited snapshot experiments. Does not read held-out files or fit a real source before checking source-bound approvals. Locked-test access requires an additional approved-test flag. No algorithm is finalized.
- `backend/tests/test_ml05.py`: synthetic parser/policy, temporal, fit-blocker, reproducibility, transfer, metrics, candidate, safety and full runner tests. Synthetic fixture metrics are implementation evidence only.

### Preprocessing policy

The prior audit's HMAC user/review keys remain stable within its retained identity key. Recipe IDs are additionally HMAC-pseudonymized with a separate `ml05:` namespace using that retained key. No USDA IDs are substituted. Identifiers are pseudonymous, not a promise of irreversible anonymity; key rotation changes the identity scope. The key stays ignored and only its fingerprint enters the manifest.

Missing identities, unrated/invalid labels, orphans, invalid/missing/reversed edit timestamps and submissions before recipe publication are excluded with reason counts. Label availability is the later submission/modification instant; no retroactive rating is backdated. Identical event copies collapse; conflicting copies at the **same event/time** are excluded. Later copies of an already observed review do not rewrite earlier history. First observable user–recipe rating defines the novel-item task; repeats are omitted, not averaged or relabelled. Sparse users/items are retained; no global future-based k-core is applied.

Snapshot quality flags exclude Bath/Beauty, Household Cleaner, Homeopathy/Remedies; missing/negative/nonfinite macros; zero reported energy; and extreme reported per-serving values (>10,000 kcal or >2,000 g of any macro). These are **proposed engineering quarantine limits, not approved clinical thresholds**; never clamp or impute. Missing ingredients, unreliable quantity alignment and missing serving counts remain explicit flags; no ingredient mass, serving conversion, dietary guarantee or USDA mapping is invented.

`train/validation/test.jsonl` retain structurally valid interaction-only rows. Final content-derived quality flags do **not** prune these strict partitions. `*-snapshot.jsonl` additionally require snapshot recipe acceptance and must only be used in `snapshot_limited` experiments. Snapshot ingredient/category content is stored separately and never passed to strict models. Indian tags are final-snapshot subgroup annotations only, not historically available predictors or user geography.

### Feature availability and transfer

| Group | Implemented/available | New user / unseen recipe |
|---|---|---|
| Historical preference | Training-only observed rating biases, positive-popularity counts and ingredient/category profiles | New user gets population prior/zero history, not a transferred Food.com identity. Unseen item gets bias fallback. |
| Recipe content | Exact normalized ingredient and category tokens, train-fitted vocabulary; unknown tokens ignored | Unseen recipes can match known tokens in limited snapshot experiments. Current USDA foods lack verified recipe/ingredient links, so actual PlateCoach catalogue coverage is not established. |
| Explicit user preferences | `score_with_preferences` accepts ingredient preferences at inference without shared-model updates | New user can obtain content preference scores; no feedback or medical attributes are fabricated. This is an optional inference control, not a learned new-user embedding. |
| Nutrition constraints | Independently checked food eligibility, applicable allergen/ingredient/tag exclusions, verified-basis nutrient budget checks | Must come from verified serving data and the same user's permitted context. Missing evidence fails applicable constraints. Food.com user targets/restrictions are absent; real-user nutritional violation rates are unmeasurable here. |
| Unavailable/prohibited | Historical recipe versions, historical exposure, actual consumption, personal target/diary training rows; review text, final aggregates and query-event rating as predictors; workouts/recovery/soreness/fatigue/weight | Excluded. No first-party PlateCoach events used in shared training. |

Cold-start transfer is technically supported by content overlap, **not empirically demonstrated useful**. The basic binary-content baseline does not handle synonyms or infer diet safety. Its new-user no-preference score is zero, which deliberately exposes the absence of information. Hybrid is an experimental combination of bias and content scores, not a production choice.

### Temporal protocol and metrics

Reuse audit-derived UTC boundaries: validation begins `2011-10-16T08:57:32+00:00`; test begins `2014-02-02T19:11:54+00:00`. Equal instants stay together. Splits remain proposed/unapproved; no final test score was opened. Fit entry points check every real training timestamp precedes validation and require matching source checksum, approved rights/protocol IDs and training/evaluation permitted uses.

Models/profiles are frozen to training history for both holdouts. Separate cohorts: known user/known item; known user/unseen item; new-to-training user; Indian-tagged positives. Each held-out event is a query at its availability instant. Full candidate universe is all recipes published by that instant excluding training-seen items, using identical filters for each method. Strict evaluation uses publication/interaction availability only and cannot certify historically valid food/safety attributes. Snapshot filtering/content experiments are separately labelled, never called historically leakage-free. Publication/label timestamps themselves remain dependent on the original snapshot's accuracy.

Observed ratings >=4 are the **proposed** binary relevance definition. A per-event query has one known positive for these metrics; Recall@10 then coincides with hit rate. Lower ratings are retained for MAE/RMSE but omitted from positive-query ranking denominators; no unobserved negative training labels are created. NDCG uses log2 rank discount and an ideal eligible-positive denominator. Users/queries with no eligible positive are counted separately. Runner summaries average NDCG/Recall per user across eligible event queries, then macro-average users; HR is the fraction of evaluable users with any hit. Per-user scores and seeded paired 95% bootstrap comparisons against popularity are implemented. These exact definitions remain subject to protocol approval. No statistical improvement/pass claim is possible yet.

Catalogue coverage is distinct recommended / union of eligible recipe IDs. Indian performance measures Indian positives in the original slate, not an easier cuisine-only reranking. Missing historical impressions mean unobserved relevance and exposure selection remain unknown; ratings cannot prove consumption, causal utility or nutrition benefit. Nutritional violations are tested on fixtures and reported as **unmeasurable** for actual Food.com users. The full-catalogue reference runner is intentionally simple and can be expensive; scalable batching/candidate caching must be benchmarked before a large approved comparison. Paired user-level uncertainty is implemented but has not been run on real data. No fabricated runtime/performance metric is reported.

## Execution and next step

```powershell
$env:PYTHONPATH = 'backend/src'
backend/.venv/Scripts/python.exe -m platecoach_ml.prepare --output data/ml05/foodcom-prepared-v4
backend/.venv/Scripts/python.exe -m pytest backend/tests/test_ml05.py backend/tests/test_foodcom_qualification.py backend/tests/test_recommendation_pipeline.py backend/tests/test_nutrition_domain.py -q
# Expected to refuse before real fitting, because approvals are unresolved:
backend/.venv/Scripts/python.exe -m platecoach_ml.experiment --bundle data/ml05/foodcom-prepared-v4
```

Real preparation completed using Python 3.11.6. Authoritative local bundle: `data/ml05/foodcom-prepared-v4/`; `manifest.json` records source/artifact/code hashes, policy and identity-key fingerprint. Earlier incomplete development runs (`v1`–`v3`) are retained locally and are not qualified bundles. Source archives and the original audit were not modified.

| Actual preparation result | Count |
|---|---:|
| recipes_total | 522,517 |
| recipes_accepted | 518,343 |
| recipe_zero_energy_unreliable | 3,111 |
| recipe_extreme_reported_serving | 317 |
| recipe_nonfood_category | 1,030 |
| interactions_total | 1,401,982 |
| interaction_before_publication | 1,367 |
| interaction_unrated_invalid_rating | 76,248 |
| interaction_orphan | 18 |
| conflicting_event_keys | 0 |
| partition_train | 1,059,479 |
| cohort_train_training | 1,059,479 |
| partition_validation | 132,435 |
| cohort_validation_known_user_unseen_item | 25,294 |
| cohort_validation_known_user_known_item | 66,325 |
| cohort_validation_new_user | 40,816 |
| partition_test | 132,435 |
| cohort_test_known_user_unseen_item | 8,158 |
| cohort_test_new_user | 98,570 |
| cohort_test_known_user_known_item | 25,707 |
| snapshot_ineligible_train | 8,435 |
| snapshot_ineligible_validation | 1,263 |
| snapshot_ineligible_test | 899 |

Snapshot acceptance is 518,343/522,517 recipes; recipe rejection categories overlap and must not be summed. Strict splits intentionally retain 4,174 snapshot-ineligible recipe identities as interaction-only benchmark subjects, without treating them as safe foods. Snapshot interactions retained: training 1,051,044; validation 131,172; test 131,536. Train-only sparsity: 128,223 users (105,023 with <5 interactions) and 234,964 recipes (184,113 with <5). No future-k-core pruning occurred.

Orphan and publication exclusion counts here use an exclusive precedence after rating validation (18 and 1,367); the baseline EDA counted overlapping raw categories (19 and 1,399). This is an exclusion-policy distinction, not a changed source snapshot. Known/new cohorts above count **rows**, unlike the prior audit cold-user counts, and use training-only knownness.

**Executed checks:** 28 focused tests passed with the existing environment (`test_ml05`, prior qualification, recommendation and nutrition-domain tests). Both full strict/snapshot runner paths and all four baselines were fitted only on synthetic fixtures. Fixture preprocessing repeated with identical output hashes. A HMAC variable-shadowing defect initially failed one test (18 passed); fixed and all 28 subsequently passed. Final modules passed `py_compile`. No whole-backend/SQL runtime suite was invoked in this ML-only task.

The actual external experiment command exited 1 with `source-bound rights and protocol approvals required before real fit`, before held-out label access/fitting. Manifest remains `rights_status=unresolved`, `protocol_status=unapproved`, `fit_allowed=false`. Git ignore checks confirm generated bundles are ignored. No actual MAE/RMSE, ranking, model-improvement or nutrition-compliance result is claimed.

Approval input must identify the matching `source_sha256`, `rights_status=approved`, `protocol_status=approved`, `rights_evidence_id`, `protocol_id`, matching canonical `policy_sha256`, `permitted_uses` containing training/evaluation and explicitly approved experiment modes. Test access additionally requires `locked_test_access_approved`. No such approval record was created by this task. These are fail-closed contract checks, not substitutes for substantive owner/source-rights review.

Next execution objective: inspect UCI 911's actual licensed files/provenance and label/cold-start distribution, without fitting. Separately obtain an owner-approved, source-bound rights decision and evaluation protocol (query versus user aggregation, relevance, thresholds, cohort/uncertainty rules and historical-content limitations). Only after those exist may an approved validation experiment be fitted; test access remains separately locked. No permission outreach is implied.
