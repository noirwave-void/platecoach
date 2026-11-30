# Catalogue ingestion readiness — PC-DATA-004 — 2026-11-28

**Current baseline — 2026-11-29:** Owner-authorized unapplied foundation correction is now revalidated on actual PostgreSQL 17.12 with pg_stat_statements 1.11 present before all seven migrations; 203 tests/no skips and full SQL security fixtures passed. Original foundation/checksum archived; six other hashes unchanged. Use `supabase/migration-manifest.json` and the updated deployment pins, not the superseded PG18 foundation hash. [Final execution evidence and read-only preflight command](PG17_BASELINE_CORRECTION_RESULTS.md). No hosted write or real catalogue import/publication occurred in this iteration. Deployment is NO-GO until the revised hosted preflight is reviewed and this baseline's deployment authorized; ingestion/publication remain separately excluded.

**Executed follow-up PC-DB-005:** Native PostgreSQL 18.7 validation completed: 84 tests passed with no skips; full SQL security fixture, role/denied-query audits and actual 13,648-row import/retry passed. Measured total serving/source metadata size 17,817,600 bytes including indexes/TOAST. See `POSTGRES_RUNTIME_RESULTS.md` for actual evidence and limits. The six original migrations plus forward correction `202611280003_runtime_permissions.sql` were exercised; the unapplied foundation audit draft was narrowly corrected after its blocking system-view false positive. Historical planning/blocked evidence below is superseded by that execution record. Hosted project remains untouched.

Local implementation only. Hosted target `platecoach` / `ublmaovyouwryajqrnwx` remains unchanged. No SQL, connection, migration, import, source approval or publication was performed there. The full master, raw archives and historical snapshots were preserved. No duplicate normalized food import or fabricated nutrition/model labels are required by this design.

## Changes and compatibility

`202611280002_serving_history_references.sql` adds `(serving_release_id, serving_source_key, serving_source_food_id)` references to meal items and recommendation candidates. `MATCH FULL` rejects partial triples; `ON DELETE RESTRICT` prevents removing referenced serving foods. Existing normalized food/custom-food IDs, ownership keys and snapshot numeric columns remain unchanged. No historical row is rewritten, converted or recalculated.

For candidates, `candidate_kind='serving_food'` uses the new triple and no legacy IDs. Legacy food/recipe kinds still require their legacy catalogue version. A serving candidate must match its impression's serving release through a composite owner/impression/release FK. Feedback still cascades through the existing owner-safe candidate keys. Version retirement never deletes foods or historical references.

New links require a visible published food. Retired rows remain readable only for a requesting owner's matching meal/event references, while source rights remain approved; rights revocation can hide source details without deleting saved meal snapshots. Snapshot writers gain SELECT on the compact catalogue only. Separate history policies avoid granting recommendation-event access to the nutrition writer. All new functions are SECURITY INVOKER; no service-role bypass or workout grant was added. Indexes cover the new referencing FK columns.

`backend/src/platecoach_catalog/references.py` provides the exact serving-reference fields for meal/event inserts, eliminating a need to manufacture old normalized food/version rows. Its restricted-role lookup only loads published complete calorie/macro vectors for new snapshots. Verified JWT transaction context remains the caller's responsibility; HTTP meal/event write endpoints are not claimed here.

The existing `serving.import_bundle` writes directly to `serving_catalog_releases` and `serving_foods`, which the new FKs reference. No importer remapping or duplicate catalogue is needed. `import_bundle` and separate `publish_release` remain the ingestion/publication boundary. Frozen-version retries, late-batch failure rollback, corrupt content rejection and failed publication preserving the previous active release are covered by the existing executable harness tests. PostgreSQL-specific behavior remains pending the runtime test below.

## Exact ordered migration procedure

Apply to a fresh disposable database first. For any existing target, compare actual applied history and object definitions to this list before execution; do not rerun migrations, repair history or overwrite legacy rows speculatively. Initial migrations use some `IF NOT EXISTS` statements that do not establish schema compatibility. The corrective foundation's adult-attestation checks can fail on old data; never fabricate attestations or delete records to make them pass.

1. `202611050001_phase2_schema.sql`
2. `202611220001_food_catalog.sql`
3. `202611270001_secure_database_foundation.sql`
4. `202611270002_recommendation_events_and_preferences.sql`
5. `202611280001_compact_serving_catalog.sql`
6. `202611280002_serving_history_references.sql`
7. `202611280003_runtime_permissions.sql` — grants recommender timezone validation required by impression checks; discovered during actual runtime validation.

`platecoach_catalog.postgres_validation.MIGRATIONS` fixes this order and a test compares it to the repository files. The validation initializer applies all six in one transaction on an empty scratch database, without reset/drop behavior. On a future authorized hosted target use reviewed migration-history tooling/transactions compatible with its established history; the scratch initializer is not a hosted migration tool.

After migrations: run the native test, the full backend suite, the existing role catalog/denied-query audits and rollback isolation fixture in their intended environment. The existing `secure_foundation_ownership.sql` contains psql metacommands; it is not raw SQL for the Python initializer. Keep its separate execution/evidence requirement. The optional native pytest supplies a raw-psycopg path for the new serving flow, but does not replace every original M0 security check.

## Actionable PostgreSQL runtime method — no Docker, WSL or Supabase CLI

