# Owner-run hosted schema deployment — 2026-11-29

## Consolidated hosted ML handoff - owner accepted ML-14, 2026-11-30

Standalone ML development is paused at the owner's request. ML-14 is accepted as locally validated. The active DB/runtime workstream owns the remaining hosted integration through this existing deployment workflow. The next ML milestone is controlled beta evaluation after hosted integration and applicable consent/privacy approvals. Default configuration is PLATECOACH_PREFERENCE_MODE=disabled.

| Required setup | Existing implementation/evidence | DB/runtime work remaining |
|---|---|---|
| Eighth preference migration | supabase/pending-ml12.json pins 202611290001_individual_preference_state.sql, reviewed/tightened; local PG17 full-chain and two-owner evidence recorded | Obtain its separate deployment authorization; reconcile hosted seven-version baseline, then add separate expected tracking/role/schema verification through the existing deployer. Earlier seven-migration approval does not include migration eight. |
| Restricted preference persistence | PostgresPreferences and create_runtime_pool('preferences'); NOLOGIN platecoach_preference_runtime group | Provision platecoach_preference_writer LOGIN NOINHERIT with no privileged attributes/ownership, membership only in the private group, and a separate securely prompted password. Preserve existing nutrition/recommendation role boundaries. |
| Runtime credential/start path | Existing --configure-runtime / --start-runtime / --test-hosted | Extend this same workflow for the third role after migration authorization. Currently it handles only two passwords and deliberately removes PLATECOACH_PREFERENCE_DATABASE_URL from the child. Do not claim preference persistence is configured by the current command. Preserve hidden prompts, explicit rotation scope, TLS/identity checks and process-only secrets. |
| Supabase session/authentication | Refresh-aware browser SDK; verified FastAPI JWT issuer/JWKS; legacy Auth /user path | Configure public build URL/publishable key and canonical backend Auth values for ublmaovyouwryajqrnwx. Verify approved existing test-account sign-in, restore, refresh, sign-out and 401 handling. Never pass a migration/service secret to the browser or runtime child. |
| Frontend/API routing | VITE_API_BASE_URL plus development /api proxy; explicit backend origin allowlist | Configure production /api reverse proxy or HTTPS API URL and exact PLATECOACH_FRONTEND_ORIGINS. Verify actual deployed requests, redirect URLs and absence of cross-origin/auth regressions. |
| Hosted ownership and restart recovery | Local authenticated two-user RLS, private state, feedback idempotency and restart tests | Extend the existing authorized hosted-test harness for the preference contracts using the already authorized accounts. Check any additional preference test writes against that authorization; request only genuinely missing scope. Record disposable IDs, feedback versions and cleanup. Keep genuine beta enrollment inactive. |
| Deterministic recommendations | Existing published-catalogue repository and eligibility engine; missing preference configuration/storage fallback | Verify nutrient/ingredient/allergen exclusions before ranking, deterministic results in disabled mode and safe preference-storage-unavailable behavior. Keep PLATECOACH_PREFERENCE_MODE=disabled in configuration, runtime child and verification. |

**Configuration to carry through the same workflow.** Frontend VITE_SUPABASE_URL, VITE_SUPABASE_PUBLISHABLE_KEY and VITE_API_BASE_URL. Backend SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, SUPABASE_JWT_ISSUER and SUPABASE_JWKS_URL. Server-only PLATECOACH_NUTRITION_DATABASE_URL, PLATECOACH_RECOMMENDATION_DATABASE_URL and PLATECOACH_PREFERENCE_DATABASE_URL must use their distinct roles and verified direct/session endpoints. Configure exact PLATECOACH_FRONTEND_ORIGINS when needed. The existing backend/.env.example is a reference only; runtime reads process environment. Individual authorization/consent must come from the reviewed operator path, never client-selected identities.

