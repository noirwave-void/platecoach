# pg_stat_statements 1.11 conditional exception — 2026-11-29

**Superseding execution:** The owner subsequently authorized correcting the unapplied baseline. Both definition mismatches were reproduced and fixed, original foundation SQL/checksum archived, matching SQL exception implemented, and the actual PostgreSQL 17.12 chain/security suite passed (203 tests, zero skips). The immutable-foundation blocker described below is historical, now resolved locally. Hosted deployment remains NO-GO pending the revised consolidated preflight and explicit deployment authorization. See [final baseline results](PG17_BASELINE_CORRECTION_RESULTS.md) for current checksums, exact execution, limitations and owner command.

DB-only implementation. The owner reports `extensions.pg_stat_statements` and `extensions.pg_stat_statements_info`, owned by postgres and members of extension pg_stat_statements 1.11, as the actual hosted blockers. This increment implements source-reviewed conditions and an owner-run consolidated read-only preflight. **No hosted checks or migrations were executed by the agent.** All seven validated migration hashes are unchanged.

## One command for all remaining findings

In the terminal with `PLATECOACH_MIGRATION_DATABASE_URL` already configured:

```powershell
Set-Location 'C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach'
& '.\backend\.venv\Scripts\python.exe' '.\scripts\preflight_supabase_schema.py'
```

This is a separate, read-only entry point: no deployment main, DDL, grants, resets, reloads, source ingestion or publication. Existing target/TLS guards are reused without network/TLS troubleshooting. Independent SQL checks use savepoints so one failure does not hide the others. Output includes every collected blocker plus unavailable/inconclusive evidence. Exit 2 means review is still required. It never prints monitored SQL text, actual query IDs, user records, credentials or raw database errors.

For the HTTP profile check only, it uses an existing publishable/anon API key from the process (`SUPABASE_PUBLISHABLE_KEY`, `VITE_SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_ANON_KEY`, `VITE_SUPABASE_ANON_KEY`) or the matching entry in existing `frontend/.env.local`. It reads that selected public key only, does not persist or print it, and rejects service-role/unknown keys. If unavailable, HTTP evidence is reported as a blocker; no privilege assumption is substituted.

## Official implementation baseline

Reviewed PostgreSQL **REL_17_12** source and PostgreSQL 17 documentation:

