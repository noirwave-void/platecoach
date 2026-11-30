# M0 Closure Evidence — PostgreSQL Security and Dependency Triage

**Checked:** 2026-11-20  
**Scope:** M0 closure only. No external provider, production migration, deployment, package remediation, data directory, database service, or system configuration was changed.


## Superseding M0 plan — Supabase CLI local stack (2026-11-22)

**Owner correction:** Do not install or run a standalone PostgreSQL server as a separate test database. Use the official Supabase CLI local stack for M0 runtime database verification. No commands in this plan have been executed. The 2026-11-20 standalone-PostgreSQL tool discovery and stopped runner result below remain historical evidence only; they do not authorize that installation path.

### Environment inspected

- Windows registry reports `Windows 10 Home Single Language`, display version `26H2`, build `26300`; architecture is `AMD64`. The edition/version/build combination is inconsistent with the Windows release naming in Docker's current compatibility table. Confirm the actual Windows release and servicing status with `winver` before any installation.
- Node.js `v22.19.0` and npm `11.5.2` are available. Supabase documents Node.js 20+ when the CLI is run through npm/npx. Supabase CLI itself is not installed.
- Docker CLI/Desktop was not found. WSL exists as a Windows command, but `wsl --status` and `wsl --list --verbose` returned `Wsl/E_ACCESSDENIED` in this environment; WSL version/distributions could not be verified. No system-service changes were made.
- C: has approximately 58.2 GB free. RAM could not be queried because CIM access was denied and `systeminfo` returned no readable result. Supabase recommends at least 7 GB RAM for the full local stack; Docker's current Windows WSL2 requirements list 8 GB system RAM, WSL 2.1.5+, virtualization, and a supported Windows release. RAM and compatibility are therefore **not yet confirmed**.

### Minimum prerequisites before local execution

1. A currently supported 64-bit Windows release and compatible x86-64 hardware with virtualization enabled. On Windows Home, Docker Desktop uses the WSL 2 backend for Linux containers. Docker documents WSL 2.1.5+ and 8 GB physical RAM for WSL2 operation; the full Supabase stack recommends at least 7 GB. Confirm RAM, BIOS/UEFI virtualization and WSL status first.
2. An approved Docker-compatible container runtime available and running. Supabase recommends Docker Desktop on Windows. Installing it or enabling/updating WSL can require approval, elevation, system-feature changes and a restart; obtain approval before doing any of those. Do not register/start another database Windows service.
3. Official Supabase CLI. If invoked via npm/npx, Node.js 20+ is required; the detected Node 22.19.0 meets that version floor. CLI install/download is also not performed in this task.
4. Sufficient disk for the full Supabase container images and volumes. The detected 58.2 GB free is recorded, but the docs do not define a minimum disk figure; recheck before image downloads.

### Isolated local execution design (after prerequisites and authorization)