**Hosted evidence to return here.** Confirm expected ledger and migration hash, forced RLS/private grants and role denial checks; prove two-user presentation/model ownership, transactional duplicate feedback, reset/withdrawal/deletion and restart recovery on authorized disposable test records; verify SDK refresh and production routing; record deterministic-mode and nutritional-constraint outcomes. Use the existing harness and sanitized reporting. Do not introduce another deployer, provisioning service or ML-specific hosted test script. No hosted execution took place in this handoff.

**Security maintenance.** Retain the five-package build-tool advisory register in M0_SECURITY_VERIFICATION_AND_NPM_TRIAGE.md. The 2026-11-30 addendum assesses production-static versus dev-server/build exposure and leaves actual hosting-mode confirmation open. No dependency upgrade or model work is part of this consolidation. M0/R-45 and release gates remain tracked.


## Current action: resume the committed setup

Owner reports all seven migrations committed, followed by `Schema/role/grant drift since deployment detected`; do not redeploy. The agent still has no migration/runtime environment variables or database connector, so hosted history, exact discrepancy and catalogue state cannot be independently inspected here. Original setup authorization is explicitly reused; no new approval is required within that pinned scope.

Fixed two proven comparator defects without changing any migration or ledger: tracking hashed deparsed definitions under transaction-local `search_path=public`, but verification used the restored session context; creator memberships also used an incomplete ORDER BY for duplicate member/parent keys. Native PG17 reproduces otherwise identical foreign keys, policies and trigger functions acquiring `public.` qualification when public leaves the path. `schema_state` now uses/restores a fixed public context and sorts membership ties. Legacy reconciliation accepts only an exact original digest of the same current catalog rows, including bounded equivalent tie permutations. It does not overwrite the stored hash, adopt unknown schema changes, alter grants or bypass RLS/security checks. The owner command reports the exact context-dependent object identities/fields if this explains the hosted hash; otherwise it refuses writes as unexplained drift. The precise hosted cause remains pending that live evidence.

Run from the repository root in the existing configured PowerShell terminal:

```powershell
& '.\backend\.venv\Scripts\python.exe' '.\scripts\deploy_supabase_schema.py' --resume-setup
```

This mode requires all seven committed versions, matching private hash ledger and the reviewed baseline/release. It cannot enter migration execution/tracking or request duplicate approval. It first prints live release status/food count, reconciles metadata and verifies security, then reuses the original import/integrity/publication workflow. Already-published releases receive frozen integrity and visibility verification without repeating source approval/publication; revoked source approval fails closed. No reset, ledger rebaseline or persistent test user is introduced. The reported failure occurred before the original script reached its import branch; independently started operations are still checked live.

A late workspace check found pending local `202611290001_individual_preference_state.sql` outside the approved manifest. It is preserved, not reviewed/deployed by this workstream. Resume explicitly loads and verifies only the seven approved hashes and still requires exactly those seven hosted versions; fresh deployment retains the strict file-set guard. Tampered approved files still fail. Final focused resume/config checks after this scope guard: **15 passed / 5 native-only skips**. Earlier full-suite results below predate that pending file; no claim is made that its unrelated migration contract passes this workstream's seven-file checks.

Tests this increment: full offline backend **213 passed / 32 native-only skips**, three existing warnings; focused real PostgreSQL resume/security tests **8 passed**, no migrations executed; subsequent resume/config/catalogue-state tests **21 passed / 7 native skips**, and final resume/config/consolidated checks **18 passed / 5 native skips**. Real metadata tests include commit-context restoration, equivalent creator-grant ordering, rejection of changed RLS/table grants and independent API monitoring-membership denial. Original native fixture/data and all seven migration hashes preserved; reused local server stopped after testing. These are local results, not hosted acceptance.

FastAPI configuration is prepared in `backend/src/platecoach_api/runtime_db.py` and `backend/.env.example`: `PLATECOACH_NUTRITION_DATABASE_URL` and `PLATECOACH_RECOMMENDATION_DATABASE_URL`, separate dedicated role passwords, direct/session endpoint port 5432, verify-full TLS, unopened pools capped at two connections and effective identity/privilege checks. No password is created, printed or persisted; pools/routes are not automatically activated. Runtime authentication secrets remain absent and need an independently authorized provisioning/configuration step. R-45 and actual hosted Auth/JWT evidence remain open. The history below is retained; use the resume command above now.

