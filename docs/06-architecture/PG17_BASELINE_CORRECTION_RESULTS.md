# PostgreSQL 17 migration baseline correction — 2026-11-29

Owner authorized local correction of the unapplied baseline after reporting an empty hosted application schema and no applied versions. **No hosted connection, schema write, permission change, catalogue upload or publication was performed in this iteration.** The baseline is locally validated; hosted deployment remains NO-GO until the revised read-only preflight is reviewed and deployment of this revised baseline is explicitly authorized. M0, R-45 and downstream release gates remain open.

## Exact definition mismatch

Reproduced both reported definition blockers on the actual PostgreSQL **17.12** extension **pg_stat_statements 1.11**, installed from official checksum-verified Windows binaries before applying migrations. Function signatures, columns, ownership and extension membership already matched. The old comparator required qualified projection identifiers:

```sql
SELECT pg_stat_statements.userid, pg_stat_statements.dbid, ...
FROM extensions.pg_stat_statements(true) pg_stat_statements(...);
SELECT pg_stat_statements_info.dealloc, pg_stat_statements_info.stats_reset
FROM extensions.pg_stat_statements_info() pg_stat_statements_info(dealloc, stats_reset);
```

`pg_get_viewdef(oid, true)` on PostgreSQL 17.12 instead emits:

```sql
SELECT userid, dbid, ...
FROM extensions.pg_stat_statements(true) pg_stat_statements(userid, dbid, ...);
SELECT dealloc, stats_reset
FROM extensions.pg_stat_statements_info() pg_stat_statements_info(dealloc, stats_reset);
```

The sole FROM function makes these projections equivalent. The alias column lists were already supported; the missing support was unqualified projected columns. This is a deparser difference, not a change to the official extension's `SELECT * FROM pg_stat_statements(true)` / info function implementation. This reproduction explains both owner-reported blockers; no raw hosted definition was newly fetched by the agent.

The replacement compares strict SQL tokens: exact ordered columns, optional exact qualifier, exact single function call, expected boolean literal, exact alias and optional complete alias column list. It preserves identifier boundaries and quoted-identifier case. No expressions, comments, strings, filters, casts, joins, additional sources or statements pass. Both pretty/non-pretty deparsers and visible/non-visible extensions search paths are exercised against actual PostgreSQL.