Use an already available **native PostgreSQL 15+ test server**, locally or on a developer machine where these commands execute against loopback. In its SQL GUI, create a new empty database named `platecoach_validation_catalog_<unique_suffix>` owned by a test administrator. Do not use an existing application database or its data directory. If no such server exists, execute this procedure on a development machine with one; runtime evidence remains blocked until then. No installation/provider/spend is authorized by this procedure.

Set `PLATECOACH_VALIDATION_DSN` in that terminal/session using its local test credentials, with explicit `host=127.0.0.1` (or localhost/::1) and the validation-prefixed database. Do not paste credentials into chat, source or reports. Then from repository root:

```powershell
$env:PYTHONPATH = 'backend/src'
.\backend\.venv\Scripts\python.exe -m platecoach_catalog.postgres_validation --apply-to-empty-disposable
.\backend\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend/tests/test_postgres_serving_runtime.py -q
.\backend\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend/tests -q
```

The runner rejects non-loopback hosts, non-loopback `hostaddr`, service indirection, non-validation database names and any pre-existing user relation. It also checks effective libpq connection parameters. It creates minimal **test-only Auth stubs** (`auth.users`, UUID `auth.uid()`, API roles); these are not the real Supabase Auth service. Role creation affects the test cluster, so use a dedicated native test instance; never run the initializer on a shared production cluster even with a scratch database. The initializer itself performs no network discovery and prints no credentials.

The opt-in native test imports a synthetic fixture through the real psycopg importer as the ingest role, retries it, checks publication/rights denial, publishes via the separate publisher after fixture-only approval, saves a serving-backed meal and event, switches versions, verifies history/FKs, rejects cross-release event references and new retired references, rolls back publication to the old version, retries a frozen release, and checks denied workout reads. Synthetic fixture foods/users remain in the dedicated disposable test database; they are never source/master catalogue rows, hosted imports or ML labels. Actual Supabase Auth/JWT/pool and the full R-45 audit require their own evidence.

## Real-data import procedure after runtime checks

Final bundle is `data/serving/usda-final-v1/`, release `6df09e79-242a-587c-b674-ceaaba2b10ec`. It contains 13,648 foods, 13,588 complete calorie/macro vectors and 36,868 portions. The master remains `data/staged/usda-unified-final-v1/` with all observations. Keep generated artifacts ignored.

1. On the authorized validation target, use an idle psycopg connection assigned the staging-only ingest role and call `import_bundle(connection, Path('data/serving/usda-final-v1'))`. For the split login/group design, explicitly SET ROLE to the ingest group before calling. Never use the recommendation role or a client service-role key for import.
2. Retry the identical bundle; verify exactly 13,648 persisted foods and all content hashes. Confirm 13,588 complete vectors, null/zero distinction, source identities and 36,868 portion entries. Check that readers see no staged release.
3. Independently review/approve source rights and permitted serving uses using the operator process. Import does not approve sources. Use a publisher connection to call `publish_release` only after that review and count/hash checks.
4. Verify read access, source revocation behavior, owner-only retired history, version switch/rollback, FK deletion restrictions, denied ingest update/publication, and denied reader workout/weight/recovery access. Run `supabase/tests/serving_catalog_storage.sql` for actual PG/index size; prior SQLite footprint is not a PG measurement.
5. Retain referenced releases for history/rollback. Do not garbage-collect a version with meal/event references or rewrite old snapshot nutrients from the current catalogue.

These steps are authorized locally only. Hosted ingestion additionally requires explicit owner authorization plus remote-history/schema reconciliation and applicable gates. Record actual applied migration IDs, role evidence, counts, checksums and publication state; no hosted status is inferred from local tests.

## Indian-food gaps

The actual description audit has **no relevant poha dish match**. Indian poha is a flattened-rice dish; the sole raw word match (`Groundcherries, (cape-gooseberries or poha), raw`, SR FDC 173043) is fruit and is excluded. The audit also found no `khichdi`/`khichri` description. These are lexical gaps, not proof that every possible alias is absent. Do not substitute puffed rice, groundcherries, generic cooked rice or invented recipe nutrient values. Preserve the recorded idli/dosa/paneer/biryani matches and their preparation/source caveats from `COMPACT_SERVING_CATALOGUE_REPORT.md`.

## Actual evidence and remaining work

Full Python 3.11 suite: **83 passed, 1 skipped**, one existing Starlette/httpx warning. The skip is the opt-in PostgreSQL runtime test because `PLATECOACH_VALIDATION_DSN` is unset. Running the initializer without that DSN correctly failed before connecting. New executed tests validate reference payload compatibility, strict local-target guards and exact migration order/additive contract. Existing harness tests continue to pass publication, rollback and idempotency logic. No PostgreSQL migration/FK/RLS/trigger/permission execution is claimed.

Exact next objective: execute the guarded procedure on an empty dedicated native PostgreSQL test database; resolve any SQL or permission failures; run R-45/isolation/pool checks and real-bundle import/count/storage validation. Then reconcile the confirmed hosted target's history/schema under separate authorization, approve ingestion/publication as separate actions, and implement authenticated meal/event endpoints using these reference fields. M0/R-45 and RG-01–RG-07 remain pending; this migration draft alone does not close them.
