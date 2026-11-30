# PlateCoach Project Status

## Sample-week navigation boundary — 2026-11-30

Added a persistent understated demo banner and matching Profile actions. Exit demo returns immediately to the welcome screen even while the backend is waking. Start my own journey replaces the document with separate fresh account creation and onboarding; only synthetic capability/cache keys are removed, preserving genuine auth storage. New capability prevents later demo reentry from reusing the old learned model. Reused Supabase Auth provider; signup sends only explicit account credentials and redirect, never sample profile/logs/goals/preferences. Personal onboarding is an honest in-page unsaved draft; genuine persistent tracking remains unavailable on the temporary presentation backend. Corrected local dashboard URL to the project API URL and configured only public URL/publishable-key variables in Vercel Production. No migrations, ingestion, permissions or server changes. Local browser verified both banner exits and both Profile exits, blank onboarding fields, separate 1815-kcal calculated draft, and return to welcome. Frontend 52 tests passed; typecheck and production build passed. No actual account created or email-confirmation flow exercised. Next: genuine personal persistence remains a separate integration task. M0/R-45 and production gates remain open.



Public verification: e255896 deployed Ready as Vercel DTUhbwJLzwfTw1ey6ahheamrBuVG. Live sample dashboard displays new banner; Profile Exit reaches welcome immediately; welcome Start reaches blank account form; fresh live onboarding has empty name/age/measurements and unselected activity/goal. Local Profile Start and banner Exit/Start also passed. Preserved charcoal/orange styles at observed 683px and 861px widths; 1280px fresh account entry also inspected. Browser viewport override did not change actual page dimensions, so a 390px mobile-browser pass is not claimed. No actual signup/email confirmation performed. No owner action is needed for these exits; genuine persistent personal tracking and actual-account end-to-end verification remain separate limitations. Working tree clean after application commit/push.

## Public presentation LIVE — 2026-11-30

Verified https://platecoach-43c2.vercel.app against https://platecoach-api.onrender.com (commit3f47d2a;Render deploy dep-dc6o4gvf3r2c73amp4ag;Vercel production DW465p1Jo29D9X8cdy1YhsXYv9Gw). Render free start command explicitly uses ephemeral_demo factory; publichealth confirmsstatusok,synthetic-temporary-demo,hosted_connectedfalse,reset_on_restarttrue. Vercel actualRenderURL/configsaved andproductionready. Livebrowser:sampleweekloaded13588complete USDAfoods;realSRLegacybanana118g105kcal saved,calories571->676,refreshretained676,verificationmealremoved571restored;goals2215->1715(macro129/171/57)->2215;vegan7,vegetarian11,eggetarian14,nonvegetarian18;actual3 directional choices fitmodelv3/weightnorm0.20853/solverconverged;vegan khichdi moved7th->1st;two-meal153suitableplans;Progressdatedloggedmeasurementsdisplayed. Resetonlysyntheticlearnerbackv0/0choices;samplehistorypreserved. PublicAPI verifiedtwofresh256bitcaps returnonlyownsyntheticprofile,a thirdcapempty,missingcap401;markedprofilescleared. Tests293backendpassed/40skipped,frontend48andbuildpassed. UI visiblydisclosesresetonserverrestart. No Supabase writes,permissionchanges,credentials,reimportorpaidservices. Existingproductionarchitectureandgatespreserved;M0/R45notcompleted. OwnerpresentationURLsready,no credential actionneeded.


## Owner deadline override: temporary public demo — 2026-11-30

Owner explicitly stops Supabase credential work and authorizes ephemeral isolated Render sessions plus bundled permitted USDA snapshot. Implemented explicit ephemeral_demo factory with per-capability SQLite files in a process temporary directory,256bit session capabilities,no database connection or credentials. Retains original engines,18 ingredient-verified meals,all4 dietary patterns and UI. Bundled unmodified13648 USDA serving rows as978174-byte gzip with provenance/hash; local master/raw/staged data preserved. Clear restart-reset disclosure added. Full backend293 passed/40 skipped;frontend48 andbuild passed;ephemeral journey verifies genuine3-choice learning,idempotency,two-session isolation and reset after new app. Existing Supabase infrastructure and pinned migrations untouched. Next:publish,change Render start command,verify public backend,then Vercel and livebrowserjourney.


## Restricted-only Render resume — 2026-11-30

Repeated administrative password rejection blocks the original guarded migration workflow. Added --resume-render-demo to the SAME script: requests only existing host,committed platecoach_demo_runtime password and Render API key. Never calls read_migration_connection,opens admin connection,reads private migration ledgers or executes migrations/password SQL. Preserves explicit target/user/TLS/free-service guards,CA handling,actual published catalogue count verification and secret transfer/deploy. Runtime now also requires the existing demo table to have enabled and forced RLS; missing/unsafe storage fails closed with no repair. Owner-confirmed commit is not independently represented as a ledger verification in this path. This is a restricted application connection,not privileged application credentials. Next owner credential action is --resume-render-demo in CA-configured terminal; then Renderhealth,Vercelbrowserverification.

Actual CA-fix validation: complete backend290 passed,40 skipped,3 existing warnings(35.17s);native PostgreSQL17 demo suite5 passed(18.12s). No hosted retry or credential rotation performed.


## Post-commit runtime CA correction — 2026-11-30

Owner reports demo storage/login committed and restricted connection/catalogue verification failed unclassified. Confirmed code defect: workflow preserved supplied CA for admin but discarded it for runtime,forcing system roots; pool retry could hide TLS failure behind PoolTimeout. Preserve admin CA for local restricted verification; first use a direct restricted psycopg connection so actual TLS/auth errors remain classified. Render DSN contains no Windows path; transfer only validated public CA PEM via PLATECOACH_DEMO_CA_PEM,materialized into process-temp root.crt by demo pool factory. verify-full and exact runtime role checks retained; reject private-key material/invalid CA bundles. Applied-demo branch uses SAME existing password,executes no storage creation or password SQL. New regressions cover resumed role and fresh flow with customCA,publicPEMtransfer,rootpathportability and CA materialization. No hosted retry executed: credentials/CA/APIkey absent from agent process. Next: publish runtime fix,owner private resume command in CA-configured terminal,then Renderhealth and Vercelbrowserverification.


## PostgreSQL17 creator SET permission correction — 2026-11-30

Reproduced42501 using SET SESSION AUTHORIZATION to an actual non-superuser CREATEROLE validation account (not merely SET ROLE under a superuser session). With createrole_self_grant empty, creating a role succeeds but SET LOCAL ROLE fails42501; with transaction-local createrole_self_grant=set it succeeds. Creator membership rows remain INHERIT false, with SET true on the explicit creator edge. This matches the first role switch in the owner-reported restricted demo verification stage; hosted exact failed SQL is not independently observed. Added this existing PG17 baseline creator setting before the isolated demo role creation, without modifying pinned SQL or giving demo runtime broader grants. Rollback-only probes leave no new roles. Native5 plus workflow25 tests passed together(30 passed,16.37s), including actual real catalogue reads,learning/restart,isolation and rollback. Seven baseline hashes preserved. Hosted reconciliation and deployment remain inaccessible: migration DSN,CA setting and Render key absent from agent process. Owner private retry uses existing connect-render-demo command in CA-configured terminal; baseline/ledger checks reject partial or untracked objects and never replay baseline7. Next: hosted retry then Render health and Vercel redeployment/browser verification.


## Permission blocker evidence — 2026-11-30

Owner reported42501 inside atomic demo setup after baseline fingerprint reconciliation. Agent has no migration DSN,CA setting or Render key in its process and cannot inspect/reconcile hosted state independently. Exact denied operation remains unverified. Removed speculative createrole_self_grant change; local probe used superuser session identity so does not establish hosted root cause. Existing workflow now executes the unchanged hash-pinned demo SQL statement by statement within the same atomic transaction, reports failed credential-free pinned SQL, effective postgres identity and allowlisted missing-permission message. Keeps precise login/verification stages and correct42501 classification. No blanket grants,hosted SQL execution,baseline migration replay or credential rotation. Existing baseline check reconciles ledgers and refuses untracked demo objects on retry. Actual latest focused workflow25 tests passed before actor-label addition; hosted correction and deployment remain blocked on essential private credential access.


## Explicit migration CA trust — 2026-11-30

Owner passed Render lookup but administrative Supabase TLS verification failed before baseline reconciliation or writes. Added optional process-only PLATECOACH_MIGRATION_CA_FILE to existing private connection input; requires an existing file and retains verify-full/hostname verification. Obtain the authentic project server root certificate from Supabase Database Settings SSL Configuration, as official connection docs specify. No certificate downloaded or trust bypassed by agent; actual remote connection remains unverified. Existing24 workflow tests passed(7.18s) before adding the CA-path regression. No hosted schema,password,catalogue or permission changes. Next: owner supplies authentic CA file locally and retries the same guarded command.


## Render API lookup failure correction — 2026-11-30

Owner input passed local PostgreSQL parsing and stopped at the first read-only Render lookup. The old output omitted HTTP status; actual invalid-key/permission/workspace/rate-limit cause cannot be inferred. No DB connection,role change or migration occurred before this stop. Improved existing connect-render-demo mode only: fixed sanitized HTTP401/403/404/402/429/other hints at lookup,secret transfer and deployment; no server body,headers or credential output. Privately retries only API key up to three times for401/403/404,keeping database input in memory and blocking DB access until exact service/free-plan validation. Trims accidental token whitespace/paired quotes/Bearer prefix and prohibits embedded newlines; no redirects on authenticated lookup. Keeps target/service/free-plan guards. No standalone diagnostic tool or hosted execution.