- [1.10 → 1.11 definitions](https://github.com/postgres/postgres/blob/REL_17_12/contrib/pg_stat_statements/pg_stat_statements--1.10--1.11.sql): 49 output fields, C entry point `pg_stat_statements_1_11`, view selecting the boolean-input function, and reset signature.
- [1.8 → 1.9 info definition](https://github.com/postgres/postgres/blob/REL_17_12/contrib/pg_stat_statements/pg_stat_statements--1.8--1.9.sql): info function returning deallocation count and reset timestamp.
- [C implementation](https://github.com/postgres/postgres/blob/REL_17_12/contrib/pg_stat_statements/pg_stat_statements.c): `pg_stat_statements_internal` checks calling-role privileges of pg_read_all_stats; other-role entries mask query text and set queryid NULL unless privileged. A view's owner does not turn this invoker C function into a SECURITY DEFINER function.
- [PostgreSQL 17 module documentation](https://www.postgresql.org/docs/17/pgstatstatements.html) and [Supabase extension guide](https://supabase.com/docs/guides/database/extensions/pg_stat_statements).

The preserved local official upgrade SQL also supplied the complete 49-column/type baseline. Function and view metadata are checked against that explicit baseline; source review is not replaced by an extension-name comparison. Hosted PostgreSQL 17.12 is within the supported PostgreSQL-17/extension-1.11 combination. Other extension versions and PostgreSQL majors are rejected by this exception and require a new review.

## Exact acceptance conditions

Only the two exact ordinary views in `extensions` can qualify. Both must satisfy:

- Catalog-proven extension membership, version **1.11**, extension namespace extensions, and view/extension/function owner postgres.
- Exact expanded view SELECT shape and ordered columns/types; only ordinary PostgreSQL deparser alias variants are accepted. Filters, joins, wrappers, changed expressions, arbitrary application views or modified options fail.
- Exactly the reviewed function dependency, no other relation or function dependency, exact input/OUT argument names/modes/types and record/set-returning shape. Required C library is `$libdir/pg_stat_statements`, with the expected symbol, STRICT/VOLATILE/PARALLEL SAFE, no SECURITY DEFINER and no function-local config.
- No changed function language, symbol, signature, membership, extra data path or unknown version.
- anon/authenticated and any present PlateCoach runtime roles must not have superuser/BYPASSRLS/CREATEROLE/CREATEDB/replication attributes, access to reset(), CREATE in extensions, unauthorized monitoring/admin/predefined-role membership or unknown API-role membership. Recursive membership is inspected conservatively, including potential SET ROLE paths rather than ignoring non-inherited edges.
- A role-scoped runtime probe checks **counts only**, inside the server, for other-role entries with non-NULL queryid or unmasked text. The client never receives those texts/IDs. Zero inspected entries is inconclusive and blocks; a harmless read-only `SELECT 1` supplies an admin-role statistics baseline where tracking is active. Permission denial on the monitoring SELECT after successful role assumption establishes that SQL path is inaccessible; inability to assume a role is a blocker, not proof of denial. Role state is restored explicitly or by savepoint rollback.
- PostgREST in-database exposed-schema settings must not list extensions. An HTTPS GET to an absent sentinel resource with `Accept-Profile: extensions` must receive **406 / PGRST106**. It selects no monitoring data, follows no redirects and sends no privileged key. A configured sentinel object, accepted profile, missing key, network error, 401/404 or unknown response is blocked/inconclusive. Database metadata alone cannot prove externally supplied PostgREST configuration. This verifies the observed API profile boundary, not a promise about future configuration.

`monitoring_checks()` is shared by deployment dependency preflight and post-migration `verify()`. The post-check exempts only the **actual verified OIDs**; all other inherited view access remains denied. No hosted extension object/grant/setting is altered, and none of the seven migration files is rewritten.

## Remaining aggregate exposure and trust limits

PUBLIC SELECT intentionally retains other-role counts, timings, resource statistics, role/database OIDs and info/reset timestamps. A caller can see its own database role's query text/IDs. A shared service role is not a per-JWT/user statistics boundary: parameterized application SQL and sensitive-literal avoidance remain essential, and this exception does not declare the application production-safe or complete R-45. No application row or new database privilege is authorized by the exception. Native installed-library identity ultimately relies on the managed provider/administrator; SQL catalogs cannot attest the server binary's bytes.

## Important immutable-chain blocker found in the same review

Even if both views pass every exception condition, **the preserved `202611270001_secure_database_foundation.sql` itself rejects any effective SELECT on any non-system view for each service role**. PUBLIC SELECT is effective for newly created roles even without extensions schema USAGE, so that original assertion will abort. The standalone original SQL role audit is similarly conservative.

The consolidated report explicitly includes `immutable_foundation_migration_rejects_PUBLIC_monitoring_views`, instead of allowing another deployment attempt to discover it. The deployer also refuses to proceed under that incompatibility. Preserving all seven hashes prevents silently patching the assertion. No hidden execution-time SQL rewriting, assertion disabling or temporary managed-object permission changes were introduced. A reviewed/revalidated migration-execution baseline must reconcile this constraint before any deployment; it cannot honestly be declared resolved merely by loosening preflight. No authorization to change that validated baseline is inferred here.

## Consolidated check coverage and offline execution

The report collects database/version/TLS identity, API/Auth/extension/role dependencies, PUBLIC CREATE/definer paths, user/storage data presence, schema inventory, history/ledger/fingerprint state, both monitoring definitions, recursive role privileges, masking, API exposure, all other PUBLIC-view blockers, and immutable-chain compatibility. Query failures roll back to savepoints and are recorded rather than silently ignored. Post-migration verification is included when an existing complete deployment ledger is present. It does not repeat DNS/TCP/TLS troubleshooting or create test users.

**Tests executed:** full offline backend suite **166 passed, 1 skipped**, one existing Starlette/httpx warning. The skipped test is opt-in native PostgreSQL; no runtime/infra was started. New regressions cover legitimate info/statements definitions, spoofed names/membership/owner/library/symbol, unknown versions, modified expressions/columns/signatures, dangerous dependencies, admin/monitoring memberships, schema mutation/reset grants, masking leaks and vacuous results, SET ROLE denial versus SELECT denial, strict PostgREST-profile rejection and continuing after independent catalog errors. Seven migration hashes also verified unchanged.

Added `pgss_guard.py`, `deployment_checks.py`, `preflight_supabase_schema.py` and regression tests; updated shared credential-safe report serialization and deployer wrappers. Existing master catalogue, datasets, migrations and unrelated work were preserved. Live condition results await the owner command; no hosted acceptance, migration, grant change or release-gate closure is claimed.
