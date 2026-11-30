# User-run schema deployment script

**Owner-authorized execution — 2026-11-29:** Owner now approves the exact revised baseline and reports hosted preflight ready=true. All seven hashes rechecked locally; 50 focused regressions passed. Existing script repeats complete preflight after confirmation, commits migrations/verification/tracking atomically and verifies read-only afterward. No migration or deployment-code edits, hosted connection or independent execution occurred in this handoff. [Current execution command and confirmation phrase](HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md). Earlier authorization-pending statements below are historical; catalogue/publication/persistent test users remain excluded.

**Current baseline — 2026-11-29:** The owner-authorized foundation correction and all seven migrations have now run successfully on actual PostgreSQL 17.12 with pg_stat_statements 1.11; 203 backend/deployment tests passed, no skips, plus full SQL fixtures/audits. Shared post-deployment SQL verification was exercised; its local PostgREST HTTP boundary was explicitly mocked. Revised manifest/pins and archived predecessor are recorded in [final results](PG17_BASELINE_CORRECTION_RESULTS.md). Earlier statements below that the wrapper is only syntax-checked/seven hashes unchanged are historical. **Run the read-only preflight first; hosted deployment remains NO-GO pending review and authorization for the revised baseline.** No hosted execution was performed by the agent.

`scripts/deploy_supabase_schema.py` is prepared for the owner's PowerShell execution using the existing Python 3.11 environment. **The agent did not execute this script or connect to hosted Supabase.** Only Python AST syntax parsing was performed. The new deployment/tracking wrapper has not been integration-tested; the seven migration contents remain pinned to their successful native-validation hashes.

With `PLATECOACH_MIGRATION_DATABASE_URL` already present in that PowerShell process environment:

```powershell
Set-Location 'C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach'
& '.\backend\.venv\Scripts\python.exe' '.\scripts\deploy_supabase_schema.py'
```

The script validates a direct `db.ublmaovyouwryajqrnwx.supabase.co` endpoint with administrative user `postgres`, or an official Supabase session pooler with user `postgres.ublmaovyouwryajqrnwx`; both require database `postgres` and port 5432. It forces verified TLS (`verify-full`), using a supplied CA-file path or libpq system trust. Transaction pooling and service/hostaddr/options indirection are rejected. Certificate or network errors stop without disabling TLS or exposing raw connection diagnostics.

All seven SHA-256 values are embedded in the script; it rejects changed/extra/missing migration files. Read-only preflight checks the connected database, optional server project-ref setting, PostgreSQL 15–18 range, Auth UID/users dependencies, required API roles, pgcrypto availability, migration-role privileges, existing Auth/Storage data, application objects, PUBLIC create/definer/view paths, history and role state. Existing platform schemas are enumerated; unknown schemas block deployment.

First deployment requires empty application/history state with no custom PlateCoach roles. Partial histories, application data or manually installed objects are never automatically adopted. All seven already-applied rows are accepted only when the script's hash ledger, Supabase history and recorded schema/role/grant fingerprint match; that path verifies read-only and exits without another deployment.

After a clean preflight it requires an interactive exact confirmation:

```text
APPLY SCHEMA ublmaovyouwryajqrnwx
```

Anything else cancels with no writes. Redirected/noninteractive input is refused. The script takes a deployment advisory lock, repeats preflight and compares fingerprints, then executes the seven migrations, verifies the schema/security and writes both `supabase_migrations.schema_migrations` and a hash/fingerprint ledger in `platecoach_migrations` in **one transaction**. It does not create synthetic Auth users, import food rows, approve sources, publish a release or set runtime passwords.

Verification checks exact application tables and RLS/policies, serving history FKs, valid indexes/search index, role attributes/memberships/ownership, protected table/column permissions, privileged function/view access paths, no ingest publication privilege, no direct-client meal writes and empty application tables. A schema/role/grant definition fingerprint is retained for strict rerun drift detection. Post-commit verification is read-only. This does not prove real hosted Auth login, JWT/PostgREST behavior or two-user runtime behavior; no R-45/release gate is marked complete.

Errors expose only fixed diagnostics, deployment stage and sanitized SQLSTATE, never exception text, connection configuration or passwords. There is no connection-string file, dotenv discovery, transcript or credential logging. Migration history stores reviewed SQL/hash/version metadata only. If connection loss occurs during commit, the result can be unknown: reconcile tracking before retrying; no reset, automatic repair or destructive cleanup is implemented.

The validated migration chain reads `pg_authid` and creates restricted roles. A managed account that cannot perform those operations will be rejected or the transaction will abort. PUBLIC-readable views or privileged functions in a hosted platform schema may also block preflight. The script intentionally stops for review rather than changing unrelated platform privileges or weakening validated checks. A blocked preflight does not authorize ad hoc grants or migration edits.