Sources: [PostgreSQL 17 documentation](https://www.postgresql.org/docs/17/pgstatstatements.html), [REL_17_12 1.11 SQL implementation](https://github.com/postgres/postgres/blob/REL_17_12/contrib/pg_stat_statements/pg_stat_statements--1.10--1.11.sql), [info SQL implementation](https://github.com/postgres/postgres/blob/REL_17_12/contrib/pg_stat_statements/pg_stat_statements--1.8--1.9.sql), [C caller-privilege masking implementation](https://github.com/postgres/postgres/blob/REL_17_12/contrib/pg_stat_statements/pg_stat_statements.c).

## Minimal baseline correction and audit trail

Only `202611270001_secure_database_foundation.sql` changed among the seven migration files. It adds an owner-only, STABLE, SECURITY INVOKER catalog predicate, `platecoach_private.is_reviewed_monitoring_view(oid,text)`, then adds one conditional exclusion to the existing effective-SELECT view denial. Existing application isolation assertions remain. There is no temporary revoke, managed-object alteration, SQL execution-time rewrite or blanket schema/name exemption.

The predicate and Python guard require the exact two extensions-schema views; postgres ownership of view/function/extension; verified membership in extension 1.11 on PostgreSQL 17; exact columns/types and strict view grammar; the single expected C function signature, binary path, symbol, argument modes, attributes and ownership; no unexpected relation/function dependencies; no unsafe role attributes, recursive admin/monitoring membership, reset EXECUTE or extensions CREATE privilege. API roles may not have any parent membership. Unknown versions and arbitrary application views fail closed. Python additionally requires live count-only masking evidence and PostgREST profile isolation before accepting live OIDs, both pre-deployment and post-deployment.

Original SQL is retained byte-for-byte at `supabase/baselines/20261128-pg18/202611270001_secure_database_foundation.sql`, with its audit manifest. Checksums (SHA-256):

| Foundation | SHA-256 |
| --- | --- |
| Original archived baseline | `8599c2723f25bf1433f6991261b3633fb2baec20615637f2b143a54b04c35760` |
| Revised PG17 baseline | `1dc3139fe3860c5a608eb1a4e6b22652646a3c7f6eef6783e7428d950221c4cc` |

The other six hashes remain unchanged. `supabase/migration-manifest.json` lists all seven ordered hashes and the archived predecessor. Deployment pins and manifest must agree; file-set/hash/manifest tampering stops before connection. The standalone recommender SQL audit uses the same predicate for these views and their exact backing functions. A separately discovered post-deployment verifier defect was fixed: a literal SQL LIKE percent needed escaping in a psycopg parameterized query. No other migration was modified.

## Actual native execution

Existing environment: **Python 3.11.6, psycopg 3.3.9**. Official portable PostgreSQL **17.12**, no service installation, loopback port 55443. ZIP checksum: `520c8c6f19abb3b31fa83ec5e486e2f769eedd7593d94e60a7cda8a5bfb4df91`. Prior PG18 binaries, clusters and evidence are preserved. The initial sandbox-launched server terminated with the sandbox process; execution succeeded after restarting the same dedicated local fixture outside the sandbox. No hosted network/TLS diagnosis was performed.

Final fresh database: `platecoach_validation_pg17_20261129062309`. All seven manifest-pinned migrations applied in order, atomically, with real pg_stat_statements 1.11 already present. Simulated Auth users/UUID mapping plus anon/authenticated/service_role and authenticator membership fixtures were used; service_role has BYPASSRLS and authenticator is NOINHERIT. These fixtures are **not actual Supabase Auth, JWT issuance or hosted security verification**.

Executed:

```powershell
& '.\backend\.venv\Scripts\python.exe' '.\scripts\validate_pg17_baseline.py' validate
```

The runner executed the shared post-deployment SQL verifier on the empty migrated database, then:

- Full backend/deployment regression suite: **203 passed, zero skipped, 14.56 seconds**, one existing Starlette/httpx deprecation warning.
- Actual foundation audit with legitimate monitoring views present; SQL/Python definition parity; two search paths and both deparser modes.
- Rollback-only negative mutations: changed definitions, protected profile dependency, removed extension membership, changed ownership/view options, SECURITY DEFINER, changed strictness/C binding, direct/indirect monitoring memberships, data-reader membership, BYPASSRLS, reset grants and schema CREATE. Rejected by the actual foundation audit and corresponding Python conditions. Arbitrary PUBLIC-readable views in both public and extensions also rejected; direct protected reads remained denied.
- Complete `supabase/tests/secure_foundation_ownership.sql`: two-user RLS/composite ownership, nutrition/recommendation ownership, denied protected/nested recovery paths, and transaction-local JWT cleanup passed; the fixture rolled back.
- `backend/security/recommender_role_audit.sql`: passed with the actual extension present.
- `backend/security/recommender_denied_queries.sql`: weight_logs and all three workout relations denied as expected.
- Existing actual PostgreSQL serving contract: synthetic fixture import retry/idempotency, source-approval gating, publication, rollback, historical meal nutrition snapshots, versioned recommendation/meal references and retired-reference access passed. No real USDA bundle was imported or published.
- Shared read-only monitoring evaluation: all seven API/runtime roles passed. Each observed **1,992 migration-role entries**; other-role entries ranged from 2,224 to 2,260. **Zero unmasked query text/IDs**, one info row per role. Only counts leave the database; no monitored SQL text/IDs are printed or persisted.

The local post-deployment SQL verifier and read-only shared-monitoring integration tests use an explicitly labeled **mock of the PostgREST HTTP boundary only**: no local PostgREST server or hosted HTTP proof is claimed. Real catalog, role, permission, view/function and masking queries run against PostgreSQL 17.12. Native result JSON is retained in ignored `data/pg17-validation/platecoach_validation_pg17_20261129062309-results.json`; source view metadata is in `official-definitions.json`. No existing dataset/evidence was deleted. The disposable server was stopped after validation.

The separate offline suite command `& '.\backend\.venv\Scripts\python.exe' -m pytest -p no:cacheprovider backend/tests -q` completed with **178 passed, 25 skipped, 8.42 seconds**, the same existing warning. Those 25 native-only cases intentionally require the guarded disposable DSN; the PostgreSQL-enabled execution above covers them without skips. Final checksum verification confirmed the archive and all seven manifest pins. A semantic comparison against the archived SQL confirmed that the foundation changes consist only of the catalog-predicate insertion, one conditional audit exclusion and its explanatory comment. Git confirms the native binaries, ZIP and generated evidence remain ignored.

Master catalogue SHA-256 is unchanged: `063ac396ec2c4a3001db05aaaaa282a0e10ff689d55891a4399bbe9cdd2985a4`. Raw ZIPs, staged observations, serving bundle, existing ML/application/frontend work and historical PG18 measurements are preserved.

## Consolidated hosted verification and decision

Run once in the owner's PowerShell process where the migration variable is already configured:

```powershell
Set-Location 'C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach'
& '.\backend\.venv\Scripts\python.exe' '.\scripts\preflight_supabase_schema.py'
```

It checks the revised manifest/seven hashes before connecting, enters a READ ONLY transaction, collects all independent catalog/schema/history/role/monitoring blockers with savepoints and retains the existing PostgREST extensions-profile check. Masking now reports migration-role entry counts and info-row counts as well as leak counts; empty evidence is a blocker. Monitoring access denial is separately reported as a real permission-denied result rather than an empty success. No hosted writes, migrations, test users, resets or publication occur. Credentials and monitored SQL remain suppressed.

**GO for the owner-run read-only preflight. NO-GO for hosted deployment now:** review its fresh results for this revised baseline and obtain explicit authorization to deploy this revision. Subsequent schema deployment remains schema-only and confirmation-guarded; catalogue ingestion/publication requires separate authorization. Actual hosted Auth/JWT/PostgREST/connection behavior and R-45 cannot be closed by simulated local fixtures.

Remaining exposure is deliberate and bounded, not zero: PUBLIC retains aggregate workload/timing/resource statistics, role/database OIDs and reset timestamps. Each database role can see its own query text/IDs; a shared application role is not a per-JWT statistics boundary. SQL catalogs cannot attest provider binary bytes. No application row access is authorized by this exception.
