# Dataset source and rights audit

## Candidate-specific update — 2026-11-28

Food.com **Recipes and Reviews (`irkaal`)** has now been inspected from the owner-provided ZIP. It differs from the `shuyangli94` dataset discussed in the historical audit below. Its reported Kaggle licence is CC0, with current primary metadata capture unavailable; original-source permissions remain unresolved. Actual measured counts, minimized local outputs, per-serving evidence, feature/label limitations, chronological evaluation design and **not-qualified-for-training** recommendation are recorded in [FOODCOM_QUALIFICATION_REPORT.md](FOODCOM_QUALIFICATION_REPORT.md). This does not approve rights or authorize model fitting. No permission requests were initiated.


**Reviewed:** 2026-11-22 (Asia/Kolkata)  
**Scope:** Food composition, recipe content and recommendation-interaction evidence for PlateCoach's India-first product. This is a source audit and staged data-quality run. The official USDA snapshot was downloaded to a user-local folder outside the repository, inspected, and staged; no database promotion or model training/evaluation occurred.

## Decision summary

- **Selected for the food-composition catalogue:** USDA FoodData Central (FDC) **Foundation Foods**, using an official release snapshot and its CC0 1.0 terms. This is a defensible, no-cost, rights-clear source for an initial generic nutrient catalogue. Preserve the source version, record IDs, units and the documented 100-gram-or-percent edible-portion basis per observation, portions, source checksum and USDA attribution.
- **Not selected as the India-complete food catalogue:** Foundation Foods is U.S.-supply focused and not evidence of sufficient coverage of Indian foods, local preparations or brands. Its documented coverage must be measured against an India-relevant evaluation set before making coverage claims. The acquired snapshot is retained outside the repository; no food rows have been promoted to Supabase or made available in the application.
- **Recipe content:** Open Recipe Corpus is a **candidate for a separately reviewed, attributable recipe-content source**, not yet an approved production import. Its repository states CC BY-SA 4.0, source-level provenance, ingredient amounts and English/Polish content. Before acquisition/promotion, verify the exact version, per-record source/license lineage, derivation/translation state, nutrition coverage, and share-alike obligations against PlateCoach's distribution and database design. It supplies no recommendation interaction labels.
- **Recommendation interactions:** no suitable rights-cleared source is selected. Food.com provides historical ratings/reviews useful as an academic candidate, but Kaggle/third-party dataset metadata describes the files as “Data files © Original Authors” and another catalogue records no specified license; the associated paper’s citation requirement does not itself establish commercial reuse, redistribution, or model-artifact rights. Do not use for PlateCoach model training until rights are evidenced and approved. No other examined candidate had both food-recommendation signals and clear, suitable rights.
- **Release 1 trained recommender is blocked** until an appropriate real interaction/preference source and its use rights are secured. No synthetic or first-party PlateCoach event substitute is allowed under current Release 1 decisions.

## Source comparison

| Source | What it contains | Rights/provenance evidence | Suitability and disposition |
|---|---|---|---|
| USDA FDC Foundation Foods | Nutrient composition and rich sample/method/collection metadata for basic foods; portions/weights for some foods | FDC says CC0 1.0/public domain, permission not needed, attribution requested. Official downloadable releases and field documentation. | **Selected for composition ingestion**, subject to actual schema, field/units validation and India-coverage audit. Not recipes and no preference interactions. U.S.-oriented food supply; sample foods can represent forms not usually consumed and some agricultural records are on a 0%-moisture basis. Preserve those caveats and data type. |
| Open Food Facts | Crowdsourced packaged-food/product records with ingredients and nutrition labels, barcode/product metadata and possible images | Official docs identify ODbL database, Database Contents License for individual contents, CC BY-SA for images; data may be inaccurate, incomplete or unreliable. | **Not selected in this increment.** Could improve Indian packaged-food localization after a separate ODbL/share-alike and quality review; do not copy images by default. Its terms and quality require product-specific review. |
| Open Recipe Corpus | Recipe prose, ingredients/quantities, serving metadata and record-level provenance; its README reports Polish and English records, with English text machine-translated | Project identifies recipe data as CC BY-SA 4.0 and provides per-record source/license fields and attribution. | **Candidate only.** Content is not nutrient-complete or interaction-labelled, English translation status matters, and record-level license and share-alike compliance must be checked on the exact snapshot. No model labels. |
| Food.com Recipes and Interactions (Kaggle `shuyangli94`) | Recipe content plus user IDs, ratings/reviews and timestamps in a research dataset | The owner listing identifies eight downloadable files. Surfaced metadata varies: one source labels the files “Data files © Original Authors,” a recommender benchmark table maps them to ODC-ODbL, and a data catalogue records no specified license. These records do not establish a consistent, verified grant for PlateCoach commercial reuse, redistribution or model-artifact distribution. Kaggle says its license metadata is not legal advice. The research paper requests citation, which is not itself a complete commercial-use grant. | **Not selected for product/model use.** Keep as potential academic research asset only if permitted by course/owner rules. No files are present locally. Obtain rights-holder clarification before any commercial/product training, derived artifact distribution or catalogue use. |
| Allrecipes FoodRecSys-V1 | Recipe/review records (dataset listing) | Kaggle lists the license as Unknown. | **Rejected for product use** until rights are established; not a defensible substitute for the interaction gap. |
| IndicRecipeNutri (Zenodo record) | A recent India-recipe/nutrition knowledge graph; record describes synthetic collaborative interactions | Record states structured/derived fields are CC BY-NC-SA 4.0, raw recipe text is not redistributed, and interaction log is synthetic. | **Not selected.** Non-commercial share-alike terms conflict with a real product path, and synthetic interaction signals cannot serve as genuine recommender evidence. Could inform research only after terms/source review; not training/evaluation evidence. |