## Current fast-track setup — revised baseline awaiting explicit approval

Owner reports failure in the foundation migration with P0001; its message was suppressed. The migration environment variable is absent from the agent process, so hosted rollback and the exact hosted assertion remain unverified. The original role block reproduced `P0001: Role validation_nutrition_probe has a role-membership edge.` on actual PostgreSQL 17.12 under non-superuser CREATEROLE. PG17 automatically grants ADMIN membership back to a creator, a case missed by the prior superuser-only validation. This is a proven local compatibility defect, not a claimed observation of the suppressed hosted message.

Baseline **20261129-pg17-role-creator** permits only non-inheriting administrative edges to the private schema's CREATEROLE owner, granted by that owner or the bootstrap administrator. Runtime parent-role restrictions, untrusted-member denial, RLS, protected-data denial and monitoring guards remain. Redundant SUPERUSER-attribute ALTER ROLE commands on existing roles are replaced with strict attribute/connection-limit validation; non-superuser administrators cannot perform those redundant ALTERs. The matching recommendation migration audit is corrected too. Prior approved SQL/manifest are archived under `supabase/baselines/20261129-pg17-monitoring/`; five other migration hashes remain unchanged.

Revised SHA-256:

- Foundation: `baf0ff5e7fd8e30d58e9cf99f2d9ef4df21472d2dbfbe4d9d7b5a6c9f5122324`
- Recommendations: `60182f2d3bfb86ad94c1349e38f8b81250d713ad9a8b6516b4627eea4bdec183`

**Actual validation:** all seven migrations applied as non-superuser CREATEROLE on PostgreSQL 17.12 with real pg_stat_statements 1.11. Full backend suite **219 passed, no skips, 8.49 s**, three existing dependency/ML warnings. Complete two-user SQL fixture and standalone role/denied-query audits passed. New setup tests cover confirmation cancellation, atomic schema failure, migration tracking rollback, denied untrusted membership, synthetic catalogue import/publication/frozen retry, and pinned real-bundle validation. Supabase Auth is simulated and the local HTTP PostgREST boundary is explicitly mocked, not hosted proof. Both local test servers stopped cleanly. Native evidence: ignored `data/pg17-validation/platecoach_validation_pg17_20261129070521-results.json`. No real USDA database import or hosted operation occurred; master/archive checksums preserved.

The existing deployer now supports one guarded setup invocation, reusing the validated importer and publisher rather than adding a diagnostic system:

```powershell
Set-Location 'C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach'
& '.\backend\.venv\Scripts\python.exe' '.\scripts\deploy_supabase_schema.py' --setup
```

It first verifies hosted empty/rollback state or an exact tracked deployment, refuses partial/unexpected state, and runs the existing preflight. It checks all migration pins and the reviewed compact file SHA-256 `807ef595f62ebab09ba3924108ac8fea650ebb8eccc0ab3f5c11ad33bef107df` before confirmation. **Revised baseline deployment, catalogue ingestion, USDA source approval and publication are pending explicit owner authorization.** The single interactive approval names all operations, target, baseline and release:

```text
SETUP ublmaovyouwryajqrnwx BASELINE 20261129-pg17-role-creator IMPORT 6df09e79-242a-587c-b674-ceaaba2b10ec APPROVE USDA SOURCES AND PUBLISH
```

Only after that approval does it repeat preflight under the advisory lock, apply seven migrations/security verification/tracking atomically, then import the compact bundle as the restricted ingest role in its own transaction. Every reconstructed row hash is checked. Counts and row-hash aggregate are verified, provenance checked, and approved source rights plus publication committed together using the existing publisher. Frozen retry checks integrity again and authenticated-role food visibility is verified. Schema, import and publication have separate transaction boundaries; a late failure never falsely claims the already committed schema rolled back. Exact-release retries are supported; unrelated releases/user data are not adopted or reset.

