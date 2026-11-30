# Read-only PUBLIC-view preflight evidence — 2026-11-29

The reported stop comes from `deploy_supabase_schema.dependencies()`: a SELECT grant to PUBLIC on **any** view/materialized view outside pg_catalog/information_schema/pg_toast triggers the block. That predicate establishes an inherited privilege, not that a particular view exposes application rows. It is deliberately conservative and too broad to classify every match as an actual application-data vulnerability.

No exact hosted view name has been provided or queried in this increment, so its safety and platform provenance remain **undetermined**. No exception is enabled. A platform schema, owner named supabase_admin, extension membership, security_invoker flag or catalog-only dependency set alone does not establish a safe exception. No hosted roles, grants, views or settings were modified; all seven migration files retain their validated SHA-256 values.

## Exact owner-run command

In the PowerShell process containing the existing `PLATECOACH_MIGRATION_DATABASE_URL`:

```powershell
Set-Location 'C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach'
& '.\backend\.venv\Scripts\python.exe' '.\scripts\inspect_supabase_views.py'
```

This independent entry point verifies the seven hashes and reuses the existing target/TLS connection guards. It opens a read-only transaction and queries PostgreSQL catalogs only. It never invokes deployment main, migrations, a view, a user-defined function or application-data queries. No network/TLS troubleshooting probes, installation, role/grant changes, users or catalogue writes are performed. Exit 2 with findings is an intentional blocked review result, not a failed migration. Empty findings certify only that this predicate found no matching view, not that deployment is approved.

## Evidence collected

- Exact schema/name, owner, owner superuser/BYPASSRLS attributes, ordinary/materialized kind and security-invoker options.
- Direct relation/schema/column ACLs with grantees/grantors, effective SELECT/column SELECT/schema-USAGE for existing API/runtime/owner roles, recursive memberships and whether inherited privileges are active. Future roles' PUBLIC inheritance is explicitly noted even before runtime roles exist.
- View definition with **all SQL string and dollar-quoted literals redacted**, plus additional in-memory masking of the configured password/encoded variants. No connection URL, password, raw database error or certificate path is emitted or persisted. No application rows or function bodies are read. Definitions therefore preserve structural references but do not prove the safety of redacted expressions.
- Extension membership/version/owner from pg_depend/pg_extension. A platform schema is labelled only as a candidate; vendor ownership is not inferred from a name.
- Recursive view-to-relation dependency paths, cycle protection and explicit incomplete-evidence flag for bounded scans. Function dependencies include signature, owner, language, security-definer status and extension. Catalog-recorded function-to-table dependencies are traversed; unrecorded SQL bodies, nested function behavior, dynamic SQL, FDWs and RLS helper behavior remain unresolved and blocked.
- Base relation RLS/FORCE RLS flags, relation ownership and root-view owner SELECT/inherited-owner context. These are potential privilege paths, not proof that a caller actually sees rows. Nested security-invoker views use the invoking user's privileges; security-invoker does not automatically remove function security-definer behavior.

PostgreSQL distinguishes view-owner versus invoker base-relation privileges; functions keep their own execution semantics. See [CREATE VIEW](https://www.postgresql.org/docs/18/sql-createview.html). Platform statistics can also expose sensitive metadata: [pg_stat_statements](https://www.postgresql.org/docs/18/pgstatstatements.html) restricts other users' query text by role. These references explain why neither blanket platform exceptions nor blanket claims of application exposure are justified.

## Deployment behavior and next decision

The existing deployment check now emits this same evidence before retaining its stop. Nothing is whitelisted. A protected application/auth/vault dependency is blocked; non-system data dependencies, materialized snapshots, callable functions and truncated evidence are also blocked. Even a system-catalog-only graph remains review-required because statistics/catalog metadata and role-sensitive functions may be sensitive.

Once the actual report identifies a candidate, review its precise schema/name, ownership, extension/version provenance, canonical definition, function behavior, dependency closure and effective PUBLIC/API/runtime privileges against authoritative provider/extension sources. Only then could an exact object/definition/version/grant-bound exception be proposed with drift and malicious-wrapper regressions, consistently across preflight and post-deployment audit. No such evidence-based exception can be asserted yet. Existing migrations/security audits are unchanged and can independently reject inherited access paths.

## Executed offline evidence

`backend/tests/test_view_audit.py` covers transitive protected dependencies, cycles, recorded function paths, platform-owner/extension/invoker false assurances, incomplete scans, materialized snapshots, SQL-literal/credential redaction and JSON validity. No test connects to a database or executes view/function SQL. Complete offline backend suite: **113 passed, 1 skipped**, one existing Starlette/httpx warning. The skip is the explicitly opt-in native PostgreSQL test; its DSN was removed only from the test command's child environment to enforce offline execution. No hosted credentials were displayed or changed.

Added `backend/src/platecoach_catalog/view_audit.py`, `scripts/inspect_supabase_views.py`, `backend/tests/test_view_audit.py`; changed only the wrapper's reporting branch and repository tracking. Owner runs the command above; actual hosted classification and any exception remain pending that output. R-45/release gates remain open.