Complete backend286 passed,39 skipped,3 existing warnings(57.13s);24 focused workflow tests passed(7.85s),including status-only diagnostics,retry without DB access,credential redaction and preserved target restrictions. Official Render API docs identify401 invalid authentication,403 permission/scope refusal,404 unavailable service. API-key permissions:Services Read for service configuration,environment/secret Write for dedicated DSN transfer,Deploys Run for restart in the workspace containing platecoach-api. Never substitute a key name or Supabase key for the Render key value. Existing seven SQL hashes preserved. Next owner action: rerun the existing --connect-render-demo command privately; if it still stops,report only its sanitized HTTP status/hint. No need to send any secret or repeat database input within the key-retry loop. Render startup and subsequent Vercel redeployment remain blocked on secure runtime configuration.


## Private database input correction — 2026-11-30

Owner-run connect-render-demo stopped during libpq connection parsing, before any network connection, password change or hosted write. The submitted value is unknown and was not inspected or echoed; no authentication/network/TLS failure is established by this output. Extended the existing guarded workflow with read_migration_connection: reuse a valid process variable, normalize clipboard whitespace/paired literal quotes, privately retry malformed input, distinguish web URLs/keys/commands/placeholders using fixed messages, require an actual password, and accept Enter or DETAILS for separate hidden hostname and raw postgres-password prompts. Builds scoped direct/session-pooler conninfo with psycopg.make_conninfo, avoiding special-character URI encoding errors. Existing target reference,port5432,admin identity,verify-full TLS,baseline pins,explicit confirmation and restricted runtime protections remain intact. No new diagnostic script or hosted operation.

Actual verification: full Python3.11 backend suite278 passed,39 skipped,3 existing warnings in58.81s. New coverage includes raw password punctuation/spaces/quotes/backslashes,private retry without network/input echo,quoted process variables,wrong credential types and missing password recovery. Fifteen focused workflow cases passed before the final missing-password regression; the complete suite includes all16. All seven committed SQL hashes,pending preference and isolated-demo SQL hashes preserved. Existing repository changes retained. Owner retry: .\backend\.venv\Scripts\python.exe scripts/deploy_supabase_schema.py --connect-render-demo; press Enter at the first connection prompt, supply the previously used database hostname and existing postgres password separately, then follow existing hidden Render/new-demo-role prompts. Remaining blocker is private credential entry; next is healthy Render verification followed by Vercel deployment and remote browser journey.


## Free hosted prototype execution — 2026-11-30

Owner completed Render/Vercel sign-in. Created only the authorized free Render Python web service platecoach-api (srv-dc6kr2navr4c73bjhg90), Singapore, fresh-main, Python3.11.13, 0.1CPU/512MB, health /health/live, auto-deploy off, no disk. Actual assigned endpoint https://platecoach-api.onrender.com. Its package built successfully and startup failed closed because the dedicated Supabase demo connection is absent. Not a working public backend yet. No Supabase writes performed by the agent.

Reused existing Hobby Vercel project platecoach-43c2 (frontend root,fresh-main); saved public Production-only VITE_PRESENTATION_MODE=1 and VITE_DEMO_API_ORIGIN=https://platecoach-api.onrender.com. Render exact CORS origin https://platecoach-43c2.vercel.app. Did not trigger frontend redeployment; wait for healthy backend. Existing Vercel project automatically deployed earlier Git pushes; no completed full-stack deployment claimed.

Extended existing guarded deploy_supabase_schema.py with --connect-render-demo. Private interactive input only; reads existing migration environment or prompts hidden, checks exact free Render service/source, verifies baseline hashes and hosted ledgers/fingerprint, requires explicit owner phrase, applies only pinned additive demo storage and its new restricted login atomically with both ledgers. No baseline7 replay,pending8 deployment,catalogue import/publication or existing-role password rotation. Verifies RLS/ownership/catalogue access, TLS restricted connection and actual13648/13588 counts. Transfers only demo runtime connection directly to Render's single-variable API using write-only secret permission, then requests deploy. Existing applied demo is verified/resumed with its SAME password and no DDL/password changes. Secrets are not printed or written locally; Windows CA paths are not copied to Render.

Tests: seven new workflow regressions passed; complete backend269 passed,39 environment skips,3 existing warnings (71.70s). Four opt-in actual native PostgreSQL tests passed(14.18s): catalogue,isolated sessions,learning/restart,atomic rollback plus guarded tracked resume and negative forced-RLS/protected-table/privileged-membership/unsafe-policy mutations in rollback-only transactions. Earlier frontend48,TypeScript,Vitebuild and backend wheel build passed; frontend unchanged in this execution. All original7 and pending8 migration files remain untouched.

Remaining genuine blocker: no database or Render API credentials in agent process. Prepared scoped Render key draft (services Read,environment/secret Write only,deployment Read/Run; all unrelated scopes off); owner must generate credential privately. Owner command: .\backend\.venv\Scripts\python.exe scripts/deploy_supabase_schema.py --connect-render-demo. Confirmation: CONNECT DEMO ublmaovyouwryajqrnwx TO RENDER srv-dc6kr2navr4c73bjhg90. New demo password min24characters; keep it for safe retries. Then agent verifies Render health, redeploys Vercel with actual API origin and browser-tests remote journey. M0/R-45/production and genuine-collection gates remain open.


## Supabase-backed hosted presentation preparation — 2026-11-30

Published the accepted application and dietary feature to GitHub fresh-main at fe139b8. Prepared the existing presentation routes and genuine individual learner for a free Render runtime: same recipe/food/meal/goal/weight/workout flow, strict dedicated database pool, real published USDA catalogue reads, and isolated synthetic PostgreSQL session/model state. Random 256-bit browser capabilities, per-transaction namespace, forced RLS, atomic locked updates, seven-day access expiry, strict frontend CORS and sanitized startup/storage errors. No SQLite fallback in hosted mode. Added free render.yaml, Vercel frontend configuration and explicit hosted API-origin support. Existing loopback runner and design preserved. No Food.com weights or genuine-participant collection.

Added separate pending prototype migration 202611300001_isolated_demo_sessions.sql and manifest. It needs only the deployed seven-migration serving baseline, not the pending genuine-user ML preference migration. Existing seven committed hashes and eighth pending hash unchanged. No hosted schema, roles, passwords, catalogue or publication changed.

Actual checks: full backend 262 passed,38 skipped,3 existing warnings (89.15s); frontend48 passed,TypeScript and production presentation build passed. Three additional opt-in actual native PostgreSQL17 tests passed (19.05s), reusing the explicitly named disposable fixture: real13648-food catalogue/13588 complete vectors; two isolated HTTP sessions; three genuine model updates and duplicate-answer idempotency; identical learned state/ranking after new application and pool; denied genuine application/private preference access; forced-RLS namespace denial; injected state/progress rollback. The initial fixture applied baseline7,pending8 and demo storage, imported/published only the preserved real compact bundle into the disposable native DB. Hosted deployment not tested or claimed.

Owner authorizes free Render then Vercel publication with existing Supabase persistence. Render dashboard was reached and requires sign-in. Agent environment has no Render/Vercel/database credentials; Git publication authentication works. Credential access is the remaining genuine blocker before creating services or configuring a dedicated demo role. No paid service created. M0/R-45 and production gates remain open. Next: secure hosting/DB credential access, additive isolated demo storage, actual free Render deployment, then Vercel using observed Render URL, followed by remote browser verification.

## Dietary preference feature and publication - 2026-11-30

Implemented Vegetarian (dairy, no eggs/meat/fish), Eggetarian, inclusive Non-vegetarian, and Vegan using the existing dietaryPattern setting. Shared selectable icon cards in onboarding and Profile; canonical persisted values migrate prior unrestricted none. Every recipe uses exact source-key/id/description reviewed ingredient origins; intersection determines diet permissions before candidate nutrition and pairwise ranking. Unknown/changed source compatibility fails closed for restricted diets. Eighteen measured USDA assemblies, seven vegan/eleven vegetarian/fourteen eggetarian/eighteen unrestricted, with familiar chana, rajma, dal palak, tofu, paneer, khichdi, egg, chicken and fish choices. Their measurements and ingredient preparation states remain explicit; no invented dish nutrients or allergen assertions. Generated local image series expanded, all18 JPEGs total3.2MB; original PNGs preserved and prompts/provenance bundled. Incompatible questions are revoked on preference save; stale feedback and stale-context recommendation requests fail; fitted taste history is preserved. Frontend remount/context guards discard stale results and pending answers on dietary change.

Actual tests:259 backend passed/35 environment-dependent skips/3 existing warnings (26.41s);46 frontend passed,TypeScript and demo build passed. Twenty-one focused dietary/presentation tests passed. Coverage includes all patterns/scales,A/B pairs,real learned scoring,unknown/spoofed ingredient evidence,restart persistence and no dietary override by model. Browser: completed onboarding with Vegetarian->11 options; pending dairy/dairy pair replaced after Vegan change with no answer increment;Vegan7 options andplant-only combinations;one genuine directional update preserved through Eggetarian14 andNon-vegetarian18 changes;real full-process restart retainedVegan andone fitted choice/question. Restored prior unrestricted preference and reset only synthetic learner to0 after testing;20 sample meals/7 weights/1 workout preserved. Mobile390px no horizontal overflow. Screenshots data/presentation/screenshots/dietary-*.jpg.