## Selected FDC ingestion contract

The first adapter is limited to FDC Foundation Foods. Foundation Foods documentation says reported values are based on a 100-gram or percent basis of the edible portion; the official documentation cautions that some agricultural products may be presented in forms not usually consumed and some data can be on a 0%-moisture basis. FoodData Central does not itself automatically scale portions; its documentation describes applying nutrient value × gram weight / 100. PlateCoach should preserve the original values and portions, and apply quantity scaling only when both the nutrient basis and portion grams are known.

For every imported snapshot, preserve: exact official release label, input archive/file name, SHA-256 checksum, acquisition time, source URL, CC0 1.0 license URL, normalizer version, counts of accepted/quarantined records, source FDC ID, original unit, nutrient value and portion provenance. Quarantine malformed rows, duplicate IDs, missing nutrient observations, unsupported FDC data types, and invalid amounts; never coerce unknown units or fill missing nutrient values with zero. The current code stages a reviewable bundle only; promotion into Supabase is intentionally not wired until the actual source file and database/security review are complete. The normalizer preserves each source unit and observation metadata, identifies recognized 100-gram versus percent units, and flags unrecognized units for basis review rather than scaling them.

No food records or sample data are seeded by the schema migration. Test fixtures in `backend/tests/test_fdc_ingest.py` are synthetic and are limited to unit tests; they do not establish real-world counts, coverage, model quality or recommendation evidence.

## India-first data limitations

1. FDC Foundation Foods is a U.S. reference composition source, not an India-specific packaged-food catalogue. Do not infer Indian market coverage from names or cuisine labels.
2. The reviewed recipe candidate's current language/provenance and no-nutrition/no-interaction characteristics limit its direct fit. Validate Indian recipe, ingredient, preparation and portion representation before selection.
3. Food composition, recipe content, and preference/interactions are separate data problems; no single reviewed source covers all three with suitable rights.
4. No representative India-specific reference set or coverage rubric has been defined. A deliberately narrow lexical check of selected terms returned only “Lentils, dry”; that is a search result, not a coverage estimate, and may miss local synonyms, languages and preparation names. Do not claim India coverage from it.

## Research sources (accessed 2026-11-22)

