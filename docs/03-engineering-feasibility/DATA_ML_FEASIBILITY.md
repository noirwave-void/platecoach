# Data and ML Feasibility

**Reviewed:** 2026-11-20. Dataset choice remains open; no candidate dataset files were present in this checkout.

## Food recommendation formulation

Separate eligible-item retrieval, personalized scoring and deterministic safety/context rules. The model does not calculate calories or override hard constraints.

1. **Hard eligibility (deterministic):** exclude known allergens/restrictions and unavailable items; require enough verified nutrient and portion data to assess servings; apply user-selected meal occasion and explicit preferences. Unknown allergen/nutrient status is unknown, not safe. Never trade a hard restriction for a higher model score.
2. **Candidate generation:** retrieve licensed recipes/foods, related items from real interaction history, or transparent popularity/content fallbacks.
3. **Personalized ranking (ML):** evaluate implicit-feedback item-item collaborative filtering or a classical supervised interaction ranker trained on real user-item interactions; use content features such as title/ingredients/nutrient profile for cold start. Start with simple explainable methods, not deep learning.
4. **Context adjustment:** apply current remaining budget, selected meal slot (breakfast/lunch/dinner/snack), nutrition target, recency, preference and diversity with explicit rules or model features only when training data contains those contexts. Do not claim meal-slot or nutrition fit is learned from interaction data if those fields were never recorded.
5. **Explanation and feedback:** return stable candidate ID, reason codes, data provenance and model version. Ask for explicit useful/not-useful feedback. An unclicked recommendation is not automatically a dislike, and a meal log is not automatically a positive preference label.

## Cold start and ongoing learning

- New users: initialize from explicit food preferences/restrictions and chosen goals; use clearly labeled non-personalized fallback until there is evidence. Do not infer preferences from demographics.
- New recipes: use content features only when ingredients, portions and nutrition fields are valid; otherwise exclude them from constraint-sensitive ranking.
- Ongoing learning: use consented likes/saves/skips and interaction history after sufficient evidence accumulates. Add purpose notices, data minimization, deletion propagation and retention controls.

## Dataset candidates

