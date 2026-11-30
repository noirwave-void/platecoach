# Expanded USDA staged catalogue — 2026-11-28

Local implementation and actual-data evidence for PC-DATA-002. No hosted Supabase query, migration, upload, frontend change, model training or fabricated interaction occurred. Original ZIPs and earlier stages were preserved.

## Inputs and identity

Inputs are the owner-downloaded ZIPs in `data/raw/usda/`. FNDDS is the `2024-10-31` download, with survey detail rows recording 2021–2023 dates. SR Legacy is the April 2018 download; food publication dates are preserved separately and are not inferred from the filename. Foundation uses the existing checksum-verified October 2026 JSON v5 stage outside Git. The downloaded Foundation CSV ZIP contains supporting tables but **no food.csv, food_nutrient.csv or food_portion.csv**; it was inspected and preserved, not treated as a complete catalogue.

| Archive | ZIP bytes | Uncompressed bytes | SHA-256 |
|---|---:|---:|---|
| Foundation CSV 2026-10-29 | 1,127,612 | 7,041,179 | e396b1ffc3ea05d1bdccbcddbfd2a4fcb42f64d37fabdacdd9c35158c4ced817 |
| FNDDS 2024-10-31 | 3,325,692 | 25,504,473 | 5ccc25ec2777a8982fbb61378a42f415316173eb11e48c9a8ba4cb19f5a4f29c |
| SR Legacy 2018-04 | 6,074,592 | 39,791,883 | b80817294b8850530aaedf2e515c02593b1824f763a0ff356e5c2081643e6fd0 |

The ZIPs total 10,527,896 bytes (10.04 MiB); uncompressed contents total 72,337,535 bytes (68.99 MiB). The separate Foundation JSON source is 9,349,340 bytes with SHA-256 `990e7731dcec30cecbbb212896a0fe4333f38c65ce7f525e2b679f0dc27658a1`.

Identity includes dataset, explicit release label, immutable input SHA-256 and FDC food ID. The 203 additional records sharing a case-insensitive name remain separate. No semantic duplicates or preparation equivalents are asserted. FNDDS food codes, SR NDB numbers, publication dates, survey dates and raw measurement/portion metadata survive; they are not model labels.

## Actual processing results

| Dataset | Accepted foods | Complete kcal/P/C/F vectors | Nutrient observations | Valid portions | Quarantined records/observations |
|---|---:|---:|---:|---:|---:|
| Foundation | 424 | 364 | 22,098 | 394 | 40 |
| FNDDS | 5,431 of 5,432 | 5,431 | 353,015 | 22,043 | 4 |
| SR Legacy | 7,793 | 7,793 | 644,125 | 14,431 | 18 |
| **Total** | **13,648** | **13,588** | **1,019,238** | **36,868** | **62** |

Quarantine comprises 40 pre-existing Foundation nutrient observations (30 missing/non-finite, 10 negative), one FNDDS food with no nutrient values (`Milk, human`, FDC 2705383), its three portions, and 18 invalid SR portions. Quarantine preserves original rows and reasons. A separate Foundation `sp gr` observation remains staged with basis-review status; it is not interpreted as a per-100g nutrient. FNDDS/SR recognized unit rows have no outstanding basis-review entries after normalizing UG to µg. Sixty retained Foundation foods lack required values; they remain staged with explicit calculation exclusion reasons. No zero fill or calorie derivation from macros occurred.

