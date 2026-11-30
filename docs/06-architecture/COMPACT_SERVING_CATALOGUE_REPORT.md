# Compact serving catalogue — 2026-11-28

PC-DATA-003 is complete for local projection, importer logic tests, surrogate size measurement and lexical Indian-food audit. PostgreSQL migration/RLS execution remains unverified. No hosted database connection, SQL, migration, publication, paid infrastructure, frontend change or model training occurred. Original archives, the full unified master, all nutrient observations, quarantines and earlier artifacts remain preserved locally.

## Recommendation and representation

Use the compact catalogue for online search and per-100g nutrition lookup. Keep the 1,019,238 master observations and rich analytical metadata outside the serving database. Do not import a million observation rows merely to answer calorie/macro lookups. Retain 13,648 source-specific foods, including the 60 incomplete foods; only 13,588 have all four calorie/macro values and qualify for the existing complete-vector path.

The proposed additive migration is `supabase/migrations/202611280001_compact_serving_catalog.sql`:

| Relation / field | Purpose |
|---|---|
| `serving_catalog_releases` | Content-addressed UUID, manifest with master/projection hashes and all source snapshot versions/checksums, expected count, staged/published/retired state and timestamps. One published release at a time. |
| `serving_foods` primary key | `(release_id, source_key, source_food_id)` prevents name-based merging and retains historical versions. |
| Description / search | Source description plus stored `simple`-configuration tsvector and GIN index. Parameterized `plainto_tsquery('simple', query)` supports token search; arbitrary substring/fuzzy matches are not claimed. |
| Core nutrients | Nullable numeric kcal, protein g, carbohydrate g, fat g, explicitly per 100g; no macro-derived calories. Selected energy ID 2048/2047/1008 is retained. |
| Additional nutrients | Compact JSONB containing nullable fiber g, sugars g, sodium mg, saturated fat g, calcium mg, iron mg, potassium mg and vitamin D µg. |
| Portions | Source portion ID, description, amount (nullable), gram weight and measurement unit as JSONB. No duplicated raw observation metadata or prose-derived volume conversion. |
| Provenance | Dataset type, original food code/NDB number, survey dates where available, publication date, per-row hash and release reference. Full analytical/derivation records remain reachable in the checksum-pinned master. |

NULL means unavailable or unresolved, not zero. Conflicting additional-nutrient observations produce NULL rather than an arbitrary choice; the full evidence remains in the master. No averaging, physiological inference or fabricated values are used. Present values include sodium for 13,518 foods, fiber for 12,896 and vitamin D for 10,694. These include 354 observed sodium zeros, 4,594 fiber zeros and 6,335 vitamin D zeros, which remain explicit zeros. Microgram variants are normalized without losing the source unit in the master. Allergen/ingredient safety remains unknown, so nutrition completeness is not safe-food certification.

Final bundle: `data/serving/usda-final-v1/`, release `6df09e79-242a-587c-b674-ceaaba2b10ec`. Earlier `usda-v1`/`usda-v2` bundles are exploratory and retained. The master remains `data/staged/usda-unified-final-v1/` with foods SHA-256 `063ac396ec2c4a3001db05aaaaa282a0e10ff689d55891a4399bbe9cdd2985a4`.

## Import and version publication

`backend/src/platecoach_catalog/serving.py` implements projection, verification, batched import and separate publication. The preparation CLI makes no database connection:

```powershell
$env:PYTHONPATH = 'backend/src'
.\backend\.venv\Scripts\python.exe -m platecoach_catalog.serving `
  --master data/staged/usda-unified-final-v1 --output <new-empty-bundle>