Reviewed bundle: Foundation **424**, FNDDS **5,431**, SR Legacy **7,793**; total **13,648**, complete macro vectors **13,588**, portions **36,868**. Expected ordered row-hash aggregate `c15746f56a431cb280a43f1e0fec3dd409f2296a4dd05e38ae1c1ab4ac0e6a45`. Publication is checked before success is printed. Known P0001 migration assertions are now reported using pinned templates and fixed identifiers only; raw exceptions, SQL/context and credentials remain suppressed. `--check-only` performs read-only verification if the owner chooses not to authorize writes.

FastAPI can use the existing versioned serving-reference loader and verified-JWT transaction context with the validated nutrition/recommendation roles. Separate runtime connection credentials still need secure configuration; migration credentials must not enter the application. This setup does not replace the current API recommendation stub or close R-45/M0/release gates. Next action is owner review/approval and execution of this one command, then review its actual hosted completion output. The older authorization/commands below are retained as historical evidence and do not authorize this revised baseline or catalogue operations.

Owner explicitly authorizes schema deployment to `platecoach` / `ublmaovyouwryajqrnwx`, baseline `20261129-pg17-monitoring`, foundation SHA-256 `1dc3139fe3860c5a608eb1a4e6b22652646a3c7f6eef6783e7428d950221c4cc`. Owner reports consolidated hosted preflight `ready_for_schema_deployment=true`; that hosted result was not independently re-executed by the agent. The owner directs terminal execution, not independent agent deployment.

## Verified repository state

- `scripts/deploy_supabase_schema.py` recognizes the exact approved baseline, target and foundation checksum. Its seven hardcoded pins agree with `supabase/migration-manifest.json` and actual bytes of all seven migration files. Ordered version sequence verified. No deployment code or validated migration file was changed in this handoff.
- An initial READ ONLY transaction runs dependency/catalog, monitoring/role/masking/PostgREST, schema and migration-history/hash/fingerprint checks. After interactive confirmation, the script obtains its transaction-scoped advisory lock, repeats those complete checks, and requires fresh unchanged state immediately before executing the migrations.
- All seven migrations, pre-commit schema/security verification, Supabase migration history and private hash/fingerprint tracking run in one transaction. Failed checks abort that transaction. Connection loss during commit leaves an outcome that must be reconciled rather than assumed rolled back.
- After commit, a separate READ ONLY transaction rechecks the complete preflight, tracked hashes/history/fingerprint and security. A failure there is reported as post-commit, not as rollback.
- Existing schema-only scope, credential suppression, explicit target/TLS guards, interactive-only exact confirmation and already-applied/drift handling remain intact. Catalogue ingestion/publication and persistent test-user creation are absent from the deployment path.

Actual local verification used `backend/.venv/Scripts/python.exe` (Python 3.11): all seven hashes loaded and inspected without a database connection. Focused regressions executed:

```powershell
& '.\backend\.venv\Scripts\python.exe' -m pytest -p no:cacheprovider backend/tests/test_consolidated_preflight.py backend/tests/test_pgss_guard.py -q
```

**50 passed in 1.86 seconds.** Prior actual PostgreSQL 17.12 validation remains recorded in [baseline results](PG17_BASELINE_CORRECTION_RESULTS.md): 203 tests/no skips plus SQL fixtures/audits. No infrastructure or runtime validation was repeated in this handoff.

## Exact owner execution

Use the PowerShell process where `PLATECOACH_MIGRATION_DATABASE_URL` is already configured. Do not echo or paste it into logs:

```powershell
Set-Location 'C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach'
& '.\backend\.venv\Scripts\python.exe' '.\scripts\deploy_supabase_schema.py'
```

At the interactive prompt, enter exactly:

```text
APPLY SCHEMA ublmaovyouwryajqrnwx
```

**GO for this owner-run guarded schema-only deployment, conditional on its repeated live checks passing.** Do not redirect the confirmation input. Review the final COMMITTED/verification output; if a commit outcome is uncertain or post-commit verification fails, reconcile tracking before retrying. No migration repair/reset or automatic ingestion is authorized.