Owner separately authorizes free Render backend,existing Supabase persistence and then Vercel frontend withactual backend URL,after GitHub publication. Existing migration hashes andpublished catalogue remain unchanged. No hosted writes or public appdeployment yet inthisrecord. Runtime capability/authentication is absent fromagent environment:Render/Vercel/API andmigration DB credentials unavailable; existingGitauthentication canreadrepository. Preparing hosted isolateddemo adapter beforedeployment;Render filesystem will not hold durable state. Repositorypublication excludes envfiles,datasets,databases,externalweights,archiveandnesteddeploymentcheckout;onlyscan URI finding isexisting diagnostic testfixture. M0/R-45 and genuinecollection gates remain open. Next:publish reviewed source,configure isolated Supabase-backed demo runtime,deploy freeRender,thenVercel,andverify actualremote journey. Credential access is the only anticipated owner intervention.


## Final presentation refinement - 2026-11-30

Kept the accepted charcoal/orange frontend. Bundled six original generated meal photos (15.3 MB total PNG, approximate ingredients, no external image URLs), exact assembly-to-photo mapping and neutral catalogue category icons. Prompts/provenance: frontend/public/images/meals/PROVENANCE.json. Reduced inherited desktop header and screen insets, diary art minimum height, card padding and repeated headings; improved contrast. First Coach meal now spans a full row with all controls visible at 1280x900. Two-meal alternatives use deterministic bounded 0.5-1.5x portions optimized for average remaining-target coverage; this is explicitly separate from individual pairwise model ordering. Nutrition suitability and learned taste score have separate explanations. Source quantities are exposed from the demo endpoint for accurate portion labels. Added natural multiword punctuation-insensitive full-description food search. Progress uses dated, time-spaced weight points with labelled kg axis and actual first/last delta; logged-calorie averages and bars explicitly do not establish complete intake. Training includes actual minutes and repetitions. Profile overview and separate editors preserved.

Actual checks: Python3.11 full backend `python -m pytest -p no:cacheprovider backend/tests -q`: 246 passed,35 skipped,3 existing warnings,15.30s. `npm --prefix frontend test`:43 passed; TypeScript and demo Vite build passed. Five added frontend tests cover portion ceilings/scaling and search. Backend quantity regression updated. Browser verified six local image loads, actual source banana118g/105kcal search, goal2215->1715->2215, meal630kcal->daily1201 then original571 restored, diary dates, weight68.5->68.4->68.5, workout aggregate updates then fixture cleanup. Real 3-answer fit moved lentil/rice from fourth to first; final-question double-click recorded only one response. Explicit continuation preserved3 fitted choices; neutral response did not train. Deliberately stopped and restarted local servers: failed answer retained on screen with progress1/3, same unanswered pair and one fitted choice restored after restart. Existing backend injected-failure/idempotency regressions passed. Mobile390x844 no horizontal overflow; page/footer and modal controls reachable above fixed nav.

Owner-requested synthetic learner reset completed after tests: v0,0 fitted choices,0 completed; sample food/activity data preserved and temporary records removed. Screenshots: data/presentation/screenshots/refined-*.jpg; machine-readable actual evidence: data/presentation/refinement-verification.json. App left running http://127.0.0.1:5173; startup remains `.\backend\.venv\Scripts\python.exe scripts/run_presentation.py`. Touched frontend FoodVisual,PremiumCoach,PremiumPages,PrototypeShell,PrototypeScreens,MealEditor,premium.css,foodSearch/coachPlans and tests/package script; backend presentation endpoint/test only. No hosted changes, model tuning, dataset changes, production collection or migration edits. Evidence limits: connected Chromium only; native/hosted gates not rerun,35 environment-dependent tests skipped; images illustrative, six composed meals, experimental individual learner. M0/R-45 stay open. Next objective: owner presentation; return to separately gated hosted work after sprint. No owner action required to use the running local app.



## Premium presentation polish - 2026-11-30

Delivered graphite/orange design system with locally bundled Inter (OFL), desktop sidebar/mobile six-page navigation, Profile overview and separate detail/goal modals, dedicated Training, improved Progress history, and flagship Coach recommendations/personalization tabs. Real portion scaling and jointly budgeted two-meal alternatives reuse USDA nutrition and existing model scores. Added consistent focus traps/Escape, loading/retry/error states and mobile spacing. Startup command is unchanged: .\backend\.venv\Scripts\python.exe scripts/run_presentation.py.

Reproduced a real two-tab HTTP 409 preference conflict in browser/backend logs; this may explain the owner's report but its exact original cause is unproven. Fixed persistent question identity, atomic SQLite model/progress writes, idempotent acknowledged feedback, explicit conflict recovery retaining the question, and finite three-question rounds. Directional/neither/neutral/skipped outcomes remain distinct; completion is not evidence of learning. Browser verified three neutral outcomes -> 3 completed/0 directional with fitted evidence unchanged, optional continuation, actual conflict recovery with one learning update, goals/profile isolation, 420->210 kcal portion scaling, meal edit/delete, workouts, weights and mobile layout. Dietary changes exclude unsuitable recipe questions without incrementing completion. Existing learned history retained; no fabricated ranking behavior.

Tests: full backend 246 passed / 35 environment skips / 3 existing warnings (20.26s), presentation regressions 8 passed, frontend 38 passed, TypeScript and Vite builds passed. A full process restart preserved the exact synthetic session/model/presentation/progress snapshot (model v13, 10 fitted directions, 1/3 questions at that point). Screenshots: ignored data/presentation/screenshots/ (six desktop pages, completion and mobile views). Chrome connector was unavailable; browser verification used connected Chromium, not a claimed Chrome-specific run. No hosted writes, new credentials, catalogue ingestion, genuine collection or Food.com weights. M0/R-45 remain open. Next objective: present the running prototype; resume separately authorized hosted work after the sprint.


## Presentation prototype sprint - 2026-11-30

Owner temporarily suspends production-readiness work for a 12-hour presentation sprint. Hosted migration eight/role integration remains authorized but paused; no hosted writes executed and hosted credentials remain absent from the agent process. All seven original migrations and the eighth pinned SQL file are preserved. Partial local deployer integration from the preceding objective is retained but is not declared hosted-validated.

Implemented an isolated loopback presentation app (`backend/src/platecoach_api/presentation.py`) and one-command `scripts/run_presentation.py`. It strips hosted/admin environment secrets from children, uses local SQLite at ignored `data/presentation/demo.sqlite3`, loads the complete-macro subset of the validated USDA serving snapshot (13,588 of 13,648 foods), and uses six explicitly composed demo meals calculated from actual USDA ingredient quantities. Missing macros are excluded, not replaced with invented values. All raw/master/serving files are preserved. Existing React onboarding, target calculation, meal editing, history, weight charts and workout forms are reused with separate demo storage. Normal hosted Auth/UI paths remain outside demo mode.

Coach uses the existing regularized 68-feature individual pairwise logistic model and real learning/inference. Only explicit choices in the clearly synthetic session update it; no Food.com weights are loaded/distributed, no genuine participant collection or pooled training occurs. Both nutrition filtering and actual linear preference scores are visible. The model and session survive backend process restarts in SQLite. Food logging uses real USDA portion references and immediate dashboard calculations. Browser verification covered goal selection/calculation, catalogue search, medium banana 118 g -> 105 kcal, model-ranked meal logging, daily totals 571 -> 917 -> 1,022 kcal, previous-day meals, weight 68.2 kg, workout sets, 390x844 responsive layout and process-restart recovery. At three choices the live model moved warm lentils/chicken from rank 3 to 1, weight norm 0.23965, converged solver; this is demonstration behavior only, not evidence of real-world effectiveness.

Tests: full backend 240 passed / 35 skipped / 3 existing warnings (27.57s); frontend 38 passed; TypeScript and Vite build passed. Two new real-USDA demo tests verify opt-in/origin boundary, duplicate feedback, nonzero learned weights, actual vector-dot-weight inference, ranking change, database recreation persistence and reset. Remaining production gates M0/R-45 are open. Next objective: run the presentation using the existing local demonstration; resume hosted migration-eight work only after the sprint when secure credentials are available. See top of USER_ACTIONS.md for walkthrough and limitations.


## Automatic hosted test setup reconciliation - 2026-11-30

Owner reports Auth success but empty profile response in resume. Removed manual fixture prerequisite: existing resume workflow privately authenticates only test1@platecoach.example/test2@platecoach.example, fills absent profile age/height/weight/sex/activity/goal/timezone plus adult attestation through authenticated API, preserving populated values and unrelated columns. Profile upsert now fills absent attestation on conflict while preserving existing evidence. Missing explicit test goals/weights are created only when no reusable records exist; completed marked meals/snapshots/workouts are reused, empty marked meals are replaced and removed during bounded cleanup. Response-content ownership and setup/snapshot restart equality remain enforced; API failures report method/path/status and action without credentials or raw bodies. Reusable profiles/goals/weights remain; UUID-marked meal/workout fixtures and dependent snapshots are cleaned after successful verification. Full backend tests: 238 passed, 35 skipped, 3 existing warnings (19.51s). Focused runtime/API tests: 16 passed, one existing warning; hosted execution still requires owner terminal credentials. Resume command unchanged: .\backend\.venv\Scripts\python.exe scripts/deploy_supabase_schema.py --resume-hosted-tests. No rotations, account creation, migrations or catalogue changes. Migration-eight/third-role handoff remains separately authorized after hosted PASS; release gates remain open.


## Hosted restart and fixture reconciliation - 2026-11-30