```

`import_bundle(connection, bundle, batch_size=500)` accepts a caller-owned psycopg connection. It checks the canonical manifest UUID and food file checksum, requires an idle real PostgreSQL connection, validates identities/nutrients/portion weights, and uses one outer transaction with bounded batches (1–5,000 rows). A transaction advisory lock serializes retries of the same release. Source rights rows can only be staged as review-required. Conflict inserts do not overwrite existing data. Expected keys/counts, per-row hashes and reconstructed persisted row content must match; a later-batch failure rolls back the entire release, including earlier batches and newly staged source rows. Identical retries validate without duplicates; published/retired content is verified without inserting into frozen releases. The 13,648-row real bundle was imported and retried in the local harness with exactly 13,648 rows retained.

`publish_release(connection, release_id)` is a separate operator action using a separate publisher role. It uses a global publication lock, retires the prior published release and activates the selected release in one transaction. The SQL trigger requires the expected food count and approved rights for every source. Failed publication rolls back retirement of the previous version. Re-activating a retained prior version supports rollback without re-import. Ingest has INSERT/SELECT only and cannot approve rights, publish, update or delete food rows. Readers see only a published release whose sources are approved; rights revocation hides it. No actual source approval or release publication occurred here: tests use fixture-only approvals.

Publication should follow source/use-rights review, master/projected-count checks, serving QA, actual PostgreSQL permission/RLS evidence and owner authorization. Source approvals in the SQLite harness are synthetic test controls and are not RG evidence. PostgreSQL advisory-lock concurrency and role/row isolation have not been runtime-tested.

## Storage measurements and estimates, including indexes

| Representation | Measured or estimated footprint |
|---|---:|
| Full master/provenance `foods.jsonl` | 424,603,792 bytes (404.93 MiB) |
| Compact serving JSONL | 12,198,810 bytes (11.63 MiB) |
| Full normalized SQLite surrogate, tables | 319,442,944 bytes (304.64 MiB) |
| Full normalized SQLite surrogate, B-tree indexes | 61,820,928 bytes (58.96 MiB) |
| **Full normalized SQLite surrogate total** | **381,263,872 bytes (363.60 MiB)** |
| Compact SQLite surrogate, plain tables | 12,509,184 bytes (11.93 MiB) |
| Compact surrogate, PK/unique/full-text overhead | 1,482,752 bytes (1.41 MiB) |
| **Compact SQLite surrogate total** | **13,991,936 bytes (13.34 MiB)** |
| Full normalized PostgreSQL planning range | **315–732 MiB** including observation indexes/metadata |
| Compact PostgreSQL planning allowance | **20–35 MiB per retained release**, including indexes and headroom |

The full surrogate loaded all 13,648 foods, 1,019,238 observations and 36,868 portions using text UUIDs, metadata and seven B-tree indexes matching the original catalogue's PK/unique/name/version shapes. The compact surrogate loaded and retried the real bundle using the importer with the composite PK, one-published constraint and an FTS5 search index. It was vacuumed; index/FTS overhead is the difference from a copy of the same source tables without indexes. Measured compact reduction is about 96.3% relative to the full surrogate.

**These are SQLite measurements, not measured PostgreSQL/Supabase sizes.** The installed `C:\Program Files\PostgreSQL\18` directory contains only an existing data directory; the requested `initdb` executable was absent. That data directory was not opened or changed, and no new server/runtime was installed. The benchmark is an isolated test harness, not an alternate application persistence platform.

The compact PostgreSQL allowance starts from roughly 12 MiB measured serialized/table payload, permits 12–24 MiB for heap/JSONB/TOAST and stored search vectors, 1–2 MiB for keys, 1–4 MiB for GIN, plus page/metadata headroom. This is an estimate, not a guarantee: PostgreSQL numeric, UUID, JSONB and TOAST layouts differ from SQLite text storage; GIN pending lists and index maintenance also affect size. Retaining two full releases for rollback roughly doubles catalogue storage to 40–70 MiB before WAL, backups, replicas, application tables or transient import overhead. Capacity decisions require an actual authorized PostgreSQL import/measurement.

`supabase/tests/serving_catalog_storage.sql` provides read-only `pg_table_size`, `pg_indexes_size`, and `pg_total_relation_size` queries for that later measurement, including TOAST and indexes. [PostgreSQL storage functions](https://www.postgresql.org/docs/current/functions-admin.html#FUNCTIONS-ADMIN-DBSIZE) and [GIN maintenance guidance](https://www.postgresql.org/docs/18/gin.html) were reviewed on 2026-11-28. No index was dropped or built on a hosted project.

## Existing migration chain review

1. `202611050001_phase2_schema.sql`: user tables; preserve. It is not a catalogue import migration.
2. `202611220001_food_catalog.sql`: full analytical observation schema. Its food nutrient-basis constraint accepts Foundation's legacy basis string only; a full FNDDS/SR import would need a forward correction accepting `per_100g_edible_portion`. The compact projection avoids that import but does not silently change the old schema.
3. `202611270001_secure_database_foundation.sql`: source-rights filters, staged-only ingest and role restrictions remain relevant. Its read/grant audit must be re-run against any extended schema; this task does not close R-45.
4. `202611270002_recommendation_events_and_preferences.sql`: candidate and meal-item foreign keys refer to old `catalog_foods`/version IDs. **The new serving keys are not drop-in replacements for those FKs.** Before service write integration, add a reviewed compatible serving-reference FK/snapshot design; do not insert fake normalized rows or bypass these constraints to save meals/events. The current API remains unconnected.
5. New `202611280001_compact_serving_catalog.sql`: additive release/food tables and search index, with no master-table drop or data seed. Existing migrations were not edited. Only the compact serving tables should be imported for the recommended online representation. Preserve full observation imports as an explicit optional separate storage choice.

No existing migration or new migration was executed against PostgreSQL. Static checks and SQLite import logic tests are not Supabase SQL/RLS proof. Full chain reconciliation, existing-row compatibility, new source/read grants and publication permissions remain required before hosted use.

## Indian-food lexical coverage of the actual snapshot

Searches are case-insensitive word/phrase regexes over all actual descriptions. Counts include distinct source/version records and are **not** a representative coverage percentage or proof of equivalence to Indian preparation. All matches below have complete calorie/macro vectors.

| Search family | Raw matches | Interpretation/examples |
|---|---:|---|
| Rice | 455 | Broad group including flour, rice milk and mixed dishes; not 455 Indian rice dishes. |
| Whole-wheat flour / atta | 2 | SR whole-grain wheat flours; no record explicitly named atta. |
| Chapati / roti | 3 | FNDDS 2707713 `Bread, chappatti or roti`; SR plain/whole-wheat commercial forms. |
| Naan | 3 | FNDDS and commercial SR forms. |
| Lentils / dal | 25 | Generic lentil forms, not validated local dal recipes. |
| Chickpeas / chana | 18 | Generic dried/canned/flour preparations. |
| Kidney beans / rajma | 12 | Generic beans; no inference of a rajma curry recipe. |
| Paneer | 2 | FNDDS 2705740 `Cheese, paneer`; 2709631 `Palak Paneer`. |
| Curd / yogurt | 159 | Broad dairy matches include cottage-cheese curds/flavored yogurt; not a dahi-specific count. |
| Ghee | 2 | FNDDS clarified butter and SR clarified butter. |
| Idli | 1 | FNDDS 2708346 `Idli`. |
| Dosa | 2 | FNDDS 2708347 plain; 2709129 with filling. |
| Sambar | 1 | FNDDS 2707430 vegetable stew. |
| Upma | 1 | FNDDS 2709128. |
| Biryani | 3 | FNDDS meat, chicken, vegetable variants. |
| Paratha | 2 | FNDDS bread plus SR commercial frozen whole-wheat form. |
| Samosa | 1 | FNDDS 2708730. |
| Khichdi / khichri | 0 | No description match for these terms. |
| Poha / flattened or beaten rice | 1 raw, **0 relevant** | The match is groundcherries (`cape-gooseberries or poha`, SR 173043), not flattened rice. |

The broader `Indian` search has seven raw matches including Navajo squash; it must not be counted as seven South Asian dishes. The full regexes, per-source counts and example IDs live in `data/serving/usda-final-v1/indian-coverage.json`. The data materially improve generic staple/dish availability, but preparation, regional ingredient/portion differences, branded products, recipe variance and local nutrient validation remain open. No aliases were used to fabricate extra foods or nutrients.

## Tests, files, next objective

Command: `.\backend\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend\tests -q` — **66 passed**, one existing Starlette/httpx deprecation warning. New tests cover projection null/zero/conflicts, microgram normalization, batched retries/frozen releases, later-batch rollback, checksum/manifest integrity, stored-content corruption, failed publication retaining the old active version, and static migration structure. The real-bundle harness import/retry also passed. Harness SQL translation does not exercise PostgreSQL locks, trigger permissions, RLS or GIN.

Added `serving.py`, `serving_benchmark.py`, `test_serving_catalog.py`, the additive migration and read-only size-query file; generated bundles/benchmarks are ignored under `data/serving/`. Updated README/current tracking records. No owner action is required for the completed local preparation. Next objective is authorized disposable-PostgreSQL migration/import/publication/RLS tests and exact PG size measurement, followed by compatible meal/event source references and catalogue repository integration. Hosted migration/publication remains gated. M0/R-45 and RG-01–RG-07 remain pending.
