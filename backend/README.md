# Backend local development (M0)

This is an API/authentication boundary scaffold, not a production service. Install the dev extra from this directory before running it. Keep all credentials local and synthetic; .env.example contains placeholders only. No provider project, migration, seed data, production connection or trained recommender is included.

The /v1/recommendations route requires a verified authenticated user JWT and rejects unknown request fields. It currently returns 503 after authentication; no hosted catalogue is connected and no trained model is selected. It does not access PostgreSQL. The Python nutrition domain implements deterministic source-based scaling, meal totals and remaining nutrient vectors locally.

## Local USDA catalogue

Serving history compatibility is provided by forward migration
`202611280002_serving_history_references.sql`. Use `ServingReference` in
`platecoach_catalog.references` for exact meal/candidate insert fields; do not
create duplicate normalized food rows. Historical nutrient snapshots remain
authoritative after version retirement. The new lookup uses the existing
restricted-role/JWT transaction boundary, not an HTTP endpoint by itself.

The complete execution procedure is in
`docs/06-architecture/SUPABASE_INGESTION_EXECUTION_PLAN.md`. On an existing native
PostgreSQL 15+ dedicated test instance, create an empty validation-prefixed DB,
set `PLATECOACH_VALIDATION_DSN` locally to its loopback connection, then run
`-m platecoach_catalog.postgres_validation --apply-to-empty-disposable` and
`-m pytest -p no:cacheprovider backend/tests/test_postgres_serving_runtime.py -q`.
The runner rejects remote hosts and existing user relations. Its Auth stubs are
test-only and do not replace Supabase Auth/R-45 validation. No hosted execution
is authorized by these commands.

Compact serving preparation and import are implemented in `platecoach_catalog.serving`.
From repo root with `PYTHONPATH=backend/src`, use Python 3.11:

```powershell
.\backend\.venv\Scripts\python.exe -m platecoach_catalog.serving `
  --master data/staged/usda-unified-final-v1 --output <new-empty-bundle>
```

`import_bundle(connection, bundle, batch_size=500)` accepts an idle caller-owned
psycopg connection and atomically stages bounded batches with content verification
and idempotent retries. It performs no connection discovery and never publishes.
`publish_release(connection, release_id)` is a separate privileged operator action;
do not invoke it on hosted Supabase under current authorization. The additive
`202611280001_compact_serving_catalog.sql` remains unapplied. Existing meal/event
foreign keys need a compatible serving-reference design before service writes.

For the disposable SQLite importer/footprint harness (not an application store or
PostgreSQL/RLS proof), run `-m platecoach_catalog.serving_benchmark --bundle <bundle>
--db <new-ignored-db-path>`. Final bundle: `data/serving/usda-final-v1/`. Full results,
Indian-food search caveats, measured surrogate sizes and PostgreSQL estimates are
in `docs/06-architecture/COMPACT_SERVING_CATALOGUE_REPORT.md`.

Use Python 3.11 from `.\backend\.venv\Scripts\python.exe` when running from the repository root. Run the complete backend suite with `-m pytest -p no:cacheprovider backend\tests -q`.

The `platecoach_catalog.usda_catalog` module reads FNDDS and SR Legacy CSV ZIPs directly and combines them with a checksum-verified Foundation stage. Raw archives and generated outputs under `data/` are ignored by Git. It refuses to overwrite non-empty staging folders and writes a completion manifest last; folders without a manifest are incomplete. Preserve source archives and older runs.

From the repository root, with `PYTHONPATH=backend/src`, run:

```powershell
.\backend\.venv\Scripts\python.exe -m platecoach_catalog.usda_catalog `
  --fndds-zip data/raw/usda/FoodData_Central_survey_food_csv_2024-10-31.zip `
  --sr-zip data/raw/usda/FoodData_Central_sr_legacy_food_csv_2018-04.zip `
  --fndds-release 2024-10-31 --sr-release 2018-04 `
  --foundation-stage <verified-foundation-stage> --output <new-empty-stage>
```

Source type, release checksum and FDC ID jointly identify a record. FNDDS nutrient codes map via its bundled `nutrient_nbr` dictionary; both original codes and canonical IDs survive. Energy priority is specific Atwater (2048), general Atwater (2047), then legacy (1008). Missing nutrients are never filled with zero; incomplete foods remain staged with an exclusion reason. Invalid observations go to per-source quarantine files. Portions preserve their source description and gram weight. `candidate_for_portion` scales multiples of the complete described source portion without parsing prose or guessing volume density.

`iter_candidates(stage)` verifies the unified foods checksum and streams complete foods into the existing `prepare_candidates`/`deterministic_fallback` pipeline. Its default 100g quantity is a calculation reference, not a suggested meal size. Allergy/ingredient evidence is unknown; requests requiring those checks exclude these candidates. Macro completeness does not establish clinical suitability, food preparation equivalence, India coverage or a model label. This remains local staged composition data, with no database promotion or interaction training.

The future recommender connection must use only the dedicated reader role. M0 runtime role verification is planned against the official Supabase CLI local stack in a unique temporary project with a reviewed synthetic-only fixture; do not install a standalone PostgreSQL server or use the unverified repository migration. The current PowerShell runner expects host `psql` and must be adapted to run the SQL inside the local Supabase Postgres container before execution. The inspected environment currently has no Supabase CLI or Docker runtime, so database-role proof is not yet executed and M0 cannot close.