Owner reports both existing test accounts authenticated and core endpoints exercised; restart failed because the original listener remained bound after launcher exit. Existing --resume-hosted-tests now starts an owned Windows process group, signals graceful group shutdown (bounded process-tree fallback), waits for port release, and refuses to replace an unknown listener. Reuses interrupted UUID-marked meals/workouts on reserved date 2099-12-30; verifies nonempty own snapshots, bidirectional foreign snapshot denial and meal/workout/weight response ownership before and after restart. After successful checks, owner-authorized cleanup deletes only exact UUID-marked meals/workouts for the two authenticated subjects/date, cascades their children and verifies absence via authenticated APIs. Cleanup uses the administrative connection only for these bounded deletes, never for isolation assertions or application runtime. Legacy unmarked profiles/goals/weights are preserved because their provenance cannot be uniquely established. No hosted execution occurred in the agent environment. Full backend suite: 235 passed, 35 skipped, 3 existing warnings (36.88s). Focused regressions: 16 passed, 5 native-only skipped; follow-up runtime tests 9 passed;  actual local Windows process-group listener shutdown/release passed. Single owner command: .\backend\.venv\Scripts\python.exe scripts/deploy_supabase_schema.py --resume-hosted-tests (private existing passwords/accounts; migration environment variable still required). Migration eight and separate platecoach_preference_writer remain the next handoff after hosted PASS and separate owner authorization; existing pending-ml12 manifest/checklist retained, beta disabled, release gates open.


## ML engineering handoff - 2026-11-30

Owner accepts ML-14 as locally validated and pauses standalone ML development. Remaining hosted preference integration belongs to the active DB/runtime workflow. Consolidated checklist is now at the top of docs/06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md, covering separately authorized migration eight, third restricted runtime role, Supabase refresh, API routing, authorized two-owner persistence/restart verification, deterministic fallback and disabled mode. Existing runtime configuration still supports only two passwords and strips preference credentials; its third-role extension remains an explicit DB task. Five build-tool advisories are retained with conditional static-runtime versus dev/build exposure assessment in the existing npm triage. Next ML milestone is controlled beta evaluation after hosted integration and consent/privacy approval. No new deployment scripts, migration execution, beta collection, model training or dependency changes.


## Runtime prompt failure reporting - 2026-11-30

Owner reported failure immediately after hidden publishable-key prompt. Existing wrapper hid all stages and assertion reasons; exact cause is not recoverable from that output alone. Added stage-specific reporting, whitespace trimming, fixed assertion messages and existing credential-safe exception classification. Tracks whether password rotation actually committed. No hosted action or password rotation executed. Four focused credential tests passed. Next: rerun the same interactive command and review its sanitized stage/message; do not send credentials.

## Runtime credential/start workflow - 2026-11-29
Existing deployer now supports --configure-runtime --test-hosted: explicit terminal approval for ONLY two runtime password rotations, hidden password/publishable-key prompts, local SCRAM verifier generation, atomic rotation, restricted-role connection checks, process-only environment and backend startup. Child excludes migration/PG admin/service/preference credentials; beta stays disabled. --start-runtime --test-hosted reuses existing passwords without rotation. Owner authorizes existing test accounts and marked data; their credentials are entered privately by the local workflow, never in chat. Hosted harness covers Auth/401, two-user meal isolation, real food search, profile/goal/weight/workout/meal/daily/recommendation persistence and backend restart; no accounts created. Hosted execution has NOT occurred in the agent process (no migration secret/accounts provided). Native PG17 validation of pending eighth migration on existing complete baseline passed forced RLS, two-user read/write isolation and workout/weight denial, all rolled back; seven migrations unchanged, eighth remains separately unauthorized. Backend suite 227 passed/35 skipped/3 existing warnings; frontend typecheck passed, 37 tests passed. Frontend applicationClient uses refreshed authenticated API transport. Next: owner runs single interactive command, approves rotation and enters two existing test accounts; review actual hosted test output.


## Persistent FastAPI integration - 2026-11-29
Owner reports hosted catalogue published. Implemented owner-scoped SQL profile/explicit goal versions/USDA search with portions/atomic meals and immutable calculated snapshots/daily totals/deterministic database candidates. Startup opens only configured restricted pools and closes on shutdown; JWT claims stay transaction-local. Weight/workout sessions/exercises/sets use user-JWT PostgREST, never food-ranking credentials. Experimental preference service is not activated. Seven committed migration hashes preserved; no hosted changes or catalogue re-ingestion. Dedicated runtime secrets are absent here, so hosted Auth/persistence/restart tests remain unexecuted. ML-12 draft role flags/required JSON keys tightened; separate approval and native deployed-baseline validation remain required. See backend/.env.example and existing deployment handoff for startup/password instructions.


## DB committed-setup resume - 2026-11-29

DB: seven migrations committed per owner report; do not redeploy. Comparator corrections and exact-hash legacy reconciliation are tested, with genuine RLS/grant drift still denied. Existing deployer --resume-setup reuses original authorization and continues only the pinned catalogue release. Hosted credential unavailable to agent: no live verification or catalogue completion claimed. Runtime pool/env preparation is complete; runtime passwords and hosted Auth/R-45 evidence remain pending. Details and one command: docs/06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md.

## DB single-command setup pending owner approval — 2026-11-29

Existing deployer now coordinates guarded schema/import/publication; no new diagnostic framework. Non-superuser PG17 creator-grant incompatibility reproduced and corrected in a revised unapplied baseline; 219 backend tests and SQL security fixtures passed. No hosted credential available to agent, hence hosted rollback/exact P0001 not independently confirmed. Owner approval is required for revised baseline, 13,648-food compact import, source approval and publication before execution. [Exact command and details](06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md). No hosted operation or release-gate closure.

## 2026-11-29 — ML-08B Food.com private experiment completed

Owner prioritized Food.com and explicitly asserted acquisition of local-use rights. Recorded that assertion separately from independently verified grants/commercial clearance; pre-fit experimental disposition and protocol remain pinned. Original ML-05 partitions/artifacts and every ML-07/08 Restrain manifest/model/result hash are preserved. No final-test labels decoded or scores calculated.

Actual strict fitting used 1,059,479 training / 132,435 validation ratings. Snapshot-limited models reused existing eligibility: 1,051,044 train / 131,172 validation. Trained bias, observed-rating-only MF, content/residual ridge and gradient boosting, plus predefined hybrid blends; popularity/global mean reused training statistics. Snapshot event MAE/RMSE: rating bias **0.445599/0.716529**, MF **0.445582/0.716538**, content **0.493589/0.737316**, boosting **0.458073/0.713139**, bias/content **0.448468/0.714014**. All stars remain on 1–5 scale; no raw Restrain comparison.

No meaningful overall or matched-personalization improvement is demonstrated. Pure-content unseen-recipe macro gain **0.002536**, CI **[-0.000436, 0.005439]**; both-unseen gain **0.015322**, CI **[0.012396, 0.018231]**, is small/exploratory. Three-support hybrid gain **0.001088**, CI spans zero; five-support gain negative. In full-catalogue 64-user retrieval, popularity hits 1/64 and other models 0/64. Both content ridge solves hit the 300-iteration budget, so numerical convergence is not claimed; MF/boosting also use bounded budgets. No blanket verdict against the dataset/model families.

**50 focused tests passed, two all-missing synthetic-fixture warnings; four modules compile.** Verified 1,577,853 saved predictions and 32 fresh-input round trips; corrected a helper-only float32 fallback precision mismatch without refitting. Total run 511.77 s. Models, predictions, hashes and metadata remain ignored under `data/ml08b/foodcom-private-validation-v1/`. Report, actual commands, cohort/Indian metrics, costs and limits: `docs/03-engineering-feasibility/ML08B_VALIDATION_RESULTS.md`.

**Decision / exact next objective:** retain Food.com as an owner-authorized local research benchmark; **NO-GO for current-model final evaluation or production**. Propose ML-09 around a Food.com-specific practical target and one convergence-controlled inductive user/content model (or explicit feedback fold-in), with identical calibrated baselines and snapshot limitations. No new tuning, source discovery, Restrain fit, rating merge, final-test opening, Supabase/database/frontend work, spend or M0/R-45/RG closure occurred. No owner action is needed to finish ML-08B; a future increment remains a separate decision.

## DB owner-run schema deployment authorized — 2026-11-29

Owner approves baseline `20261129-pg17-monitoring` and reports hosted preflight ready=true. Seven actual hashes verified against deployment pins/manifest; 50 focused regressions passed. Deployer already repeats complete preflight immediately before DDL under its transaction lock, retains atomic migrations/tracking/security verification and post-commit reconciliation. No code/migration edits or hosted execution by agent. GO for owner-run guarded schema-only deployment if live checks pass; actual deployment result remains pending. Catalogue/publication/persistent test users remain unauthorized, R-45/release gates open. [Exact owner command and confirmation](06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md).

## 2026-11-29 — DB baseline correction: local PG17 validation complete

Owner-authorized unapplied baseline revised; original foundation/checksum archived, six other migration hashes unchanged. Strict SQL/Python monitoring exception fixes the qualified-versus-unqualified deparser mismatch while denying modified/spoofed objects and unsafe application views. Actual PostgreSQL 17.12 + pg_stat_statements 1.11 full chain, SQL isolation/audits and **203 tests passed with zero skips**. Seven-role masking checked 1,992 migration-role entries each with zero leaks. Actual Auth/PostgREST hosting is unverified; local HTTP boundary mocked explicitly. No hosted writes/real catalogue import; master checksum unchanged. **Deployment NO-GO pending owner-run consolidated read-only preflight and explicit revised-baseline deployment authorization.** M0/R-45/release gates remain open. [Evidence and exact command](06-architecture/PG17_BASELINE_CORRECTION_RESULTS.md).

## 2026-11-29 — ML-08 bounded validation revision complete: NO-GO for final evaluation