- Work in a unique disposable directory under `%LOCALAPPDATA%\PlateCoach\supabase-m0-test\`, not the application repository. Do not link/sign in to a hosted project. Do not run the existing `supabase/migrations/202611050001_phase2_schema.sql`; it remains unverified. Start from a clean CLI fixture with only the reviewed synthetic schema, policies, roles, views, functions/RPCs and test data.
- Configure the local database port as `55432` and bind published services to `127.0.0.1` only. Preflight the port before starting. Keep test credentials in process environment only; use no real-user or production data.
- Pin and record the CLI and local Supabase/PostgreSQL service versions. Start the local Supabase stack with only needed services if practical. The first start downloads container images; it is not a hosted project and does not consume Supabase cloud quota, but requires the approved local runtime and network/disk.
- Run role catalog assertions as the local Postgres administrative role against that fixture, then run denied queries as the restricted recommender role. The existing PowerShell runner currently expects host `psql`; before use, adapt the M0 runner to execute `psql` inside the Supabase Postgres container or an equivalent local-stack path. Do not install a standalone database server to satisfy the old host-`psql` assumption.
- Include synthetic `weight_logs`, workout tables and a clearly test-only recovery relation; add representative views, `SECURITY DEFINER`/invoker functions and RPCs that attempt direct and transitive exposure. Assert the recommender role has no direct or indirect access, including through nested views, functions, RPCs, ownership chains or inherited privileges. This fixture tests the exclusion boundary; it does not implement or authorize a recovery-check-in product workflow.
- Create two synthetic Auth users locally. Exercise real local-issued JWTs through local Auth/PostgREST and the FastAPI boundary for subject derivation, invalid/expired/wrong issuer/audience tokens and client `user_id` spoofing. Separately test transaction-local claims, RLS row isolation, denied direct/indirect queries, and reused pooled connections after success, failure and cancellation. SQL-only `SET ROLE`/claim tests do not substitute for signed-token API tests.
- Capture exact CLI/container versions, commands/exit codes, role flags/memberships/ownership/effective grants/RLS policies, positive and negative query results, A/B isolation, JWT outcomes and connection-reuse outcomes. Only actual passing local runtime results count as M0 evidence. Stop the stack and retain/remove only its uniquely named disposable directory according to the approved cleanup plan.

### What the local stack can and cannot prove

| Verification | Local Supabase CLI stack | Hosted Supabase project required? |
|---|---|---|
| PostgreSQL role flags, memberships, object ownership, schema/table/sequence/function privileges, RLS policies and enforced rows | Yes, against the exact reviewed synthetic fixture/migrations actually loaded | To prove the same state is present in any hosted deployment, yes |
| Cross-user RLS and denied access through direct relations, nested views, functions and RPCs | Yes, using two synthetic local Auth accounts and the local runtime role | To prove hosted project behavior, yes |
| Local Auth JWT issuance, FastAPI signature/issuer/audience/expiry checks, subject derivation and spoof rejection | Yes, against local Auth signing configuration | Yes, to verify actual hosted Auth signing keys, issuer/audience configuration and hosted integration |
| Transaction-local claims and pooled-connection cleanup/reuse | Yes, with the same FastAPI/DB code and local stack | Hosted runtime/network/pool configuration must also be checked before release |
| Exact hosted schema, hosted roles/grants/policies, production key configuration, deployed service secrets/networking | No | Yes; requires a separately authorized hosted project and relevant gates |
| Region, provider terms, backups/restore, operational support and production deletion behavior | No | Yes; RG-04/RG-07 and separate approval apply |

Local passing tests do not establish hosted configuration or pass RG-01–RG-07. No hosted project is needed or authorized for local M0 tests. M0 can establish local runtime security evidence; hosted deployment parity/security remains a later, separately authorized gate.

### Official references reviewed 2026-11-22

- [Supabase CLI: getting started](https://supabase.com/docs/guides/local-development/cli/getting-started) — CLI runs the Supabase stack locally; npm/npx requires Node 20+; Windows needs a container runtime.
- [Supabase local development](https://supabase.com/docs/guides/local-development) — Docker-compatible runtime prerequisite, localhost-only binding guidance and local stack scope.
- [Supabase CLI reference: `supabase start`](https://supabase.com/docs/reference/cli/supabase-start) — full stack service startup and 7 GB RAM recommendation.
- [Supabase database testing](https://supabase.com/docs/guides/local-development/cli/testing-and-linting) — `supabase test db` uses pgTAP for local Postgres tests.
- [Docker Desktop Windows installation requirements](https://docs.docker.com/desktop/setup/install/windows-install/) — Windows/WSL2 compatibility, WSL 2.1.5+, virtualization and 8 GB system RAM.

**Current blocker:** No Supabase CLI or Docker-compatible runtime is available in the inspected environment; WSL status and RAM remain unverified. Do not install/enable prerequisites until separately approved. R-45 remains open; M0 remains incomplete.

## Historical standalone PostgreSQL toolchain assessment (2026-11-20; superseded by the Supabase CLI plan above)

| Tool | Detection result |
|---|---|
| Docker CLI / daemon | Docker command absent; no daemon service detected. |
| WSL | `wsl.exe` exists; WSL 2 is the default. No installed distribution was listed. |
| PostgreSQL executables | `psql`, `initdb`, `pg_ctl`, and `postgres` were not found on PATH. |
| PostgreSQL 18 installation | `C:\Program Files\PostgreSQL\18` exists, but its `bin\psql.exe`, `initdb.exe`, `pg_ctl.exe`, and `postgres.exe` are absent. |
| PostgreSQL service | No PostgreSQL service was detected. |
| Existing PostgreSQL data | A PostgreSQL 18 data directory is present. It was not opened, inspected, started, stopped, reused, or modified. |

No suitable isolated toolchain was available. No software was installed and no system service/configuration was changed. No temporary database, schema, fixture, role, or test data was created.

The security runner was invoked with unused credentials addressed only to `127.0.0.1:65432`. Exact result:

```text
RUNNER_ERROR: psql was not found. Install/use the approved local PostgreSQL toolchain; no remote database will be used.
Exit code: 2
```

The runner stopped before any connection attempt. Neither `backend/security/recommender_role_audit.sql` nor `backend/security/recommender_denied_queries.sql` executed. Therefore there is no live catalog evidence for table ownership, role flags/membership, effective grants, RLS behavior, object dependencies, cross-user isolation, denied queries, or pooled-connection claim cleanup. Static SQL contract tests do not establish these runtime facts. R-45 remains **Open / blocking** and M0 cannot close.

## npm vulnerability triage

The earlier registry-backed frontend audit snapshot reported **5 vulnerable package entries: 2 moderate, 3 high, 0 critical**. The production dependency audit reported **0 findings**. All five entries below are in the development/build dependency tree, not the production dependency tree.

| Package and installed version | Severity / dependency path | Advisory impact and affected range | Patched version / safe action |
|---|---|---|---|
| `baseline-browser-mapping@2.10.42` | Moderate; transitive under Browserslist/build data | GHSA-w5vr-8v7q-w6rv: invalid input can terminate the process; affected `>=2.0.0 <2.11.0`. | `2.11.0+`; update the transitive lockfile resolution within its declared `^2.10.12` range, then rerun tests/build/audit. |
| `browserslist@4.28.2` | High (two advisories); transitive build tooling | GHSA-c83g-rgw3-j3cx: unbounded query-cache growth; GHSA-73wf-gq98-2v4g: crafted stats can crash/prototype-write; both affect `<=4.28.6`. | `4.28.7+`; targeted compatible transitive update and verification. |
| `esbuild@0.21.5` | Moderate; `vite@5.4.21 -> esbuild` | GHSA-67mh-4wv8-2f99: dev-server source exposure under specific serving conditions; affected through `0.24.2`. | `0.25.0+`; Vite 5's `^0.21.3` dependency range cannot take this fix by a transitive patch alone. Upgrade Vite to a compatible patched major/minor line instead of forcing an override. |
| `source-map-js@1.2.1` | High; transitive PostCSS/build chain | GHSA-68fv-2mgg-jv7q: event-loop denial of service on indexed source maps; affected `<1.2.2`. | `1.2.2+`; targeted compatible lockfile resolution within `^1.2.1`. |
| `vite@5.4.21` | High; direct dev dependency | Multiple dev-server issues; the original audit proposed `vite@8.3.8`, a major upgrade. | Vite `6.4.6` is a compatible intermediate target for the existing `@vitejs/plugin-react@4.7.0` peer range and includes current Vite fixes as of this check. Vite 8 requires upgrading the React plugin (4.7.0 declares support only through Vite 7) and is a larger compatibility change. |

**Additional advisory found during current-source review:** GitHub published GHSA-p4f5-76q4-ffq7 on 2026-11-10, a critical arbitrary-code-execution issue affecting Vite `>=4.0.0 <=6.4.5` when a dev server is explicitly exposed to the network. This also affects installed Vite 5.4.21. The Vite maintainers list `6.4.6` as patched. The package audit endpoint could not be refreshed in this environment on this pass because the registry hostname lookup failed (`getaddrinfo ENOTFOUND registry.npmjs.org`); this newer finding was checked directly against the official Vite/GitHub advisory source.

**Recommendation:** Do not run blanket `npm audit fix` or force an esbuild override. Schedule a focused dependency change: move Vite to `6.4.6` (plugin-react 4.7.0 supports Vite 6), refresh compatible transitive resolutions for Browserslist, baseline-browser-mapping, and source-map-js, inspect the lockfile diff, then rerun frontend typecheck, tests, production build, and registry-backed `npm audit`. Vite 5 to 6 is a major-version change with potential configuration/plugin behavior differences; validate it explicitly. This task did not change `package.json` or `package-lock.json`.

## Validation actually performed in this closure pass

| Check | Result |
|---|---|
| Frontend typecheck | `npm run typecheck` passed. |
| Frontend tests | `npm test`: 32 passed, 0 failed. |
| Production frontend build | `npm run build`: passed with Vite 5.4.21; build output was emitted under `frontend/dist`. |
| Python test collection | 13 backend tests collected. |
| Python auth/transaction unit tests | `backend/tests/test_auth_boundary.py`: 4 passed. |
| Python API test module | Stalled on its first TestClient case in this execution environment and was interrupted; no pass is claimed for that module in this pass. |
| Complete Python suite | Not validated in this pass; an earlier command using the wrong interpreter failed collection (`psycopg` and `jwt` absent). |
| PostgreSQL runtime audit | Not run: no PostgreSQL toolchain / `psql`; runner safely exited before connecting. |
| Current package audit refresh | Blocked by DNS resolution failure to `registry.npmjs.org`; the prior 5-entry audit snapshot is distinguished from the additional official Vite advisory noted above. |

## M0 exit decision

**M0 remains in progress.** Mandatory PostgreSQL role/security verification is not complete. R-45 stays Open / blocking; RG-01–RG-07 stay pending. No M1 work, external provider project, production migration, deployment, paid service, dataset/model selection, or system-service change occurred.

## Sources reviewed

- [GHSA-w5vr-8v7q-w6rv — baseline-browser-mapping](https://github.com/advisories/GHSA-w5vr-8v7q-w6rv)
- [GHSA-c83g-rgw3-j3cx — Browserslist cache growth](https://github.com/browserslist/browserslist/security/advisories/GHSA-c83g-rgw3-j3cx)
- [GHSA-73wf-gq98-2v4g — Browserslist stats handling](https://github.com/browserslist/browserslist/security/advisories/GHSA-73wf-gq98-2v4g)
- [GHSA-67mh-4wv8-2f99 — esbuild](https://github.com/evanw/esbuild/security/advisories/GHSA-67mh-4wv8-2f99)
- [GHSA-68fv-2mgg-jv7q — source-map-js](https://github.com/advisories/GHSA-68fv-2mgg-jv7q)
- [GHSA-p4f5-76q4-ffq7 — Vite critical dev-server RCE](https://github.com/vitejs/vite/security/advisories/GHSA-p4f5-76q4-ffq7)
- [Official Vite releases, including v6.4.6](https://github.com/vitejs/vite/releases)
- [Official @vitejs/plugin-react changelog](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react/CHANGELOG.md)


## ML engineering handoff security assessment - 2026-11-30

Retain the existing five-package advisory snapshot (two moderate, three high) for maintenance. This is a deployment-path assessment, not a new registry-wide audit or a clearance. Read-only npm ls and package-lock inspection confirm baseline-browser-mapping 2.10.42, browserslist 4.28.2, esbuild 0.21.5, source-map-js 1.2.1 and vite 5.4.21 remain marked dev dependencies. Paths run through Babel/plugin-react, PostCSS and Vite. No package version or lockfile was changed during this handoff.

| Package | Runtime exposure assessment |
|---|---|
| baseline-browser-mapping | Invalid parameters can terminate the calling Node process. In this repository the path is browser-target selection during build. A static dist deployment has no identified request path to that function. CI/build services accepting untrusted build inputs still need maintenance. |
| browserslist | Query-cache growth and crafted stats affect callers processing variable/untrusted queries or stats. Current use is Babel target calculation. Static asset requests do not supply these queries. Review build services and untrusted contributions. |
| esbuild | Its serve-mode CORS advisory permits hostile pages to read development-server responses. Build-only invocation does not establish that serve-mode exploit path. Confirm esbuild serving is absent from deployed start commands. Loopback development alone is not a complete mitigation against browser-origin attacks. |
| source-map-js | Malicious indexed source-map offsets can block a caller's event loop. Current dependency is PostCSS tooling. Check whether any deployed Node service actually parses externally supplied source maps. Static map delivery alone does not execute this Node parser. |
| Vite | Development/preview-server file access and middleware vulnerabilities can expose source/configuration or execution paths when the affected server is reachable. Confirm production serves generated assets through the approved hosting platform, not vite dev or preview. Retain the previously noted additional official critical advisory for applicability review alongside the five-entry snapshot. |

**Assessment.** The intended npm run build -> static dist hosting plus separate FastAPI runtime has no identified direct serving path through these five Node packages. This is conditional on actual production commands and build-service inputs, which were not inspected live. Build compromise can affect shipped assets, and exposing the vulnerable dev server would affect deployed security. Therefore maintenance remains open rather than waived. DB/runtime handoff must record the real hosting/start command and whether source-map/build inputs are externally controlled. Use the existing triage upgrade plan when maintenance is scheduled, with test/build/audit verification.

Primary advisory descriptions were rechecked on 2026-11-30. [Baseline mapping](https://github.com/advisories/GHSA-w5vr-8v7q-w6rv), [Browserslist](https://github.com/browserslist/browserslist/security/advisories/GHSA-c83g-rgw3-j3cx), [esbuild serving](https://github.com/evanw/esbuild/security/advisories/GHSA-67mh-4wv8-2f99), [source-map-js](https://github.com/advisories/GHSA-68fv-2mgg-jv7q), [Vite maintainer advisories](https://github.com/vitejs/vite/security/advisories?state=published).