| Candidate | Potential value | Limitations and rights | Feasibility state |
|---|---|---|---|
| Food.com Recipes and Interactions (Kaggle release) | Recipe content plus historical user-recipe reviews/interactions may enable collaborative baselines and content experiments. | Kaggle dataset listing identifies license as `UNSPECIFIED`. Rights to redistribute recipe text, train on it, or use commercially are not established. The release is old; nutrition units/portion measures, missingness, geographic/cuisine coverage and actual columns require direct audit. CSVs are absent here. | Preserve as academic benchmark candidate after direct data-card/terms and field audit; not approved production content/training data. [Dataset page](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions), [publisher's public dataset index](https://www.kaggle.com/shuyangli94/datasets). |
| USDA FoodData Central (FDC) | Official nutrient/reference data, CC0/public domain, downloadable and API-accessible; field-level documentation available. | No user-item interactions or preference labels; not sufficient to train a personalized recipe ranker. Current API guide requires data.gov key and says default 1,000 requests/hour. US food coverage cannot be assumed adequate for Indian foods. | Good candidate for nutrient facts and provenance after portion/recipe mapping, not behavioral labels. [USDA API/license](https://fdc.nal.usda.gov/api-guide/), [download data](https://fdc.nal.usda.gov/download-datasets/). |
| Open Food Facts | Crowdsourced packaged-food/barcode metadata and nutrition labels; potentially useful for branded-product lookup. | Database ODbL, individual contents DbCL, images CC BY-SA; attribution/share-alike conditions; custom User-Agent and API limits apply. Voluntary data may be incomplete or unreliable. Not a recipe catalog or preference set; India coverage/completeness needs audit. | Consider only for packaged-food lookup after license and coverage audit. [Official license guidance](https://openfoodfacts.github.io/documentation/docs/Product-Opener/api/tutorials/license-be-legal/), [official API data statement](https://github.com/openfoodfacts/openfoodfacts-server/blob/main/docs/api/index.md). |
| RecipeNLG | Large structured recipe corpus (title, ingredients, directions) could support content features. | Project access requires terms acceptance; source repository says corpus combines gathered data from other datasets. Current checked sources do not establish commercial use and underlying source rights for PlateCoach. No interaction labels. | Do not use in a real-user product until terms and source rights are cleared; even if allowed, it does not provide preference interactions. [Project repository](https://github.com/glorf/recipenlg), [dataset terms portal](https://recipenlg.cs.put.poznan.pl/dataset). |
| FitRec / Endomondo | Sequential workout/sensor logs (heart rate, speed, GPS, sport and weather) support academic fitness recommendation research. | UCSD dataset page explicitly restricts the data to academic use and prohibits redistribution/commercial use absent permission. Outdoor sport traces do not represent gym sets/reps, soreness or nutrition; GPS/heart-rate traces create sensitive-data risk. | Research-only candidate if permitted by course/research rules; not product training data without separate rights. [UCSD source and terms](https://cseweb.ucsd.edu/~jmcauley/datasets/fitrec.html). |
| UCI Smartphone HAR | Labeled smartphone sensor activity data; CC BY 4.0. | Controlled activity classes (walking, stairs, sitting, standing, lying), not strength programming, recovery outcomes or nutrition. Limited population/time context. | Educational activity classification benchmark only, not recovery recommender data. [UCI dataset card](https://archive.ics.uci.edu/dataset/240/human%2Bactivity%2Brecognition%2Busing%2Bsmartphones). |
| NHANES dietary recall | CDC dietary files have food-level 24-hour recalls and total nutrient records linked by participant sequence number. | Population survey/recalled intake, not sustained app interaction, user feedback or recipe preferences; US survey design/context. | Descriptive/population reference only; not a direct recommender interaction set. [CDC dietary analysis files](https://wwwn.cdc.gov/nchs/nhanes/tutorials/dietaryanalyses.aspx). |

**Selection rule:** specify task, geography, fields, rights to access/train/serve/redistribute, data coverage and evaluation design before choosing a source. Inspect original licenses/terms and underlying content rights; a mirror or Kaggle accessibility is not a commercial rights grant. Do not combine source databases until license compatibility is resolved. No dataset is selected here.

## Nutrition provenance and Indian relevance

Each food/recipe nutrient observation should record source ID/name, source version and retrieval date, nutrient basis (per 100 g, per serving, package serving), units, preparation state, portion conversion, and known/unknown status. Preserve externally sourced and user-entered values separately; version transformations; retain original payload/hash only where permitted. Recipe nutrient estimates require a documented mapping from ingredients and portions to reference foods; do not represent unknown serving weights as precise truth.

An India relevance audit should sample vegetarian/non-vegetarian patterns, regional dishes and names, scripts/transliteration, household measures, raw/cooked states and packaged products. Measure catalog coverage and missingness instead of assuming US/global data will suffice. No such data audit was possible in this checkout.

## Evaluation design and release gate

- Use user-wise chronological holdout where dates are reliable, and a temporal global split where appropriate. Test interactions must occur after training; held-out events must not influence any user/item feature. Freeze split rules and seeds before comparison.
- Evaluate the same eligible candidate universe for each model/baseline at the event timestamp. State how unobserved candidates are sampled; do not label them as dislikes.
- Compare fixed-seed random, training-only popularity, content-only and simple personalized collaborative baselines. Report Hit Rate/Recall@K per user, NDCG@K, uncertainty/confidence intervals, catalog coverage/diversity, cold-start performance and restriction violation counts.
- Separately evaluate nutrition/portion completeness, eligibility correctness, known restriction exclusion, candidate diversity, and empty-candidate/fallback rate. A historical click/rating holdout does not validate nutrition, safety, satisfaction or health benefit.
- Gate model release on source/license manifest, reproducible training pipeline, actual computed baseline and model results, leakage audit, safety/constraint checks, limitations/model card and rollback-able model version. Define numerical thresholds only after observed baseline evidence and owner approval.

## Serving and monitoring

Train offline in reproducible Python scripts. Store artifact, feature schema, data/split manifest, source license record, version and evaluation report. Inference should retrieve candidates, apply hard exclusions, score from a pinned artifact and return stable IDs/reasons/provenance/model version. Keep requests bounded and fail safely to eligible fallback. Monitor latency, errors, empty-candidate rate, data freshness, coverage and feedback with redacted logs. Review model and input distributions and provide disable/rollback. Retrain only after reviewed evidence of sufficient data/quality, not by arbitrary calendar assumption.

## Training and recovery intelligence

Early inputs can include logged exercises/sets/reps/load/duration/muscle groups, session RPE and user-reported soreness/fatigue/sleep. These are self-reports, not direct physiological measurements. A first release can show transparent training-volume/history summaries and conservative rules for rest/light-session prompts with uncertainty. A trained training/recovery model requires consented longitudinal logs, stable definitions, outcomes, representative populations and separate validation. Wearable integration adds APIs, consent, provenance, device bias and privacy concerns; defer pending evidence. The academic-use-only FitRec data cannot fill production training needs under current terms.