The owner authorized one bounded validation-only revision; amendment `ML08_PROTOCOL_AMENDMENT.json` was pinned before fitting (SHA-256 `40cd09afd1a42b98bec9c7acf4e0bc95af8fc575f545a26f51edb63b70f07118`). Original ML-07 protocol, source/split checksums, models and results are preserved. Final tests remain locked; 4,459 test/cross-holdout rows skipped before label decoding.

Completed 24 ridge, four Elastic Net and six content/residual-bias variants across word/character/category representations. All 34 converge; exact Cholesky and CG predictions agree within 5.91e-9. Best unseen-food participant-macro MAE/RMSE is **25.3141/26.3688**, versus unchanged strongest rating-bias baseline **26.4065/27.4546**. Gain **1.0924**, exposure-block 95% CI **[0.6033, 1.5991]**, fails the unchanged **2.0-point** practical target. Best pure content MAE 26.4511 does not beat rating bias.

Matched-query three-support calibration improves over equally calibrated rating bias by only **0.0877** (CI **[-0.0136, 0.2027]**); five-support gain is **0.0448** (CI **[-0.1720, 0.2800]**). Individual-information/semantic-feature limitations and disconnected exposure blocks remain; numerical convergence is resolved. All intervals remain exploratory after repeated validation use. No ranking metrics or Indian-food/production transfer claim.

**43 focused tests passed**. Verification confirms 34 serialized artifacts, 7,946 prediction round trips, unchanged ML-07 hashes and identical support/query event panels. End-to-end fitting/validation took 172.21 s; all data/models remain ignored under `data/ml08/restrain-validation-v1/`. Executable code: `revised_content.py`, `train_ml08.py`, `diagnose_ml08.py`, `verify_ml08.py`; tests `backend/tests/test_ml08.py`. Full commands, convergence, coverage, costs, uncertainty and ablations: `docs/03-engineering-feasibility/ML08_VALIDATION_RESULTS.md`.

**Exact next objective:** retain this completed experiment and make an evidence-based scope decision about richer permitted food/context descriptors or within-person evidence before authorizing any further model development. Do not automatically tune again or open final tests. No immediate owner action is needed to complete ML-08. No production promotion, database/Supabase/frontend changes, new dataset work, spend, collection or M0/R-45/RG gate closure.

## 2026-11-29 — ML-07 first real Restrain training and validation complete

Owner-approved source and protocol checksums were verified and recorded before fitting. Restrain only: 13,068 training ratings; validation cells 2,040 unseen-food, 1,664 unseen-participant, 269 both-unseen. Existing splits preserved; 4,459 final-test/cross-holdout rows skipped before label JSON decoding. No final-test score, other-source training, first-party training, production/model-distribution permission or unrelated app/database/frontend action.

Nine actual fits completed (mean/category-mean/rating-bias plus six content-grid instances), with five selected model artifacts, checkpoints, predictions, attribution, dependencies, seeds, durations and manifests in ignored `data/ml07/restrain-validation-v1/`. **38 focused ML/domain tests pass**; actual artifact round-trip predictions passed. Total fit 41.66 s; run including 10,000-draw dependence-aware uncertainty 329.39 s.

Unseen-food participant-macro MAE/RMSE: rating bias 26.4065/27.4546; name-only 27.0298/28.0972; name+category 26.8862/27.9407. Selected content gain versus category mean is only 0.1653 VAS (block 95% CI [-0.0215, 0.3942]), below the approved two-point practical target. Matched three-support calibration: MAE 28.5662 -> 28.2980, gain 0.2682 (block CI [-0.1383, 0.6724]); useful personalization is not demonstrated. No superiority or promotion claim.

Diagnostics expose missing name coverage (15/62 unseen-food vectors empty), sparse support similarity and nonzero gradients after fixed 100 steps. See `docs/03-engineering-feasibility/ML07_VALIDATION_RESULTS.md` and the source-bound `ML07_TRAINING_AUTHORIZATION.json`; original approved protocol checksum is unchanged. Experimental fitting authorization is satisfied, not pending; final tests/production/public distribution remain explicitly unauthorized. M0/R-45/RG gates unchanged.

**Exact next objective:** propose and pin a validation-only revision for convergence-controlled/intercept-aware regression, train-only subword/name coverage and a fair shrunken user-residual feedback baseline, preserving current source/splits and locked final tests. No further owner action is needed to finish this completed run; no repeated dataset discovery/preprocessing is needed.


## 2026-11-29 — ML-06 alternative qualification completed

Recovered the failed Restrain download without repeating completed downloads or Food.com work. Public rating/catalogue/consent files pass publisher SHA-256; no partial file remains. Actual candidates: Restrain 21,500 Taste ratings / 2,150 participants / 520 foods; UCI 18,182 rows, 15,795 retained pairs / 12,420 reviewers / 100 recipes; Japanese 178,304 liking ratings / 199 participants / 896 images. Authoritative ignored qualification bundle: `data/ml06/qualification-v4/`.

Restrain is the recommended **experimental candidate**: dataset/component CC BY 4.0 and public-anonymized-data consent evidence captured; minimized exports exclude clinical/demographic fields and image assets. 520/520 source descriptor joins verified; zero USDA identities promoted, 33 ambiguous lexical candidates / 487 unmapped, 457 shared name-token representations. Its graph has 52 disconnected ten-food blocks; content generalization is the priority. Japanese dataset grant is absent; UCI chronology/upstream provenance and sparse positive reviews remain limitations.

Implemented bounded resumable acquisition, minimized adapters, original-scale/group guards, disjoint splits, train-only name features, statistical baselines and guarded L2 content regression with explicit inference-only feedback. **35 focused tests passed**; no real model fitted. Source-bound fit guard refuses absent approvals. Exact evidence, methods, readiness matrix and proposed pinned protocol are in `docs/03-engineering-feasibility/ML06_QUALIFICATION.md` and `ML06_RESTRAIN_PROTOCOL.json`.

**Actual training NO-GO pending owner acceptance of that specific Restrain rights disposition and evaluation protocol.** Proposed first authorized execution: validation-only name-only versus name+category content regression against mean/bias baselines, testing unseen-food MAE and separate three-rating new-user calibration. Test cells remain locked; no broad discovery needed. No Supabase/application-database/frontend/deployment/outreach/spend or real-user collection; existing work preserved and no M0/R-45/RG closure.


## 2026-11-29 — ML-05 dataset resolution and training preparation

ML-only implementation complete: new `platecoach_ml` package (`prepare.py`, `core.py`, `experiment.py`), synthetic contract tests and `docs/03-engineering-feasibility/ML05_IMPLEMENTATION.md`. Hash-verified prior audit reused; actual local bundle `data/ml05/foodcom-prepared-v4/` contains 1,324,349 strict interactions (1,059,479 / 132,435 / 132,435), separate limited-snapshot exports, 518,343 accepted snapshot recipes and explicit quarantine/missingness/train-only sparsity/cohort evidence. Stable HMAC user/recipe scope retained; no USDA ID mapping or imputation. Raw and generated data remain ignored.

Implemented approval-gated popularity, regularized rating bias, content preference and experimental hybrid, chronological publication/candidate controls, cold/new-item/Indian cohorts, MAE/RMSE/NDCG/Recall/HR/coverage, paired user bootstrap and independent nutrition/eligibility violation audit. **28 focused tests pass**; modules compile; synthetic end-to-end/reproducibility checks pass. Actual real-source experiment invocation refused before fitting as intended. No real model metric or useful-transfer claim.

**NO-GO for actual training:** Food.com upstream rights and evaluation protocol remain unresolved. Primary UCI 911/232 pages provide CC BY 4.0 alternative candidates; neither is a direct nutrition-recipe substitute. No acquisition/fitting of alternatives, permission outreach, Supabase/deployment/frontend work or gate closure. Existing database work is preserved as separate history; M0/R-45/RG decisions unchanged.

**Exact next objective / owner decisions:** inspect UCI 911 licensed files and provenance without fitting; resolve source-specific permitted uses and approve source-bound temporal/content/cohort/relevance/threshold/uncertainty protocol before any external fit or locked-test scoring. No immediate owner action is required for completed preprocessing/test infrastructure. Full commands, evidence limits and file inventory are in the ML-05 report.


## 2026-11-28 — PC-ML-DATA-001 Food.com qualification

Owner-authorized dataset qualification is complete locally alongside the independent database workstream. Actual ZIP CSV audit: 522,517 recipes; 1,401,982 reviews; 271,907 reviewers; 1,324,349 structurally valid explicit 1–5-star interactions from 234,559 users on 265,662 recipes. Recipe/review IDs and reviewer–recipe pairs are unique; 19 orphan reviews and 1,399 pre-publication reviews are recorded. Indian category/keyword union is 6,239 recipes (1.19%). All rows have finite nonnegative reported nutrients, but missing servings, ingredient/quantity mismatch, extreme values and nonfood categories prevent treating numeric completeness as nutrition qualification.

**Disposition: not qualified for training.** This is irkaal Food.com Recipes and Reviews, distinct from shuyangli94's previously audited dataset. Reported CC0 is not verified original-source training/distribution permission. Direct source page evidence supports per-serving nutrition; recipe historical versions, serving normalization, safety/catalogue links and the final evaluation protocol remain unresolved. No permissions outreach, model training, fabricated labels, first-party training events, Supabase/frontend change or gate closure occurred. M0 remains incomplete; R-45 and RG-01–RG-07 remain pending.