No hosted connection/deployment was executed by the agent. Actual hosted Auth/JWT behavior, production R-45 and remaining release gates are not declared complete. Catalogue ingestion, publication, persistent test users, paid services and unrelated settings remain unauthorized. Exact next objective: review actual owner-run deployment output and reconcile all seven applied versions and security verification before any subsequent database work.

## Persistent API startup (2026-11-29)

The API now opens configured restricted pools at lifespan startup; requests require verified Supabase JWTs. Set SUPABASE_URL=https://ublmaovyouwryajqrnwx.supabase.co, matching SUPABASE_JWT_ISSUER ending /auth/v1 and SUPABASE_JWKS_URL ending /auth/v1/.well-known/jwks.json, and SUPABASE_PUBLISHABLE_KEY. Configure PLATECOACH_NUTRITION_DATABASE_URL and PLATECOACH_RECOMMENDATION_DATABASE_URL with dedicated role credentials, session/direct port 5432, verify-full TLS. No .env file is auto-loaded.

In an existing authenticated administrator psql session, use interactive `\password platecoach_nutrition_writer` and `\password platecoach_recommendation_reader`. These prompt securely; do not put plaintext passwords in SQL Editor/history or command-line arguments. This operator password provisioning was not executed by the agent. Store URLs in a secure environment manager or read them with PowerShell Read-Host -AsSecureString; URL-encode password components. Never reuse migration credentials.

From the repository root: `& .\backend\.venv\Scripts\python.exe -m uvicorn platecoach_api.app:app --app-dir backend/src --host 127.0.0.1 --port 8000`. OpenAPI contracts at /docs and /openapi.json (local environment). Profile PUT requires adult_attested=true and attestation_version; goal POST explicitly accepts user-provided BMR/TDEE/targets (explicit-targets-v1), not a new physiological goal formula. Meal POST accepts only source/version IDs and grams, computes nutrients from published USDA and stores snapshots atomically. GET daily requires explicit local_date. Recommendations are deterministic, bounded to 500 candidates; unknown dietary/allergen labels are not inferred. Workout endpoints support date-only sessions and separate exercise/set writes; each write is atomic, not the whole multi-request workout.

ML-12 draft was reviewed/tightened but not applied; see supabase/pending-ml12.json. Its forced RLS/private role, consent/retention/version schema and full deployed-baseline runtime validation still require separate review/approval. Runtime credentials, real hosted JWT tests and restart/ownership tests on the new repositories remain pending. No experimental beta was enabled.

## Interactive runtime configuration/start

Run `& .\backend\.venv\Scripts\python.exe scripts/deploy_supabase_schema.py --configure-runtime --test-hosted` from the repository root in the terminal with PLATECOACH_MIGRATION_DATABASE_URL already set. This uses no psql/new infrastructure. At the prompt type `ROTATE RUNTIME PASSWORDS ublmaovyouwryajqrnwx` to explicitly approve rotating only the two runtime-role passwords. Enter a publishable key if absent, two distinct 20+ character role passwords twice, and the two existing authorized TEST account email/password pairs privately. No secrets are saved in files or supplied on command lines. Store your chosen passwords in your password manager. Admin preflight checks the committed ledger/hash/schema without requiring existing app/Auth records to be empty.

The child process receives dedicated role connections, canonical Supabase Auth URLs and publishable key; migration and preference credentials are removed. Runtime connections are verified before startup; the authorized test harness creates marked test data (2099-12-30), checks two-user meal isolation and restarts FastAPI to confirm snapshots persist, then leaves the server running. It creates no Auth accounts. Existing profile/goals are preserved; fixture defaults are created only if absent. If a late step fails after password commit, those entered passwords remain active; no reset is attempted.

For subsequent starts, use `--start-runtime --test-hosted` to reuse hidden-entered runtime passwords without rotating them, or omit --test-hosted for ordinary startup. Stop the running backend before starting another instance. Hosted test results remain pending until this terminal workflow actually executes. Pending eighth migration passed rollback-only native tests but has NOT been applied or authorized for hosted deployment.