FNDDS food_nutrient values use legacy nutrient codes (e.g. 203); resolution uses the archive's `nutrient_nbr` dictionary to produce canonical IDs (e.g. 1003). Original IDs and units are retained. Empty dictionary codes are ignored, ambiguous codes cannot resolve, and unresolved/invalid observations are quarantined. SR uses canonical IDs directly. Energy priority is 2048, 2047, then 1008 with the selected ID retained. This implementation policy uses USDA's distinct energy definitions; it does not blend them. See [USDA Foundation documentation](https://fdc.nal.usda.gov/Foundation_Foods_Documentation/), [FNDDS nutrient-code crosswalk](https://www.ars.usda.gov/ARSUserFiles/80400530/pdf/fndds/2019_2020_FNDDS_Doc.pdf), and [download field definitions](https://fdc.nal.usda.gov/portal-data/external/dataDictionary) (accessed 2026-11-28). Portions are specific to their source food and data type.

## Real examples, per 100g

| Dataset / FDC ID | Food | kcal | Protein g | Carbohydrate g | Fat g |
|---|---|---:|---:|---:|---:|
| Foundation / 321358 | Hummus, commercial | 229 | 7.35 | 14.9 | 17.1 |
| Foundation / 334536 | Restaurant, Chinese, fried rice, without meat | 174 | 3.84 | 32.5 | 3.19 |
| FNDDS / 2705384 | Milk, NFS | 52 | 3.33 | 4.83 | 2.14 |
| FNDDS / 2705411 | Rice milk | 47 | 0.28 | 9.17 | 0.97 |
| SR Legacy / 167557 | Snacks, rice cakes, brown rice, sesame seed | 392 | 7.6 | 81.5 | 3.8 |

## Artifacts, size and storage estimate

Authoritative completed output: `data/staged/usda-unified-final-v1/`. `foods.jsonl` contains all observations/provenance plus calculation state; `candidates.jsonl` contains complete reference vectors; three quarantine JSONL files preserve rejected rows. `manifest.json` records per-source checksums, counts, exclusions and output hashes. `integration-audit.json` records the real candidate pipeline check. Every JSONL artifact hash was verified after generation. Earlier exploratory folders are retained; `usda-unified-v1/` has no completion manifest and is an incomplete failed run. Use the final folder above.

The five JSONL artifacts total **431,823,755 bytes (411.82 MiB)**, including a 424,603,792-byte food/provenance file and 7,194,091-byte candidate sidecar. Manifests/audit add a few KiB. Prior runs and raw archives are additional disk use. All `data/` files are ignored by Git; `git ls-files data` returned no tracked paths, and `git check-ignore` confirmed raw and staged paths are excluded.

Estimated PostgreSQL size is **330,807,352–767,225,304 bytes (315.48–731.68 MiB)**. This is a planning estimate, not a database measurement: 300–700 bytes per nutrient row including metadata/indexes, 1–2 KiB per food, and 300–700 bytes per portion. It excludes raw archives, duplicate staging vectors, application records, backups, WAL and replicas. JSONB representation, index selection, compression, source-metadata retention and actual migration import can change it substantially. No hosted capacity claim or provider plan change is made.

## Integration and checks

The unified loader verifies the food artifact checksum and streams complete FoodBasis objects into the existing candidate pipeline. Real-data `prepare_candidates(..., targets=None, consumed={})` plus `deterministic_fallback` ranked **13,588 unique source candidates**. This is a no-target offline compatibility check using reference 100g quantities; it is not a serving recommendation, model evaluation or proof of safe preparation. Unknown allergen/ingredient evidence excludes these candidates when corresponding restrictions are requested; the actual allergy-constrained check returned zero. `candidate_for_portion` uses a documented source gram weight for multiples of the entire described portion, without guessing volume density or parsing portion prose.

Full suite command from repo root: `.\backend\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend\tests -q` — **60 passed, 1 warning** (Starlette TestClient/httpx deprecation). New tests cover FNDDS code mapping, SR mapping, blank dictionary codes, invalid values/portions, missing-food quarantine, original ZIP preservation, portion scaling, source overlap identity, checksum tampering, non-overwrite behavior, and unknown-allergen exclusion. Dataset fixtures are unit-test-only; the actual results above are from real source files.

Implementation: `backend/src/platecoach_catalog/usda_catalog.py`; extended `domain_adapter.py`, `platecoach_domain/recommendations.py`; added `backend/tests/test_usda_catalog.py`. Reproduction command is in `backend/README.md`; explicit source-release arguments and a new empty output directory are required.

M0, R-45 and RG-01–RG-07 remain pending. No hosted DB or SQL fixture execution is claimed. Data are composition references, not interaction labels or an India-coverage validation. Next objective: validate the local staged-to-relational import contract and disposable-local migration/RLS evidence, then connect the catalogue repository to the service with safety evidence and missing-data behavior preserved. Hosted promotion remains separately gated.