Created `scripts/qualify_foodcom.py`, `scripts/foodcom_transfer_diagnostics.py`, `backend/tests/test_foodcom_qualification.py` and `docs/03-engineering-feasibility/FOODCOM_QUALIFICATION_REPORT.md`. Raw and minimized audit data/key remain ignored under `data/`. Source archive is preserved. See the report for measured EDA, hashes, field compatibility, exclusion rules, proposed chronological split and metric definitions.

Verification: Python 3.11.6 existing backend environment; parser tests 10 passed (initial overescaped test fixture corrected after 1 failed/9 passed); full backend suite 83 passed, 1 skipped, one existing Starlette deprecation warning. Actual audit commands and Git ownership-error workaround are documented in the report. No SQL runtime/security result is claimed.

**Exact next objective:** resolve the source-specific permitted-use/provenance determination without outreach unless separately instructed; approve serving/historical-feature/label/split qualification before any experimental training export. Keep database runtime/importer validation independent and preserve PC-DATA-003/004 state. No owner action is needed to reproduce this local audit; future rights/protocol/model acceptance remain owner decisions.


**As of:** 2026-11-29
**Lifecycle:** Part 02 product workstreams in progress under explicit owner sequence exception; G4, G5, Project Blueprint and G6 approved.  
**Phase / iteration:** DB-only exact monitoring guard/consolidated preflight implemented (166 offline tests passed, 1 skipped). Live conditions and the immutable migration-assertion conflict remain to review; no hosted modification or hash changes.
**Branch:** `fresh-main...origin/fresh-main [ahead 1]`; pre-task Git status showed numerous modified and untracked files. All were preserved. Status required a one-command `safe.directory` override due Git's dubious-ownership guard; no global Git config was changed.

## Approved product direction

**Latest monitoring preflight update — 2026-11-29:** Narrow, live-conditional pg_stat_statements-1.11 exception and consolidated read-only blocker report implemented; shared pre/post guards. Offline suite 166 passed, 1 skipped. Seven hashes preserved; no hosted changes. Final report will also identify the immutable foundation migration's conflicting blanket view assertion, which prevents deployment under the unchanged execution baseline even if the monitoring exception conditions pass. Owner command/source/residual exposure in `PG_STAT_STATEMENTS_PREFLIGHT.md`; live validation and baseline reconciliation pending.

**DB-only view-preflight reporting — 2026-11-29:** The blanket PUBLIC-readable non-system view predicate is conservative, not proof of application exposure. Added exact metadata/ACL/role/dependency/extension/invoker reporting with SQL-literal and credential redaction. No exception or hosted change; actual view safety remains pending owner-run report. Seven migration hashes preserved. Offline suite 113 passed, 1 skipped. See `PUBLIC_VIEW_PREFLIGHT_REPORTING.md` for exact command; no R-45/gate closure.

**Connection diagnostic prepared:** Reported user-run deployer failure occurs during TLS connection with no SQLSTATE. Added a standalone staged, credential-safe read-only diagnostic plus ten passing offline tests. Actual cause is not yet known; agent did not connect or execute diagnostic main. Existing deployment authorization remains schema-only. Owner command/details in `POSTGRES_CONNECTION_DIAGNOSTIC.md`; no hosted changes claimed.

**User-run deployment wrapper prepared:** `scripts/deploy_supabase_schema.py` added with pinned seven hashes, credential-safe process-env handling, verified TLS, read-only target/schema/history/security preflight, explicit interactive confirmation and atomic deployment/tracking/security verification. Not executed by agent; no new hosted result. AST syntax only, no wrapper integration test. Owner command and strict blocking conditions documented in `USER_RUN_SCHEMA_DEPLOYMENT.md`. No catalogue ingestion/publication authorized.

**Hosted schema authorization / current blocker — 2026-11-28:** Controlled schema migration and non-destructive verification authorized for `ublmaovyouwryajqrnwx`; catalogue import/publication remains unauthorized. Resume attempt stopped before connection: `PLATECOACH_MIGRATION_DATABASE_URL` is absent in Process/User/Machine environment scopes. No hosted SQL, deployment or migration-history write occurred; hosted state remains unverified. Resume once the variable is available to this session. No secret was emitted or persisted.

**Latest PC-DB-005:** Actual native PG validation complete: 84 tests passed/no skips, complete SQL security fixture and role/denial audits passed. Actual serving import/retry verified 13,648 foods and 36,868 portions; 17,817,600-byte PG footprint includes indexes/TOAST/source metadata. Native history/publication/rollback and retired isolation passed. Test servers stopped; all originals preserved. Hosted authorization/history reconciliation and actual Supabase Auth/target security remain pending. Local Auth fixtures are simulated. See `POSTGRES_RUNTIME_RESULTS.md`; M0/R-45/RG gates are not globally closed by local proof alone.

**Latest — PC-DATA-004:** Forward migration resolves serving meal/event references while preserving old FKs/snapshots; owner-scoped retired history and published-only new references added. Application reference helper and guarded native PostgreSQL validation procedure implemented. Full suite 83 passed, 1 native PG test skipped (no validation DSN), one existing warning. PG runtime/least-privilege proof and hosted execution remain pending. Exact ordered procedure in `SUPABASE_INGESTION_EXECUTION_PLAN.md`. No hosted change, duplicate master import, fabricated nutrition/training or gate closure.

**Latest increment — PC-DATA-003:** Compact serving projection/importer prepared and logic-tested locally; full backend suite 66 passed with one existing warning. Master data preserved. The 13,648-food compact SQLite surrogate measures 13.34 MiB including indexes; estimated PostgreSQL serving allowance is 20–35 MiB per release. PG SQL/RLS/lock execution remains unverified and existing meal/event FKs require compatible serving references. Indian-food lexical audit and full measurements are in `docs/06-architecture/COMPACT_SERVING_CATALOGUE_REPORT.md`. No hosted/project change, paid cost, model training or gate closure.

**Latest increment — PC-DATA-002:** Expanded local USDA catalogue completed: 13,648 foods (424 Foundation, 5,431 FNDDS, 7,793 SR Legacy), 13,588 complete vectors, 1,019,238 nutrient observations, 36,868 valid portions, 62 quarantined records/observations. Real offline candidate integration passed; full backend suite is now 60 passed with one existing warning. ZIPs preserved; raw/generated data ignored. Final artifact is `data/staged/usda-unified-final-v1/`; details and storage estimates in `docs/06-architecture/USDA_EXPANDED_CATALOGUE_REPORT.md`. No hosted database changes, trained model or milestone closure.

The owner approved the product vision and capability domains in `docs/00-project-overview/PRODUCT_VISION.md` and `PRODUCT_SCOPE.md`. PlateCoach is intended for real-world use. Recommendation intelligence is central, deterministic calculations remain separate from ML, and approval does not authorize public deployment or real-user data collection.

The owner also approved a specific first-release boundary: trained food ranking uses nutrition-related context and valid interactions only. Workout tracking remains P0, but workout/recovery records cannot be first-release ranker inputs. Training-aware food ranking, integrated nutrition/training ranking and trained recovery intelligence are deferred to later release planning. The owner has approved G4, G5, the Project Blueprint and G6 as the agreed technical direction. This does not authorize Part 02/M0 or pass downstream release gates.

## Completed

- Iteration 0 repository and planning initialization; initial inventory is in `docs/00-project-overview/REPOSITORY_ASSESSMENT.md`.
- Iteration 1A problem discovery based on owner input and repository evidence; user/market problem claims remain hypotheses.
- Dual-agent operating protocol and root/repository documentation.
- Iteration 1B behavior-first research protocol for three user-segment hypotheses; execution still needs explicit authorization.
- Iteration 2A secondary market and competitive analysis, followed by Revision 1 targeted correction. No primary participant research was conducted.
- Iteration 3 feasibility pack under `docs/03-engineering-feasibility/`: React/Vite/repository assessment; stack and architecture alternatives; food and workout dataset/license feasibility; recommendation model/evaluation strategy; preliminary journeys/entities/API; security/privacy requirements; proposed MVP; cost/operations; dependency-aware roadmap and pending architecture proposals.
- Requirements and G4 governance are documented under `docs/04-requirements/`. Owner directions OD-05/13/14/15 and provisional OD-21 remain intact. RG-01–RG-07 are mandatory downstream release gates and all remain pending. G4, G5, the Project Blueprint and G6 technical direction are owner-approved. Nutrition-only ML and workout-service boundaries remain intact. Provider/region, dataset/model and threshold decisions remain open.

## Verified repository findings — G6 reinspection

- The active UI is under `frontend/`, built with React 18/Vite 5. It contains dashboard, goal/nutrition calculations, meal logging, weight/workout screens, and nutrition recommendations.
- The frontend persists its current browser state in `localStorage` (with legacy session-state migration); this is not authenticated, server-backed, cross-device persistence.
- Recommendation candidates use a synthetic demo catalogue and deterministic prototype ranking. No genuinely trained/evaluated model or rights-cleared food catalogue was found in this checkout.
- Reusable components, styles, calculations and tests support a focused refactor. The main integration debt is centralized app state and absent authenticated server/API boundaries; a full rebuild is not recommended by G6.
- An existing Supabase migration is unverified and is not treated as an approved/usable backend. No live RLS, account-isolation, backup/restore or deletion test was performed.
- No local Food.com CSV or trained model artifacts were found. User-provided Vercel logs show `vite: Permission denied`; cause remains unverified.
- Git status had previously been observed as `fresh-main...origin/fresh-main [ahead 1]` with modified/untracked work. A new status attempt during G6 returned `Permission denied`; preserve all files and do not infer a clean tree or which changes predate this task. No global Git configuration was changed.

## Evidence limits