- [USDA FoodData Central](https://fdc.nal.usda.gov/) — public-domain/CC0 1.0 statement and requested attribution.
- [FDC downloadable datasets](https://fdc.nal.usda.gov/download-datasets/) — official formats, field-description availability and current release listings. The page lists Foundation Foods October 2026 and notes a corrected CSV posted 2026-11-19; this run used the October 2026 JSON file and records its SHA-256 below.
- [FDC Foundation Foods documentation](https://fdc.nal.usda.gov/Foundation_Foods_Documentation/) — use context, sample variability, preparation form, nutrient basis, portions and limitations.
- [FDC API guide](https://fdc.nal.usda.gov/api-guide/) — official access/licensing and API key handling. API keys are not needed to process a downloaded snapshot and must never be committed.
- [Open Food Facts API documentation](https://openfoodfacts.github.io/openfoodfacts-server/api/) and [license guide](https://openfoodfacts.github.io/openfoodfacts-server/docs/api/tutorials/license-be-on-the-legal-side/) — data provenance caveat and separate database/content/image licenses.
- [Open Recipe Corpus repository](https://github.com/Rippy1911/open-recipe-corpus) — stated license, schema, language and record-level provenance (project-published claims, not independent validation).
- [Food.com Kaggle dataset](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions) and [owner's Kaggle datasets page](https://www.kaggle.com/shuyangli94/datasets) — current listing plus surfaced dataset metadata and a data catalogue; the published reuse-rights record is not a clear product-use grant.
- [Kaggle license disclaimer](https://www.kaggle.com/page/license-disclaimer) — Kaggle's license metadata is not legal advice.
- [Recommender benchmark dataset table](https://github.com/ISG-Siegen/AutoML_for_Recommender_Systems) and [Canadian Urban Data Catalogue](https://data.urbandatacentre.ca/en/catalogue/generating-personalized-recipes-from-historical-user-preferences) — conflicting or unspecified third-party metadata reinforces that the underlying Food.com content rights need rights-holder confirmation.
- [Food.com submission guidelines](https://www.food.com/guidelines) — explains reviews but does not grant dataset reuse rights.
- [IndicRecipeNutri Zenodo record](https://zenodo.org/records/22537252) — record-level license and synthetic-interaction disclosure; not selected.

## Decisions, assumptions, and open blockers

**Verified facts:** source terms, source-published schemas/descriptions, repository state (no `data/` or Food.com CSVs), and implementation behavior covered by executed tests only.  
**Interpretation:** FDC is appropriate as a traceable generic composition source; not sufficient alone for Indian recipe recommendations or a trained preference model.  
**Assumptions not accepted as evidence:** that Kaggle upload implies commercial reuse; that ratings prove consumption; that ingredient text yields safe allergen data; that a U.S.-focused catalogue covers Indian foods; or that published calorie/nutrient values are clinically exact.  
**Open:** an India-relevant coverage rubric and complementary India-specific composition/packaged-food source rights; exact recipe-source snapshot/per-record audit; rights-cleared real recommendation interaction data; and owner-approved locked-test metric/threshold. The October 2026 FDC snapshot schema and file-level quality have been inspected and staged as described below. RG-01–RG-07 and R-45 remain pending/blocking where applicable.


## Reusable dataset staging command

For a future authorized snapshot, obtain the exact FDC Foundation Foods JSON release from the USDA downloads page, record the displayed release label, and place the source file under a controlled local folder outside this repository (for example `%LOCALAPPDATA%\PlateCoach\source-data\`). Then stage to a fresh, empty output folder outside Git:

```powershell
$source = "$env:LOCALAPPDATA\PlateCoach\source-data\<official-fdc-foundation-release>.json"
$stage = "$env:LOCALAPPDATA\PlateCoach\staging\fdc-foundation-<new-version>"
python -m platecoach_catalog.fdc_ingest --input $source --output-dir $stage --release-label "<exact USDA release label>"
```

Run from `backend/` with the backend package available on `PYTHONPATH` or installed in the existing environment. The adapter refuses a non-empty stage folder. Review `manifest.json`, accepted `foods.jsonl`, and every quarantine reason. This is file staging only: no Supabase records are inserted or published. Do not put the source download or staged food rows in Git. The current official snapshot and its staged bundle are outside this repository; this command documents a repeatable path for later snapshots.
## Actual snapshot and staging result — 2026-11-22

The real USDA October 2026 Foundation Foods JSON archive was downloaded from the official FDC download page to `C:\Users\sinha\AppData\Local\PlateCoach\source-data\`, outside this repository. The archive SHA-256 is `DD414CC9F1A132626BAD354EF6655972C78B44AFF14F16114DC899708663C579`; the extracted JSON SHA-256 is `990e7731dcec30cecbbb212896a0fe4333f38c65ce7f525e2b679f0dc27658a1`. The source file contained 424 Foundation food records and matched the expected `FoundationFoods` envelope and nested `foodNutrients`/`foodPortions` structures.

The final verified normalizer run wrote to `C:\Users\sinha\AppData\Local\PlateCoach\staging\fdc-foundation-2026-10-29-v5\` (outside Git) with `promotion_status=not_promoted`. A prior v4 output is preserved and was not overwritten:

- 424 food records accepted; no entire food row was rejected.
- 22,098 nutrient observations retained in normalized data; 394 portion observations across 291 foods retained.
- 40 nutrient observations quarantined: 30 had missing/non-finite amounts and 10 had negative amounts. Source values and reasons remain in the quarantine file; values were not clamped to zero.
- One source nutrient observation with unit `sp gr` was retained with an explicit basis-review flag and separate review record; it was not interpreted as a per-100-gram or percentage nutrient.
- Among foods, FDC nutrient IDs for protein (1003), total lipid/fat (1004) and carbohydrate (1005) had recognized per-100-gram observations in 407, 393 and 364 records respectively. At least one energy observation named `Energy` or `Energy (...)`, unit `kcal`, with recognized per-100-gram basis appeared in 374 records (the energy values span multiple FDC nutrient IDs). Missing nutrient fields remain missing; no zero-fill was applied.
- A small lexical check over `indian`, `curry`, `chapati`, `roti`, `dal`, `lentil`, `dosa`, `idli`, `paneer`, `biryani`, and `masala` matched “Lentils, dry” only. This is not an India-coverage statistic or evidence of adequate coverage.

The v5 manifest also records SHA-256 and row counts for each of the three JSONL outputs; the focused test suite verified these checksums. These are actual file/adapter results, not model metrics. No records were inserted into Supabase, and no application UI data source changed. The FDC source is useful for a generic composition catalogue, but the observed nutrient gaps, U.S.-focused scope, limited recipe coverage and absent preference labels mean it is not sufficient alone for PlateCoach recommendations.
