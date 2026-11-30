# Native PostgreSQL execution results — 2026-11-28

PC-DB-005. Actual native PostgreSQL validation completed. Hosted Supabase `platecoach` (`ublmaovyouwryajqrnwx`) was never connected to or changed. No paid service or infrastructure was used. Raw ZIPs, unified master and serving bundle were preserved. The master SHA-256 after validation remains `063ac396ec2c4a3001db05aaaaa282a0e10ff689d55891a4399bbe9cdd2985a4`.

## Runtime and execution

The system PostgreSQL 18 directory contained only an existing data directory, not usable binaries. No existing cluster or Windows service was changed. Downloaded the official EDB PostgreSQL **18.7** Windows binary ZIP under ignored `data/native-pg/`, verified its published SHA-256 `74f3740a2e7844118857f297c2067d226f8f2b0652de96022ce54bb27cd60a79`, and extracted bin/lib/share. [Official Windows archive route](https://www.postgresql.org/download/windows/), [EDB binary downloads](https://www.enterprisedb.com/download-postgresql-binaries).

Minimum Windows configuration actually used: extract ZIP; run `initdb -D <new-disposable-cluster> -U postgres -A trust --encoding=UTF8 --locale=C --no-sync`; start with `pg_ctl -D <cluster> -l <log> -o "-p 55441 -h 127.0.0.1" -w start`; create the validation-prefixed database; execute the guarded Python runner and psql fixtures. `--no-sync` and loopback trust were confined to this disposable, synthetic/local validation instance. No PATH edit, system installer, service registration, Docker, WSL or Supabase CLI was needed. The execution sandbox could not reliably reach its background process, so native server/client execution required approved execution outside sandbox process/network restrictions. A separate fresh cluster resolved that issue. Both task-created servers were stopped at completion; files/databases are retained under ignored `data/`.

Databases in the new cluster:

- `platecoach_validation_runtime`: synthetic fixture roles/users/foods, native pytest, full two-user SQL fixture and role/denial audits.
- `platecoach_validation_catalogue`: clean ordered migration chain, real USDA compact import/retry/publication and storage measurement. No synthetic food rows were inserted here.

**Auth is simulated:** the runner creates test-only `auth.users`, `auth.uid()` and API roles. These are not hosted Supabase Auth, GoTrue, PostgREST, real users or actual JWT verification. Fixture source approvals are local control inputs, not production rights/privacy/provider approval.

## Migration findings and fixes

The original six migrations executed in order after fixing one blocking assertion in the still-unapplied foundation draft. Its workout/recovery relation-name audit incorrectly included PostgreSQL's system recovery-statistics view. Application-schema scoping now excludes pg_catalog/information_schema/pg_toast while retaining protected application checks. Because this assertion aborted its transaction, a later forward migration could not repair it; the draft itself was narrowly corrected before any hosted application. The first failed attempt rolled back atomically and discarded no pre-existing work.

Native insertion of a recommendation impression then exposed a missing timezone-validator permission. Added **forward-only** `202611280003_runtime_permissions.sql`, granting only private-schema usage and execution of the invoker IANA validator to the recommender. Final fresh clean database executed **all seven migrations** in timestamp order, including the six originals and this correction. File hashes are in `data/native-pg/validation-final-metadata.json`.

Additional executable-test corrections:

- Expanded Auth test-stub columns to match the full SQL fixture's INSERT fields.
- Moved the SQL fixture's cross-user meal-parent FK attempt from the intentionally denied browser role to the authorized nutrition writer; otherwise it failed on permission before testing the FK.
- Corrected the standalone role audit's system-view scope. Its RPC audit now explicitly permits the exact non-definer timezone/reference-check signatures plus non-definer pgcrypto extension routines; arbitrary application RPC/definer access remains rejected. It no longer mistakes public PostgreSQL system views for application definer views.
- Made native fixture source approval reset repeatable; added cross-user retired-food invisibility and source-rights revocation assertions.

Existing real meal snapshots were not rewritten. The native test saves a fixture snapshot, switches releases, reads its retired source under the owner, rejects another subject's retired-source access, checks FK deletion protection and mismatched impression/release references, and reactivates the old version. It also rejects new references to retired foods. No duplicate normalized food storage was introduced.

## Actual checks

| Execution | Result |
|---|---|
| Previously skipped native PostgreSQL pytest | **1 passed** |
| Complete `supabase/tests/secure_foundation_ownership.sql` | **Passed**, fixture transaction rolled back |
| Two-user meals/workouts/preferences/impressions/candidates/feedback isolation | **Passed** |
| Composite workout/meal parent ownership | **Passed** |
| Protected weight/workout/profile/calculation reads denied | **Passed** |
| Definer-context, nested workout/recovery views and SECURITY DEFINER RPC denial | **Passed** against synthetic protected fixtures |
| Transaction-local claim cleanup | **Passed** |
| `backend/security/recommender_role_audit.sql` | **Passed** |
| `backend/security/recommender_denied_queries.sql` as recommender | **Passed** |
| Native publication denial, version switch/rollback, frozen import retry, retired owner reads/revocation | **Passed** |
| Full Python 3.11 backend suite with native DSN configured | **84 passed, no skips**, one existing Starlette/httpx warning |

The recommender owns **zero relations**, has no role-membership edges, no superuser/BYPASSRLS/INHERIT/CREATEDB/CREATEROLE attributes, and passes the effective-permission/indirect-access audit. The only PlateCoach membership edge is `platecoach_catalog_ingest_login -> platecoach_catalog_ingest`; both are NOINHERIT. The publisher is separate from ingest. Recovery check-ins remain deferred; denial was tested with explicit synthetic workout/recovery objects, not real recovery records.

Evidence: ignored `data/native-pg/validation-run.log`, `validation-final.log`, `runtime-results.json`, `validation-final-metadata.json`; reproducible orchestration in `scripts/validate_native_postgres.py`. The runner refuses remote/non-validation targets and uses fixed local port 55441. `--finalize` records metadata/master checksum and stops the portable server.

## Real USDA import and PostgreSQL sizes

Imported `data/serving/usda-final-v1/`, release `6df09e79-242a-587c-b674-ceaaba2b10ec`, as the restricted ingest role. Retried the identical bundle with full stored-content/hash verification: **no duplicate rows**. Initial authenticated visibility was **0 staged rows**, then **13,648** after local test publication. Subsequent whole-run retries correctly observed the already published release; the initial zero-state evidence remains in `validation-run.log`.

| Source | Foods | Complete calorie/macros | Portion entries |
|---|---:|---:|---:|
| Foundation | 424 | 364 | 394 |
| FNDDS | 5,431 | 5,431 | 22,043 |
| SR Legacy | 7,793 | 7,793 | 14,431 |
| **Total** | **13,648** | **13,588** | **36,868** |

Sorted persisted row-hash aggregate SHA-256: `c15746f56a431cb280a43f1e0fec3dd409f2296a4dd05e38ae1c1ab4ac0e6a45`. Importer also verifies the bundle file checksum, content-addressed manifest UUID, exact key set, count, every row hash and reconstructed persisted content. Missing/zero nutrient distinctions survive PostgreSQL numeric/JSONB storage.

Measured with PostgreSQL `pg_table_size`, `pg_indexes_size`, `pg_total_relation_size` after VACUUM ANALYZE:

| Relation | Table including TOAST bytes | Index bytes | Total bytes |
|---|---:|---:|---:|
| serving_foods | 13,877,248 | 3,825,664 | 17,702,912 |
| serving_catalog_releases | 49,152 | 32,768 | 81,920 |
| food_catalog_sources | 16,384 | 16,384 | 32,768 |
| **Combined** | **13,942,784** | **3,874,816** | **17,817,600 (16.99 MiB)** |

Serving-food primary key: **1,163,264 bytes**. Full-text GIN: **2,637,824 bytes**. This is a real PostgreSQL measurement, replacing the earlier surrogate-only uncertainty for this exact single-release dataset. It excludes empty application tables, retained test fixture DB, raw/master/binary files, WAL, backups and replicas. Additional retained releases increase storage. Hosted configuration/version/index maintenance may differ.

Representative authenticated full-text search `paneer` returned source FNDDS 2705740 `Cheese, paneer` (299 kcal, 15.86g protein, 22.46g carbohydrate, 15.52g fat per 100g), and 2709631 `Palak Paneer` (101 kcal, 5.42g protein, 4.28g carbohydrate, 7.02g fat). Values are source records, not invented recipe estimates. Poha flattened-rice dish and khichdi remain the previously recorded lexical gaps; groundcherries are excluded.

## Remaining blockers before hosted ingestion

No local native-PostgreSQL execution blocker remains for the exercised flows. Hosted migration/import/publication still needs explicit owner authorization, remote applied-history/schema reconciliation (including the changed unapplied foundation draft and new seventh migration), target-specific role/RLS/extension/indirect-access checks and a reviewed source-publication decision. Local simulated Auth does not validate hosted Auth/JWT/PostgREST or deployed connection-pool identity behavior, provider configuration, real-user processing, or production RG gates. M0/R-45 must not be declared globally closed solely from these local results. No hosted authorization is inferred from this validation task.