- The three audience segments remain hypotheses; no interviews, surveys, app usability tests or market-size estimate were conducted.
- No local dataset files were present, so no dataset profiling, license-file audit, baseline reproduction or model training/evaluation occurred.
- Kaggle listing marks the Food.com dataset license unspecified; other candidate terms also require direct intended-use review. No dataset is selected.
- Public provider/pricing pages were reviewed as an access-date snapshot, not a quote, security certification or regional availability check.
- No live Supabase/Firebase/Vercel environment, build, tests, penetration test, migration or restore was run during Iteration 3.

## Open decisions and gates

- **G1 product direction/capabilities:** approved 2026-11-19; initial release P0 baseline approved; primary segment validation remains open.
- **Target user:** three owner-approved segment hypotheses remain open pending authorized user evidence.
- **Dataset:** open; rights, coverage, nutrition provenance and recommender relevance must be cleared before use.
- **Persistence/auth/provider:** G6-approved direction is Supabase Auth/Postgres/RLS plus FastAPI; selected provider/region and RG-07 due diligence remain pending.
- **Frontend:** G6-approved direction is a focused React/Vite refactor with incremental TypeScript.
- **MVP:** The 72-item P0 baseline includes persistent workflows and a genuinely trained/evaluated food recommender; dataset/model evidence remains a release dependency.
- **Public production deployment and real-user data collection:** not authorized.

## Current risks

- Problem severity, segment, willingness to use/pay and alternative friction have not been validated with users.
- ML performance and constraint safety depend on suitable rights-cleared data; no actual results exist.
- User nutrition, fitness and recovery information requires privacy controls and tested user isolation.
- Existing application/dataset artifacts and untracked files must be preserved; current Git tree has modifications/untracked paths, and the pre-task baseline is unknown.
- Workout/recovery model claims are not supported by consented longitudinal evidence.
- The first-release food ML requirement is blocked until an interaction source is rights-cleared, field-audited and evaluated; no current metric or trained model exists.
- India-first scope and date/timezone semantics are owner-approved (OD-01/18); the complete 72-item P0 baseline is owner-approved (OD-04). Age 18+, P0 weight tracking with no recency gate, ₹0 initial spend and balanced priority are approved. OD-05/13/14/15/21 directions remain approved/provisional; RG-01–RG-07 are pending mandatory downstream gates and do not alone block G4.

## Next action / gate

G6 is approved as the agreed technical direction. Part 02/M0 still require separate explicit owner authorization. The recommender runtime role must pass the M0 checks for table ownership, superuser/BYPASSRLS, inherited privileges and indirect access to workout/recovery objects. RG-01–RG-07, dataset/provider selection, primary research, public deployment and real-user collection remain separately gated. No implementation, provider setup or spending is authorized.

## Historical G4/G5 disposition before latest owner approval — superseded 2026-11-20

- OD-01/04/18 and the complete 72-item P0 baseline are owner-approved and reconciled. Final audit recommendation: **READY FOR OWNER APPROVAL**; this update does not pass G4.
- P1/deferred scope remains unchanged. Recovery check-ins are deferred; first-release food ML remains nutrition-only; workout CRUD/history/export/deletion remain independently available.
- G5 planning inputs approved (M0–M5, one developer ~10–15 focused hours/week, estimates not commitments, balanced priority, ₹0/no paid services without fresh approval, no dates); G5 remains pending.
- Blueprint remains draft. G6 is not authorized. RG-01–RG-07 remain mandatory and pending.
- No implementation, provider setup, paid spending, public deployment or real-user production data collection occurred.

## Historical G4/G5 disposition before latest owner approval — superseded 2026-11-20

- OD-01/04/18 and all 72 approved P0 requirements are reconciled. G4 audit recommendation: **READY FOR OWNER APPROVAL**; G4 remains pending owner decision.
- G5 planning assumptions approved: M0–M5; one developer ~10–15 focused hours/week; estimates not commitments; balanced priority; ₹0/no paid service without fresh approval; no calendar dates. G5 remains pending.
- Blueprint remains draft. G6 is not authorized. RG-01–RG-07 remain mandatory and pending.
- No implementation, provider setup, paid spending, deployment or real-user production data collection occurred.

## Historical G6 authorization status before architecture acceptance — superseded 2026-11-20

- Owner had approved G4, G5 and the Project Blueprint and authorized G6 architecture evaluation/design.
- G6 proposal is documented in `docs/06-architecture/`; it has since been approved as the agreed technical direction.
- Current source assessment supersedes earlier prototype inventory where changed: browser-local persistence, workout/weight UI and synthetic deterministic recommendations exist; no authenticated service, server persistence, rights-cleared food catalog or trained/evaluated model exists in this checkout.
- RG-01–RG-07 remain mandatory and pending. No dataset, learning algorithm, production provider/region or host is selected. No provider project, migration, subscription, deployment or real-user collection is authorized.
- No application implementation occurred. G6 approval did not authorize Part 02/M0; separate owner authorization remains required.

## G6 architecture approval — current owner instruction (2026-11-20)

- G6 System Architecture is approved as the agreed technical direction.
- All documented constraints, unresolved decisions, dependencies and RG-01–RG-07 gates remain in force. G6 does not authorize Part 02/M0, implementation, provider setup, migration, spending, deployment or real-user data collection.
- Before M0 enables a recommender database role, verify it does not own application tables, hold superuser or `BYPASSRLS`, inherit privileged roles, or gain indirect workout/recovery access through privileged objects. M0 acceptance and threat checks are specified in the architecture roadmap.
- Dataset/algorithm/rights, ML threshold/evaluation protocol, provider/region/hosting and external release gates remain unresolved.
- Next action only if desired: owner separately authorizes Part 02/M0. This status update performed no implementation, tests or infrastructure work.



## M0 execution snapshot — 2026-11-20

Owner authorization: Part 02/M0 only. Additive frontend TypeScript API contracts/client, FastAPI JWT/auth boundary, Python package boundary, local placeholders, P0 boundary map, threat model, nutrition-only allowlist, PostgreSQL catalog audit and denied-query SQL have been created. Frontend TypeScript check passed; frontend suite passed 32/32; production build passed; backend suite passed 13/13 (one Starlette TestClient deprecation warning). The required database-role assertions remain unverified: no psql/server executable or active local service was found; an existing PostgreSQL 18 data directory was left untouched; the runtime role and reviewed schema are not present. M0 remains in progress, not complete. RG-01–RG-07 remain pending.


## M0 closure status update — 2026-11-20

The required PostgreSQL runtime security proof is still blocked: Docker/daemon and PostgreSQL executables are unavailable, WSL has no installed distribution, and the existing PostgreSQL 18 data directory was deliberately left untouched. The security runner stopped at its missing-`psql` check before any connection; no database SQL was executed. R-45 remains Open/blocking and M0 is not complete. Frontend typecheck, 32 tests and production build passed; backend auth/transaction tests passed 4/4, but its API TestClient case stalled and the full backend suite is not claimed as passing. npm triage is recorded in `docs/06-architecture/M0_SECURITY_VERIFICATION_AND_NPM_TRIAGE.md`; no package changes were made. RG-01–RG-07 remain pending.


## Owner clarification — central data platform — 2026-11-22

Supabase PostgreSQL/Auth/RLS is the approved central backend/data platform; Supabase Storage is for permitted images/assets only where needed. The canonical PostgreSQL platform holds application records and food catalogue/provenance. FastAPI owns authoritative nutrition calculations and serves the evaluated nutrition-only recommender. No duplicate durable application data store is planned.

After M0, a rights-gated real food-catalogue ingestion/validation/quarantine/reviewed-promotion pipeline into Supabase PostgreSQL is an explicit M2 deliverable. Synthetic/dummy data is restricted to isolated development/testing and must not enter the production catalogue. Dataset/source rights remain unresolved; pipeline work requires M2 authorization.

This update does not provision Supabase, incur costs, start M1/M2, change M0's PostgreSQL security blocker, or pass any RG-01–RG-07 gate.


## M0 Supabase CLI verification correction — 2026-11-22

The owner directed that no standalone PostgreSQL server be installed. The replacement M0 plan uses the official Supabase CLI local stack in an isolated temporary project with a reviewed synthetic fixture and no hosted-project link. Current checks found no `supabase` or `docker` command; Node 22.19.0/npm 11.5.2 exist; WSL query access was denied; RAM could not be read. The OS registry reports Windows 10 Home Single Language, display version 26H2, build 26300, AMD64; verify Windows compatibility before any installation. Docker-compatible runtime/WSL changes require separate approval. R-45 remains open and M0 incomplete; no install or database tests occurred.

## Owner-authorized product workstream reprioritization — 2026-11-22

- The owner authorized advancing dataset audit/selection, additive Supabase schema/migrations, real-data ingestion/normalization/validation/quarantine/versioning, legitimate nutrition-model work, and FastAPI/React integration despite incomplete M0 verification.
- This does not redefine milestone scope or mark M0 complete. R-45 remains open and production-blocking; RG-01–RG-07 remain pending. No Docker/WSL troubleshooting unless needed for a concrete product implementation/test. No hosted project, spend, production migration, deployment, or use of synthetic production/training data.
- Current product increment (PC-DATA-001): FDC Foundation Foods is selected as a traceable CC0 composition source. The official October 2026 snapshot has been acquired and staged outside Git; it has not been imported or published to Supabase. Open Recipe Corpus remains a rights/provenance candidate; Food.com interaction rights are unclear, so no legitimate recommendation-interaction dataset or model is selected/trained yet. Verified snapshot results and hashes are recorded in `docs/03-engineering-feasibility/DATASET_SOURCE_AUDIT.md`.
- Additive catalogue migration and FDC staging/quarantine adapter are implemented locally but are not applied to a database; source files remain outside Git. Tests use synthetic fixtures only as isolated unit-test inputs and do not establish real dataset statistics or model evidence.

## PC-DATA-001 actual FDC staging result — 2026-11-22

- The official USDA FDC Foundation Foods October 2026 snapshot was acquired outside Git and staged from actual source rows in a versioned, checksummed external directory. Actual counts: 424 input/accepted foods, 22,098 nutrient observations, 394 portions across 291 foods, 40 quarantined nutrient observations and 1 basis-review observation. Detailed quality breakdown, source/artifact hashes and limits are in `docs/03-engineering-feasibility/DATASET_SOURCE_AUDIT.md`.
- Focused adapter and migration-contract checks passed 12/12. Full backend discovery was attempted but collection failed because `psycopg` and `jwt` are missing from the available Python environment. No database runtime checks were performed.
- The additive migration remains unapplied/unverified; no food rows were promoted, no frontend source changed in this increment, and no recommendation model was trained. Recipe/interaction rights remain unresolved. M0/R-45 and RG-01–RG-07 remain open; no hosted service, spending, production migration, deployment or real-user data occurred.

## SUPA-DEV-001 hosted development project preparation — 2026-11-27

- The owner reports creating a hosted Supabase development project. This is recorded as project state, not a production provider/region decision. The project URL, key and remote schema were not inspected; no remote database query or mutation occurred.
- Added placeholder-only frontend/backend environment templates and Git ignore rules. The existing React app has no Supabase JS client/auth module and does not yet consume `VITE_*`; FastAPI verifies JWTs but its recommendation route returns 503 and does not connect to Postgres. The backend `.env.example` is not auto-loaded by current startup code.
- Audited both repository migrations. Do not apply as-is: the base schema has owner-mismatched workout child FK risk and conflicts with approved adult, authoritative meal-calculation and historical-target semantics; the catalog migration needs explicit source-rights filtering and verified role state. Remote migration history remains unknown because the Supabase CLI/config are absent.
- No migration, data upload, database object, key, paid service or deployment was touched. R-45 and RG-01–RG-07 remain pending.

## SUPA-DEV-001 database foundation follow-up — 2026-11-27

- Added an unapplied, forward-only corrective migration while preserving both earlier migration files. The draft addresses versioned adult self-attestation without DOB, profile-owner FKs, validated composite workout child ownership, normalized meal items with service-only writes, effective-dated target history, explicit local date/IANA-zone/UTC event semantics, approved-source catalogue policies, and least-privilege role separation/audits.
- Added 10 static migration contract tests; all 10 passed. The new migration and existing role/catalog static contracts passed 14/14 together. Added a rollback-only synthetic local SQL ownership/security fixture; it has not been executed because no Supabase CLI/local database is available. Full backend test collection remains blocked by missing `psycopg` and `jwt` packages.
- The CLI/config are absent; a temporary official npm CLI invocation stalled and was cancelled without creating a cache/config or modifying project manifests. The owner reports remote migration history is empty, but it remains unverified pending secure read-only dashboard/CLI inspection. No hosted SQL, migration, repair, data upload, or role change occurred.
- `git status` was later read through a command-scoped safe-directory override: `fresh-main...origin/fresh-main [ahead 1]`; numerous modified and untracked files remain. No global Git setting was changed. R-45 remains open, M0 incomplete, and RG-01–RG-07 pending.
- Next: confirm remote migration history read-only; if it differs, stop and reconcile. Validate SQL only on an authorized disposable local Supabase instance before any hosted change. No M1 or frontend connection is started.

## PC-DB-ML-002 database and ML readiness — 2026-11-27

- Added local forward-only migration `202611270002_recommendation_events_and_preferences.sql`; the earlier 202611050001, 202611220001 and 202611270001 migration files remain unmodified by this increment. The new draft adds owner-scoped food preference rows, versioned served-slate metadata, per-candidate position/catalogue provenance and explicit user feedback actions with RLS and composite owner FKs. No `ignored` action is encoded.
- Added the database entity diagram/authority boundary and a nutrition-only feature/ranking/event contract. Deterministic eligibility precedes model scoring; workout, weight, soreness, fatigue, sleep and recovery are excluded; first-party event records remain out of Release 1 shared-model training.
- Audited the official UCI Recipe Reviews dataset metadata: 18,182 listed instances/15 features, CC BY 4.0, explicit star ratings where zero means no rating. Documented that its published fields lack nutrition/ingredients/portions and its recipe universe is top-100 list placement. It remains an experimental candidate only; file not downloaded, no model trained/evaluated, no labels or counts beyond UCI's metadata claimed.
- Read-only dashboard inspection: lowercase `platecoach` displays `main PRODUCTION`, migration page's “Run your first migration” prompt, and 0 `public` tables. It was not treated as Dev. A separate title-case `PlateCoach` project is paused with disabled DB controls. Neither was labeled Dev; intended Dev history/schema therefore remain unverified. No SQL, remote CLI, or project state change was used.
- Added local SQL fixture assertions for two-account preference/impression/candidate/feedback isolation plus indirect workout/recovery access through synthetic nested views and a SECURITY DEFINER RPC. Focused tests passed **31/31**. Full `pytest` collection failed because `psycopg` and `jwt` are missing and the root invocation did not include `backend/src` on the import path. No dependencies were installed. SQL fixture remains unexecuted without a local Supabase runtime; static tests do not prove actual RLS behavior.
- No frontend, provider, model, food data, hosted schema, migration, or service was changed. M0/R-45 remains open; RG-01–RG-07 remain pending. Dataset rights/label suitability, algorithm, model thresholds and provider/region remain unresolved.
- Exact next action: owner identifies which project is the intended Dev project and makes it available for read-only inspection (without sending keys/passwords in chat). Then verify the selected project's migration history and schemas, reconcile the local migration chain, and execute SQL only in an approved disposable local Supabase stack before considering any hosted changes.


## ML-09 ML workstream update, 2026-11-29

ML-09 completed one Food.com individual content ridge experiment. Unseen-recipe and five-support MAE gains were 0.0011 and 0.0062 stars versus bias, below the pinned 0.02 target. Known-user retrieval had zero hits in 256 queries versus five for popularity. NO-GO for final evaluation. Proposed next evidence is a matched within-person choice with recorded exposure and a later held-out choice. See [ML-09 results](03-engineering-feasibility/ML09_RESULTS.md).


## ML-10 ML-only update, 2026-11-29

ML-10 pairwise local pilot implementation complete. L2 logistic A-minus-B model, separate five-outcome records, randomized source/versioned cards, individual support-only fitting, frozen later evaluation, approval/consent gates and participant bootstrap summary implemented. Prepared 11 real source-linked cards. 56 focused tests passed with two existing fixture warnings. Genuine collection awaits owner and privacy/consent approval. See docs/03-engineering-feasibility/ML10_PILOT.md for commands, pilot design and prespecified criteria. No genuine participant choices collected.


## ML-11 backend-only update, 2026-11-29

ML-11 backend integration complete. Authenticated recommendation/feedback/model lifecycle APIs use individual L2 pairwise learning over domain-eligible candidates, default disabled, with consent-gated shadow/beta modes. In-memory user transactions, idempotent feedback, source/versioned presentation snapshots, reset and frozen evaluation metrics implemented. Local source adapter and exact commands in docs/03-engineering-feasibility/ML11_BACKEND.md. Focused integration suite passed 22 tests with one dependency warning. Beta remains inactive. Persistent storage and reviewed distinct evaluation-pair scheduling remain explicit dependencies.


## ML-12 backend persistence, 2026-11-29

ML-12 implemented PostgreSQL individual preference persistence with a private profile-linked JSONB aggregate, FORCE RLS, restricted backend role, transaction-local verified claims and row-locked updates. Feedback idempotency, concurrent updates, restart recovery, consent withdrawal, reset/delete and deterministic database-outage fallback are covered. Actual local PostgreSQL 18.7 / FastAPI focused suite: 23 passed, one existing dependency warning. Draft migration 202611290001_individual_preference_state.sql awaits DB-workstream chain review and separately authorized hosted execution. Tests used a minimal synthetic profile schema, not the complete hosted chain. See docs/03-engineering-feasibility/ML12_PERSISTENCE.md. No hosted changes, beta activation or genuine collection.


## ML-13 frontend integration, 2026-11-29

ML-13 connected Coach preference controls to authenticated APIs with in-memory token handling, consent acknowledgment, initialization, explicit outcomes, status, reset and withdrawal. Frontend tests 34 passed, build/typecheck passed; backend focused tests 23 passed with one existing warning. Complete seven baseline migrations plus ML-12 applied to fresh PostgreSQL 17; signed-JWT HTTP, server/repository restart recovery and Chrome UI/mobile regression passed on synthetic fixtures. Source/local demo and hosted dependencies are in docs/03-engineering-feasibility/ML13_FRONTEND.md. No hosted changes or real beta activation.


## ML-14 hosted readiness, 2026-11-29

ML-14 wired Supabase sign-in/session restoration/refresh, removed the local token connector, bound pending UI actions to account identity and composed durable preferences through the existing restricted runtime pools and catalogue repository. Default mode remains disabled. Reused pending-ml12.json for the eighth-migration handoff. Actual results: 38 frontend tests, build/typecheck passed; full backend 228 passed / 35 opt-in skips / 3 existing warnings; local PG17 eight-migration, two-owner RLS, HTTP restart and SDK refresh/browser flow passed. Hosted credentials were absent, so live compatibility remains pending. Exact configuration and owner-run verification in docs/03-engineering-feasibility/ML14_READINESS.md.
