# PlateCoach Documentation Changelog

- 2026-12-01: Recorded focused personal A/B learning fixes and actual missing Render secrets.

- 2026-12-01: Recorded food-search, refresh recovery and gated preference API integration.

- 2026-12-01: Recorded guarded personal Render configuration failure reporting and local restart test.

- 2026-12-01: Recorded personal-account persistence adapter, local PostgreSQL validation and pending hosted configuration.

## Flexible recommendation targets - 2026-12-01

Live release evidence: application commits eab395f and 8d411aa pushed to fresh-main. Final Render deployment dep-dc74qb8m7kps73d8u8rg succeeded/Live (1m39s); Vercel JgH4rx8uCB9wEcZ4CgxYEE55Dx3V Ready on 8d411aa. Final full backend307 passed/43 opt-in skipped/3 existing warnings; frontend64 passed plus TypeScript and presentation-mode build. Two final live tests passed (60.31s), verifying all diets, exhausted macros, projected overruns after actual USDA intake exceeds targets, zero calories, unknown allergen denial, real converged learning with observed ranking changes, duplicate acknowledgements, session isolation and model reset. Actual live USDA rows through the pair planner produce 7/21 vegan single/pair options,11/55 vegetarian,14/91 eggetarian,18/153 unrestricted for the reported remaining vector. Leading vegan pair: tofu palak plus dal palak,1098.055 kcal,78.441g protein,159.753g carbs,21.593g fat; carbohydrate excess154.8g is disclosed rather than claiming an exact match. Existing assemblies suffice; no dataset expansion or fabricated nutrition.

Browser: final public vegan Auto portions show527g tofu meal/557kcal/45g protein; manual half portion176g/186kcal; logging expands actual measured ingredient weights and immediate totals. Two-meal mode shows21 vegan combinations and combined macro deviations. Three real browser directional responses fitted convergedv3/norm0.21451,then resetv0; added synthetic meal removed, original sample logs preserved. Final public page recovered after free-instance idle shutdown; one existing-service restart and bounded health checks restoredHTTP200. Earlier post-deploy live attempts timed out during this interruption; the final two-test rerun passed. Free-host cold starts and temporary-storage resets remain disclosed. Phone-width attempt was blocked by browser network suspension,so no new mobile verification is claimed. Ignored QA file removed. No Supabase schema/catalogue/security/credential changes and no real-participant ML activation. No owner action required for this fix; production gates remain open. Next objective: owner-selected application work, preserving temporary-storage and ML limitations.

Removed per-macro eligibility vetoes in the shared candidate pipeline and two-meal planner. Diet, ingredient exclusions and unknown allergy evidence remain hard filters. Remaining calories cap planned food; exhausted calories suggest no extra eating. A deterministic protein/calorie objective uses smaller macro-overrun penalties; genuine pairwise scores still order comparable nutrition-fit groups. Auto portions range from quarter to one-and-a-half servings, with independently sized pairs and measured ingredient nutrition. Cards disclose macro overruns and exceeded targets. Existing 7 vegan/11 vegetarian/14 eggetarian/18 unrestricted USDA assemblies cover the reported 1100 kcal/115g protein/5g carbs/68g fat case. Adaptive A/B cards now use actual quantities and each presented portion is revalidated separately. Personal-account ML collection remains disabled.

Validation: full backend307 passed/43 opt-in skipped/3 existing warnings; final focused17 passed; frontend63 passed,TypeScript and presentation-mode production build passed. Regression cases cover all diets, exhausted/exceeded macros, zero/exceeded calories, conflicting goals, allergy exclusions and adaptive quantities. Existing actual model learning/isolation/restart tests pass. Deployment and live verification are next. No hosted database changes or production-gate completion.


## Live stability verification and final correction — 2026-12-01

Core release b706164 is live on Render and Vercel. Confirmed the same Vercel project now owns canonical https://platecoach.vercel.app and redirects platecoach-43c2.vercel.app with307. Supabase Site URL is canonical; both exact personal callbacks are allowlisted. Live canonical CORS200 and foreign-origin400 verified; alias is tested as a frontend redirect, not an unnecessarily permitted API origin. Two marked fresh Auth accounts passed signup, password login, actual token refresh, real13648/13588 USDA catalogue, all4 diets, food/weight/workout snapshots, remaining-target limits and content-based account isolation. Browser: fresh empty onboarding→dashboard; saved105kcal banana survives refresh/logout/login; second account has own2336kcal target/zero meals/zero workouts; firstaccount target2215→1715; weight68.2 and1workout/20minutes/1set/10repetitions verified. Historical118g banana105kcal edited100g89kcal then deleted0. Synthetic three choices produced convergedv3/norm0.24931 and moved tofu palak fifth→first; optional further round and skip preserve3directional choices; vegan replacement questions remain eligible; model resetv0 verified. Live automated synthetic test independently verifies3 duplicate submissions do not increment progress, changed learned rankings, separate sessions, reset and origin restrictions. Auth fixture users remain marked for browser tests; passwords/tokens never printed or stored plaintext.

Additional corrections from browser audit: hide stale recommendation snapshots unless date,portion,diet,targets and exact food log match; show unknown/loading state instead of false zero preferences; disable completion actions while refreshing; correct personal-learning copy; validate adult onboarding details and reject non-positive target results; coordinate Google/email busy state and preserve entered email on errors while clearing passwords. Phone-width live-app frame390x844 verified375px content/viewport with scroll bar,no horizontal overflow,92px bottom padding versus69px navigation, both exits and blank registration. This is responsive browser QA,not physical-device/Safari testing. Ignored local QA HTML and encrypted fixture handoff are not deployed. Latest checks: fullbackend295 passed/42 opt-in skipped/3 existing warnings; latest CORS/account focused3passed;frontend61passed/typecheck and actual presentation-mode production build passed. Final correction3d8169c is deployed; live evidence follows. Google and SMTP activation are explicitly deferred by owner; no Google client/verified SMTP exists. Personal tracking remains temporary and resets after server restart; Supabase Auth identity persists. No database migration,ingestion,password rotation,paid resource or real-participant ML activation. Production gates remain open.


Release evidence: code3d8169c deployed successfully on Render(dep-dc6s9k2vcj2c73f2hlp0) and Vercel(D4nq61Kj68soeqdbEavvqd9g2rFt). Verified the stale-result fix on the live390px phone frame:18 meal cards disappear during a portion refresh, then return with110g/half-portion nutrition; no stale regular-portion label/values remain. New browser document at canonical root restores the authenticated account and1715kcal profile; after actual backend replacement the Auth session still restores but temporary application records are empty and onboarding opens, exactly matching reset disclosure. Empty onboarding cannot advance. Final desktop audit corrected the sidebar to Personal workspace and removed its AI badge for accounts with collection disabled; synthetic presentation labels remain in demo mode. Google/SMTP are prepared but inactive by explicit owner direction. Next owner setup is one combined Google web-client plus verified free SMTP configuration; no manual regression-test commands are required. Physical-device/browser-restart and Google consent/email delivery are not claimed verified. No production milestone or release gate is completed.


Final deployment check: a52c0e1 is live on Render(dep-dc6sdk3rjlhs7381cl3g) and Vercel(Amz5QddZ6gnPUsWr1EcSVHHQBWSj). The final backend replacement cleared the marked temporary profile/history while the existing Supabase login remained authenticated; sign-out returned to welcome. Existing-account registration was exercised in the deployed UI and gave the explicit Sign in message; password cleared. The final live synthetic suite passed again on this backend(6.18s): three duplicate answers ignored, actual ranking changed, separate sessions, reset, canonical CORS/alias redirect and denied foreign origins. Temporary encrypted credential handoff/public test key/local responsive QA fixture were removed; marked Auth test identities are retained. Two final explanatory strings now distinguish missing targets from actual remaining-target limits. Latest frontend61 tests/typecheck and presentation-mode production build pass. No further backend change is required for this copy-only frontend update. Owner-deferred single setup: Google web OAuth client with https://ublmaovyouwryajqrnwx.supabase.co/auth/v1/callback, plus a verified SMTP sender/account; configure privately in Supabase, then enable VITE_SUPABASE_GOOGLE_ENABLED only after provider activation. Brevo Free supports300 emails/day(subject to sender verification and activation); current Supabase confirmation setting remains unchanged. No other owner-run testing commands are required.

## Consolidated stability and account integration — 2026-11-30

Replaced the disconnected signup/draft boundary with restored Supabase identity and verified per-account temporary storage using the existing presentation endpoints and engines. Completing fresh onboarding now renders the dashboard without a login redirect. Existing saved profiles restore their own dashboard; root restores existing Auth sessions, while explicit welcome/sample routes remain available. Email/password and Google PKCE UI share the existing Auth SDK; Google remains gated pending owner-supplied web-client configuration. Specific allowlisted errors cover existing accounts, invalid credentials, unconfirmed email and rate limits. Auth callbacks are sanitized, sign-out waits for queued saves, requests acquire current tokens bound to the captured account, and backend verifies identity before deriving a disjoint account namespace. Synthetic capabilities cannot select account storage. Genuine-account experimental ML collection remains disabled on server and UI; synthetic demonstration learning remains intact. Added on-demand shared health warm-up, bounded startup/GET retries and no automatic replay of writes. Retry-save action preserves current state; welcome shows recoverable backend errors. Corrected misleading personal profile/training labels; preserved premium styling and sample exits.

Hosted Auth inspection: project ublmaovyouwryajqrnwx had an incorrect platecoach.vercel.app Site URL and no redirect allowlist. Saved actual Site URL https://platecoach-43c2.vercel.app/ and exact callback https://platecoach-43c2.vercel.app/?journey=personal. Email confirmation was already OFF and remains unchanged; Google is disabled with empty credentials; custom SMTP is absent. Owner confirms no Google client or verified SMTP exists and explicitly directs deploying other fixes without waiting. Render public publishable-key verifier configuration saved; no migration credentials, database migrations, catalogue changes or existing runtime password changes. Permanent persistence remains deferred to avoid reopening unavailable credentials. Actual full backend 295 passed/40 skipped/3 existing warnings; frontend 60 passed, typecheck/build passed before final UI label/callback capture changes (final checks running). New tests exercise separate accounts/demo, forged/missing tokens, all diets, disabled personal ML, restoration within the same server, reset after process replacement, and exact CORS. Next: commit/deploy both services, perform live API and browser verification, record evidence limits. No production gate is declared complete.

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

## Runtime prompt failure reporting - 2026-11-30

Owner reported failure immediately after hidden publishable-key prompt. Existing wrapper hid all stages and assertion reasons; exact cause is not recoverable from that output alone. Added stage-specific reporting, whitespace trimming, fixed assertion messages and existing credential-safe exception classification. Tracks whether password rotation actually committed. No hosted action or password rotation executed. Four focused credential tests passed. Next: rerun the same interactive command and review its sanitized stage/message; do not send credentials.

## Runtime credential/start workflow - 2026-11-29
Existing deployer now supports --configure-runtime --test-hosted: explicit terminal approval for ONLY two runtime password rotations, hidden password/publishable-key prompts, local SCRAM verifier generation, atomic rotation, restricted-role connection checks, process-only environment and backend startup. Child excludes migration/PG admin/service/preference credentials; beta stays disabled. --start-runtime --test-hosted reuses existing passwords without rotation. Owner authorizes existing test accounts and marked data; their credentials are entered privately by the local workflow, never in chat. Hosted harness covers Auth/401, two-user meal isolation, real food search, profile/goal/weight/workout/meal/daily/recommendation persistence and backend restart; no accounts created. Hosted execution has NOT occurred in the agent process (no migration secret/accounts provided). Native PG17 validation of pending eighth migration on existing complete baseline passed forced RLS, two-user read/write isolation and workout/weight denial, all rolled back; seven migrations unchanged, eighth remains separately unauthorized. Backend suite 227 passed/35 skipped/3 existing warnings; frontend typecheck passed, 37 tests passed. Frontend applicationClient uses refreshed authenticated API transport. Next: owner runs single interactive command, approves rotation and enters two existing test accounts; review actual hosted test output.


## Persistent FastAPI integration - 2026-11-29
Owner reports hosted catalogue published. Implemented owner-scoped SQL profile/explicit goal versions/USDA search with portions/atomic meals and immutable calculated snapshots/daily totals/deterministic database candidates. Startup opens only configured restricted pools and closes on shutdown; JWT claims stay transaction-local. Weight/workout sessions/exercises/sets use user-JWT PostgREST, never food-ranking credentials. Experimental preference service is not activated. Seven committed migration hashes preserved; no hosted changes or catalogue re-ingestion. Dedicated runtime secrets are absent here, so hosted Auth/persistence/restart tests remain unexecuted. ML-12 draft role flags/required JSON keys tightened; separate approval and native deployed-baseline validation remain required. See backend/.env.example and existing deployment handoff for startup/password instructions.


## DB committed-setup resume - 2026-11-29

DB: corrected search-path/tie-order fingerprint comparison without SQL migration or ledger changes; added committed-only resume, live catalogue status, no-op published handling and denied automatic source reapproval. Prepared/tested separate FastAPI runtime pools and env variables. Local regression checks passed; no hosted operation. Existing handoff updated.

## DB fast-track workflow — 2026-11-29

Updated existing deployer for guarded combined setup and safe known-P0001 reporting; corrected/revalidated non-superuser role-creator compatibility, archived prior baseline and updated two pins. Added setup consent/atomicity/real tracking/integrity regressions; 219 tests plus SQL fixtures passed. Current command and pending approval recorded in existing deployment handoff. No hosted changes.

## 2026-11-29 — ML-08B Food.com private experiment completed

Owner prioritized Food.com and explicitly asserted acquisition of local-use rights. Recorded that assertion separately from independently verified grants/commercial clearance; pre-fit experimental disposition and protocol remain pinned. Original ML-05 partitions/artifacts and every ML-07/08 Restrain manifest/model/result hash are preserved. No final-test labels decoded or scores calculated.

Actual strict fitting used 1,059,479 training / 132,435 validation ratings. Snapshot-limited models reused existing eligibility: 1,051,044 train / 131,172 validation. Trained bias, observed-rating-only MF, content/residual ridge and gradient boosting, plus predefined hybrid blends; popularity/global mean reused training statistics. Snapshot event MAE/RMSE: rating bias **0.445599/0.716529**, MF **0.445582/0.716538**, content **0.493589/0.737316**, boosting **0.458073/0.713139**, bias/content **0.448468/0.714014**. All stars remain on 1–5 scale; no raw Restrain comparison.

No meaningful overall or matched-personalization improvement is demonstrated. Pure-content unseen-recipe macro gain **0.002536**, CI **[-0.000436, 0.005439]**; both-unseen gain **0.015322**, CI **[0.012396, 0.018231]**, is small/exploratory. Three-support hybrid gain **0.001088**, CI spans zero; five-support gain negative. In full-catalogue 64-user retrieval, popularity hits 1/64 and other models 0/64. Both content ridge solves hit the 300-iteration budget, so numerical convergence is not claimed; MF/boosting also use bounded budgets. No blanket verdict against the dataset/model families.

**50 focused tests passed, two all-missing synthetic-fixture warnings; four modules compile.** Verified 1,577,853 saved predictions and 32 fresh-input round trips; corrected a helper-only float32 fallback precision mismatch without refitting. Total run 511.77 s. Models, predictions, hashes and metadata remain ignored under `data/ml08b/foodcom-private-validation-v1/`. Report, actual commands, cohort/Indian metrics, costs and limits: `docs/03-engineering-feasibility/ML08B_VALIDATION_RESULTS.md`.

**Decision / exact next objective:** retain Food.com as an owner-authorized local research benchmark; **NO-GO for current-model final evaluation or production**. Propose ML-09 around a Food.com-specific practical target and one convergence-controlled inductive user/content model (or explicit feedback fold-in), with identical calibrated baselines and snapshot limitations. No new tuning, source discovery, Restrain fit, rating merge, final-test opening, Supabase/database/frontend work, spend or M0/R-45/RG closure occurred. No owner action is needed to finish ML-08B; a future increment remains a separate decision.

## DB owner-run deployment handoff — 2026-11-29

Recorded explicit revised-baseline deployment authorization and owner-reported passing hosted preflight. Verified seven hashes and existing guarded transaction/preflight flow; 50 focused tests passed. Added terminal handoff with exact execution command/confirmation. No migration/deployment-code changes or hosted execution.

## 2026-11-29 — DB unapplied baseline correction and real PG17 revalidation

- Corrected strict monitoring definition comparison for unqualified PG17 projections, preserving token boundaries and catalog/signature/ownership/dependency checks.
- Archived original foundation SQL/checksum; added matching owner-only SQL monitoring predicate and one conditional view-audit exclusion. Other six migration hashes unchanged. Added revised manifest and deployment pins; updated standalone role audit and removed superseded blanket-blocker report.
- Strengthened non-vacuous count-only monitoring evidence; fixed psycopg percent escaping in the actual post-deployment verifier. Added native PG17 runner and offline/live negative/manifest/consolidated regressions.
- Actual PostgreSQL 17.12 + extension 1.11: all seven migrations, **203 tests**, complete SQL security fixtures and role audits passed. No hosted execution or real catalogue import. [Full evidence, checksums, limits and owner command](06-architecture/PG17_BASELINE_CORRECTION_RESULTS.md).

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


## 2026-11-29 — Exact pg_stat_statements guard / consolidated read-only preflight

- Added source-reviewed conditional exception only for exact PG17 pg_stat_statements-1.11 monitoring definitions, roles, masking and PostgREST isolation; shared pre/post checks. Added one read-only report collecting independent blockers.
- Explicitly blocks unchanged migration execution on the foundation's conflicting blanket view assertion; no hidden rewrites, managed grant changes or migration-hash changes. Offline suite 166 passed, 1 skipped; no hosted execution. Details in `PG_STAT_STATEMENTS_PREFLIGHT.md`.

## 2026-11-29 — ML-06 alternative qualification completed

Recovered the failed Restrain download without repeating completed downloads or Food.com work. Public rating/catalogue/consent files pass publisher SHA-256; no partial file remains. Actual candidates: Restrain 21,500 Taste ratings / 2,150 participants / 520 foods; UCI 18,182 rows, 15,795 retained pairs / 12,420 reviewers / 100 recipes; Japanese 178,304 liking ratings / 199 participants / 896 images. Authoritative ignored qualification bundle: `data/ml06/qualification-v4/`.

Restrain is the recommended **experimental candidate**: dataset/component CC BY 4.0 and public-anonymized-data consent evidence captured; minimized exports exclude clinical/demographic fields and image assets. 520/520 source descriptor joins verified; zero USDA identities promoted, 33 ambiguous lexical candidates / 487 unmapped, 457 shared name-token representations. Its graph has 52 disconnected ten-food blocks; content generalization is the priority. Japanese dataset grant is absent; UCI chronology/upstream provenance and sparse positive reviews remain limitations.

Implemented bounded resumable acquisition, minimized adapters, original-scale/group guards, disjoint splits, train-only name features, statistical baselines and guarded L2 content regression with explicit inference-only feedback. **35 focused tests passed**; no real model fitted. Source-bound fit guard refuses absent approvals. Exact evidence, methods, readiness matrix and proposed pinned protocol are in `docs/03-engineering-feasibility/ML06_QUALIFICATION.md` and `ML06_RESTRAIN_PROTOCOL.json`.

**Actual training NO-GO pending owner acceptance of that specific Restrain rights disposition and evaluation protocol.** Proposed first authorized execution: validation-only name-only versus name+category content regression against mean/bias baselines, testing unseen-food MAE and separate three-rating new-user calibration. Test cells remain locked; no broad discovery needed. No Supabase/application-database/frontend/deployment/outreach/spend or real-user collection; existing work preserved and no M0/R-45/RG closure.


## 2026-11-29 — DB-only PUBLIC-view preflight evidence

- Added standalone read-only view/owner/ACL/inheritance/definition/dependency/invoker/extension report and integrated evidence output into the existing deny branch. No automatic platform exception, grant modification or hosted action.
- All seven migration hashes preserved; full offline suite 113 passed, 1 skipped. Exact owner command and unresolved-evidence limits in `PUBLIC_VIEW_PREFLIGHT_REPORTING.md`.

## 2026-11-29 — ML-05 dataset resolution and training preparation

ML-only implementation complete: new `platecoach_ml` package (`prepare.py`, `core.py`, `experiment.py`), synthetic contract tests and `docs/03-engineering-feasibility/ML05_IMPLEMENTATION.md`. Hash-verified prior audit reused; actual local bundle `data/ml05/foodcom-prepared-v4/` contains 1,324,349 strict interactions (1,059,479 / 132,435 / 132,435), separate limited-snapshot exports, 518,343 accepted snapshot recipes and explicit quarantine/missingness/train-only sparsity/cohort evidence. Stable HMAC user/recipe scope retained; no USDA ID mapping or imputation. Raw and generated data remain ignored.

Implemented approval-gated popularity, regularized rating bias, content preference and experimental hybrid, chronological publication/candidate controls, cold/new-item/Indian cohorts, MAE/RMSE/NDCG/Recall/HR/coverage, paired user bootstrap and independent nutrition/eligibility violation audit. **28 focused tests pass**; modules compile; synthetic end-to-end/reproducibility checks pass. Actual real-source experiment invocation refused before fitting as intended. No real model metric or useful-transfer claim.

**NO-GO for actual training:** Food.com upstream rights and evaluation protocol remain unresolved. Primary UCI 911/232 pages provide CC BY 4.0 alternative candidates; neither is a direct nutrition-recipe substitute. No acquisition/fitting of alternatives, permission outreach, Supabase/deployment/frontend work or gate closure. Existing database work is preserved as separate history; M0/R-45/RG decisions unchanged.

**Exact next objective / owner decisions:** inspect UCI 911 licensed files and provenance without fitting; resolve source-specific permitted uses and approve source-bound temporal/content/cohort/relevance/threshold/uncertainty protocol before any external fit or locked-test scoring. No immediate owner action is required for completed preprocessing/test infrastructure. Full commands, evidence limits and file inventory are in the ML-05 report.


## 2026-11-28 — Standalone PostgreSQL connection diagnostic

- Added safe read-only parsing/endpoint/password/DNS/TCP/TLS/auth diagnostic with no raw exception/credential output, verified TLS only, and exact local PowerShell instructions. Ten offline tests passed; no actual diagnostic connection or deployment run by agent.

## 2026-11-28 — User-run guarded schema deployment script

- Added standalone Python/psycopg schema deployer with seven pinned hashes, target/TLS and read-only preflight, exact confirmation, drift lock/recheck, atomic migrations/tracking and post-commit verification. Credentials never printed/persisted; catalogue/publication excluded.
- AST syntax checked only; script not executed by agent. Added exact PowerShell instructions and documented fail-closed compatibility/privilege limits; no hosted changes claimed.

## 2026-11-28 — Hosted schema resume blocked before connection

- Recorded schema-only authorization for `ublmaovyouwryajqrnwx` and actual environment preflight: `PLATECOACH_MIGRATION_DATABASE_URL` absent in Process/User/Machine scopes. No connection string exposed/persisted; no hosted connection, SQL, deployment or migration tracking change. Catalogue ingestion/publication remains out of scope.

## 2026-11-28 — PC-DB-005 actual PostgreSQL validation

- Executed native PostgreSQL 18.7 migrations, full SQL fixture, role audits and backend tests: 84 passed/no skips. Added forward timezone-validator permission correction and fixed unapplied draft audit/test-fixture defects discovered at runtime.
- Imported/retried real USDA serving bundle locally: 13,648 foods, 13,588 complete vectors, 36,868 portions. Actual PG catalogue/source size 16.99 MiB including indexes/TOAST. Preserved master checksum and stopped temporary servers.
- Added `POSTGRES_RUNTIME_RESULTS.md` with execution evidence, simulated-Auth limits, fixes, sizes and remaining hosted gates. No hosted Supabase changes or costs.

## 2026-11-28 — PC-ML-DATA-001 Food.com qualification

Owner-authorized dataset qualification is complete locally alongside the independent database workstream. Actual ZIP CSV audit: 522,517 recipes; 1,401,982 reviews; 271,907 reviewers; 1,324,349 structurally valid explicit 1–5-star interactions from 234,559 users on 265,662 recipes. Recipe/review IDs and reviewer–recipe pairs are unique; 19 orphan reviews and 1,399 pre-publication reviews are recorded. Indian category/keyword union is 6,239 recipes (1.19%). All rows have finite nonnegative reported nutrients, but missing servings, ingredient/quantity mismatch, extreme values and nonfood categories prevent treating numeric completeness as nutrition qualification.

**Disposition: not qualified for training.** This is irkaal Food.com Recipes and Reviews, distinct from shuyangli94's previously audited dataset. Reported CC0 is not verified original-source training/distribution permission. Direct source page evidence supports per-serving nutrition; recipe historical versions, serving normalization, safety/catalogue links and the final evaluation protocol remain unresolved. No permissions outreach, model training, fabricated labels, first-party training events, Supabase/frontend change or gate closure occurred. M0 remains incomplete; R-45 and RG-01–RG-07 remain pending.

Created `scripts/qualify_foodcom.py`, `scripts/foodcom_transfer_diagnostics.py`, `backend/tests/test_foodcom_qualification.py` and `docs/03-engineering-feasibility/FOODCOM_QUALIFICATION_REPORT.md`. Raw and minimized audit data/key remain ignored under `data/`. Source archive is preserved. See the report for measured EDA, hashes, field compatibility, exclusion rules, proposed chronological split and metric definitions.

Verification: Python 3.11.6 existing backend environment; parser tests 10 passed (initial overescaped test fixture corrected after 1 failed/9 passed); full backend suite 83 passed, 1 skipped, one existing Starlette deprecation warning. Actual audit commands and Git ownership-error workaround are documented in the report. No SQL runtime/security result is claimed.

**Exact next objective:** resolve the source-specific permitted-use/provenance determination without outreach unless separately instructed; approve serving/historical-feature/label/split qualification before any experimental training export. Keep database runtime/importer validation independent and preserve PC-DATA-003/004 state. No owner action is needed to reproduce this local audit; future rights/protocol/model acceptance remain owner decisions.


## 2026-11-28 — PC-DATA-004 serving FK compatibility

- Added forward-only serving meal/event references with full composite FKs, owner/release matching, preserved legacy snapshots and restricted historical deletion. Added owner-scoped retired reads and published-only new-reference checks.
- Added application reference contract, guarded native PostgreSQL initializer, opt-in runtime test and exact migration/ingestion procedure. Full suite 83 passed, 1 skipped (native DSN unset), one existing warning. No hosted execution or new storage copy.
- Recorded poha (flattened rice dish) and khichdi lexical gaps; excluded the groundcherry false positive. PostgreSQL/R-45 proof and hosted authorization remain pending.

## 2026-11-28 — PC-DATA-003 compact serving preparation

- Added nullable compact serving projection, provenance/portion retention, content-addressed versioned bundle, batched atomic idempotent importer and separate publisher. Added local-only migration draft with search index and source-rights RLS plus read-only PostgreSQL size query.
- Measured full versus compact SQLite surrogates including indexes; prepared PostgreSQL planning range with explicit runtime-evidence limits. Actual Indian-food description audit records matched foods, gaps and false positives. Master and ZIPs preserved.
- Full backend suite: 66 passed, one existing warning; real compact bundle import/retry passed in isolated harness. No hosted connection/change, paid infrastructure or model training. Detailed evidence in `COMPACT_SERVING_CATALOGUE_REPORT.md`.

## 2026-11-28 — PC-DATA-002 expanded USDA catalogue

- Added local ZIP CSV FNDDS/SR Legacy ingestion, provenance-preserving unified staging, source/canonical nutrient IDs, explicit source energy/portion handling, quarantine, missingness and nutrition/candidate integration. Ignored all raw/generated `data/` artifacts and preserved source ZIPs.
- Actual final stage: 13,648 foods, 13,588 complete vectors, 1,019,238 nutrient observations, 36,868 portions, 62 quarantined records/observations. All complete rows passed the offline engine/candidate integration; full backend suite 60 passed with one existing warning.
- Added `USDA_EXPANDED_CATALOGUE_REPORT.md` with source checksums, representative foods, measured sizes, estimated database footprint, reproduction and evidence limits. No hosted database or frontend change, model training, or milestone/gate closure.

## 2026-11-28 — PC-DB-ML-003 local implementation

- Confirmed the repository is writable and preserved all pre-existing modified/untracked work. Git status used a command-scoped safe-directory override; global Git settings were unchanged.
- Added a deterministic Decimal nutrition domain, explicit FDC normalized-row adapter, safety-first nutrition feature preparation, deterministic fallback ranking, and a validated external-label contract that excludes workout/weight/recovery features.
- Added focused backend tests for nutrition arithmetic, FDC mapping/provenance, hard constraints, no-target handling, fallback ordering, and label boundaries. Using Python 3.11.6 at `backend\.venv\Scripts\python.exe`, the full backend suite passes **57 tests**; `pip check` reports no broken requirements. One Starlette/httpx deprecation warning remains.
- Re-ran FDC October 2026 staging outside Git: 424 accepted records, 40 quarantined observations, 1 basis-review observation, and no promotion. The domain adapter maps 364 foods to complete calorie/macronutrient vectors and excludes 60 rows with missing required observations. USDA's [Foundation Foods documentation](https://fdc.nal.usda.gov/Foundation_Foods_Documentation/) identifies energy IDs 2048 (Atwater specific factor), 2047 (Atwater general factor), and legacy 1008; the adapter explicitly prefers 2048, then 2047, then 1008 and retains the selected ID in features. No dataset was copied into the repository.
- Recorded the owner-confirmed future Supabase target. No hosted database, migration, dashboard or CLI action occurred. Local migration execution and SQL isolation fixture remain unverified pending an available Python/local database runtime.
- No fitted model or metric is claimed; recommendation interaction rights/labels and evaluation acceptance remain unresolved. Migration contract unit tests pass, but SQL migrations and the isolation fixture have not run against PostgreSQL.

## 2026-11-19

- Initialized Part 01 discovery documentation and recorded the repository assessment.
- Recorded that the existing React/Vite frontend is assessment evidence only; implementation approach remains for G6 approval.
- Captured the owner's authoritative G1 product vision and approval of all capability domains.
- Added problem discovery synthesis, problem statement, product vision/scope, and hypothesis personas; explicitly marked user/market claims as unvalidated where evidence is absent.
- Recorded dataset freedom, Supabase as preferred but unselected, frontend decision at G6, and the prohibition on public production deployment/real-user data collection without separate authorization.
- Updated project status, master plan, decision log, user actions, and iteration log for completion of Iteration 1A and the Iteration 1B handoff.
- Added repository-wide `AGENTS.md`, permanent sequential agent workflow guidance, and an exact active-task handoff record. Updated project tracking to pause after Iteration 1A until the owner instructs work to resume.
- Added the Iteration 1B user research plan and updated active task/project tracking; research execution remains blocked on explicit owner authorization, and no participant data was collected.
- Added Iteration 2A secondary market and competitive research deliverables, with source URLs/access dates, counterevidence, evidence limits, and open assumptions; updated project tracking, decisions/risk records and owner actions. No primary research or implementation was performed.

## 2026-11-20 — Iteration 2A Revision 1

- Corrected the secondary market research without restarting it: documented competitor inclusion/exclusion rules and expanded official-source coverage; separated seven recommendation categories and standardized feature codes; corrected India food-data study dates/references and limits; compared published offers without inferring affordability; added an explicit O1 falsification framework; reconciled discovery and research-plan segments; and strengthened behavior-first interview/survey probes, cost consent, data reluctance and safety boundaries.
- Added `docs/02-market-user-research/REVISION_RECORD.md`; updated all six Iteration 2A reports, `docs/01-ideation/USER_RESEARCH_PLAN.md`, and project tracking.
- No participants were contacted, no personal data was collected, and no dataset, architecture, product/technology choice, or implementation was approved.

## 2026-11-20 — Iteration 3 feasibility

- Added a ten-document technical/product feasibility pack under `docs/03-engineering-feasibility/`, based on inspected repository code and linked official technical/data/licensing sources.
- Recorded the current frontend's actual coverage and gaps; compared architecture alternatives; assessed candidate food/workout data, model formulation/evaluation, security/privacy, proposed MVP, operational costs and dependency-aware roadmap.
- Updated current status and next actions to owner review and Iteration 4 requirements/Blueprint draft. Architecture, dataset, provider, MVP and frontend proposals remain unapproved.
- No application, test, data, migration or deployment file changed; no participant research or model evaluation was performed.

## 2026-11-20 — Iteration 4 requirements and Blueprint draft

- Clarified first-release data isolation: workout CRUD/history and account export/deletion retain authorized access to workout records; only recommendation and ML paths are barred from querying/using workout/recovery data. Recovery check-in collection remains deferred. Expanded AC-45 traceability to workout lifecycle and account data management; preserved AC-46.

- Recorded the owner's approved first-release ML boundary: nutrition-only food recommendation; persistent workout tracking remains P0 but its data is excluded from ranking/training inputs; training-aware ranking, integrated nutrition/training ranking and trained recovery intelligence are deferred.
- Reconciled the SRS, functional/data/ML requirements, first-release scope, acceptance criteria, traceability matrix, journeys, domain model, API contract, Blueprint, pipeline and open decisions. Preserved existing requirement IDs and added AC-45/AC-46 for feature isolation and future enablement.
- Updated decision/status/active-task/master-plan/risk/action/iteration tracking. The decision approves this scope boundary only; remaining G4/G5 decisions, dataset, provider and architecture remain open. No implementation or external data collection was started.

- Added 13 requested requirements deliverables under `docs/04-requirements/` plus four supporting Blueprint documents for integrated architecture, conceptual relational schema, ML/data pipeline and deployment alternatives.
- Defined stable FR/NFR/ML/SPS IDs, ten end-to-end journeys, proposed P0/P1/P2 priorities, 38 objective acceptance scenarios and capability-to-requirement-to-journey-to-API/data/ML/test traceability.
- Recorded India-first, 18+, no-paid-spend and first-release trained model as provisional owner assumptions. No user segment, dataset, metrics, model, provider, frontend, budget or architecture was selected.
- Updated current project status and G4/G5 owner actions. No application code, production migration, dataset, build/test, paid service or deployment was changed/run.

## 2026-11-20 — G4 audit and G5 plan continuation

- Recorded owner-approved decisions: age eligibility 18+, required P0 weight tracking without a recency gate, ₹0 initial development spend, and balanced delivery priority. The proposed age-attestation mechanism remains pending privacy/legal review.
- Audited requirements traceability and cross-document consistency. Recorded the G4 verdict as NOT PASSED with material formula, nutrition safety, consent, retention/deletion and escalation blockers; preserved the approved nutrition-only recommender and workout-service data boundaries.
- Drafted the G5 M0–M5 dependency-aware delivery sequence, deliverables, exit evidence, risks and effort estimates without dates; added official free-tier references and ₹0 limitations. Dataset, provider and frontend remain undecided.
- Updated the Project Blueprint, master plan, status, decision/risk/action/active-task records and open-decision register.
- No application implementation, dataset selection, service provisioning, paid spend, deployment or participant research was performed.

## 2026-11-20 — Apply approved OD-05/13/14/15/21 directions

- Reconciled the five owner decisions across requirements and tracking while keeping owner approval separate from external review status.
- Specified configurable/declinable meal allocations without unreviewed numeric guardrails; deletion objectives for applicable data, features and queued work with stale-processing suppression and provider-verified backup disclosures; Release 1 exclusion of first-party personal events from shared-model training; optional/off-by-default analytics and separate research; medical/injury no-recommendation behavior; and the provisional two-formula/no-target path.
- Updated existing requirement/acceptance IDs and trace links; preserved the first-release nutrition-only recommender boundary, authorized workout CRUD/export/deletion, deferred recovery check-ins and AC-45/46.
- G4 remains NOT PASSED; qualified nutrition/clinical/privacy/legal and provider reviews remain pending. G5 remains draft; no G6 authorization.
- No implementation, migrations, provider setup, data collection, dataset selection, public deployment or spending was performed.

## 2026-11-20 — SDLC governance revision: downstream release gates

- Recorded the owner-approved distinction between G4 requirements approval and mandatory qualified nutrition/clinical, privacy/legal and provider reviews.
- Created `docs/04-requirements/RELEASE_GATE_REGISTER.md` for RG-01–RG-07, each with scope, accountable review role, required evidence, blocking condition and pending status.
- Updated G4 exit criteria and audit: pending external gates no longer automatically block G4, but G4 remains not ready for owner approval because OD-01/04/18 are material unresolved requirements decisions.
- Reconciled acceptance/traceability, requirements, Blueprint and M0–M5 dependencies. Preserved all approved product boundaries, workout/ML isolation, deferred recovery check-ins and AC-45/AC-46.
- No G4/G5 approval, G6 authorization, implementation, provider setup, spending, deployment or real-user data collection occurred; no external review is claimed.

## 2026-11-20 — Final G4 owner-decision reconciliation

- Applied OD-01, OD-04 and OD-18 across requirements, acceptance criteria, traceability, API/domain/schema, journeys and Blueprint.
- Recorded the exact approved P0 inventory (27 FR, 19 NFR, 4 DATA, 6 ML, 9 SPS, 7 SAFE = 72); retained P1/deferred scope and kept quantitative NFR proposals provisional.
- Recorded owner-approved G5 planning inputs without marking G5 approved. Preserved RG-01–RG-07 as mandatory/pending and all restrictions on implementation, provider setup, spending, deployment and real-user production data.
- G4 audit recommendation: READY FOR OWNER APPROVAL; G4 remains for the owner's decision.

## 2026-11-20 — G6 system architecture proposal

- Recorded the project owner's approval of G4, G5 and the Project Blueprint and authorization of G6 architecture evaluation/design.
- Created nine G6 architecture deliverables under `docs/06-architecture/`: system architecture, ADRs, recommended stack, database, backend/API, frontend, ML, deployment and implementation roadmap.
- Updated the Blueprint, repository assessment and project tracking to reflect the current frontend and owner approval state. The prototype has browser-local persistence, working profile/meal/progress/workout UI and synthetic deterministic meal recommendations; it has no authenticated service, server database or genuinely trained recommender in this checkout.
- Recommendation remains a proposal pending owner acceptance: focused React/Vite refactor; Supabase Auth/PostgreSQL/RLS candidate; focused FastAPI nutrition-recommendation service; local-first offline ML/data manifests. Dataset/algorithm and deployment region remain open.
- Rechecked official provider prices/limits on 2026-11-20. ₹0 supports local/synthetic development only; no provider project, subscription, migration, deployment or real-user collection was authorized or performed. RG-01–RG-07 remain pending.

## 2026-11-20 — G6 architecture security, authority and ML corrections

- Recorded owner's directionally accepted G6 proposal with final approval pending; no implementation or M0 started.
- Specified Supabase JWT verification, identity derived from verified subject, a dedicated non-BYPASSRLS recommender DB role, nutrition-only grants/RLS and negative cross-account/invalid-token tests.
- Assigned authoritative goal and meal calculations/validation to server-side Python domain services and durable records to PostgreSQL; directed centralized TypeScript service modules incrementally.
- Added measurable ML acceptance proposal for source rights/provenance, label validity, leakage-safe warm/cold splits, fixed-seed baselines, HR@10/other ranking metrics and confidence intervals, constraint checks, reproducibility and rollback. Absolute threshold and split protocol remain pending owner decision.
- Updated G6 architecture documents, Project Blueprint and tracking records. No provider, role, database, migration, model or deployment was created.
- Validation was document/source inspection and official-source review. No implementation, tests/build, provider runtime, migrations, professional review or deployment was performed.

## 2026-11-20 — G6 System Architecture owner approval

- Recorded explicit approval of G6 as the agreed technical direction while retaining all constraints, open decisions, dependencies and pending RG-01–RG-07.
- Carried the additional recommender-role privilege/ownership/indirect-access checks into M0 as a blocking acceptance criterion.
- Recorded that Part 02/M0 require separate owner authorization; no implementation, provider setup, migration, spending, deployment or real-user collection was authorized or performed.

## 2026-11-20 — M0 authorized implementation

- Added focused M0 frontend TypeScript API boundary, FastAPI/JWT scaffold, Python domain package boundary, local-only settings and security audit/test artifacts.
- Preserved all existing UI, prototype work and untracked files. No migration was applied.
- M0 stays in progress because PostgreSQL role/catalog and denied-query tests could not be executed locally; see Iteration Log.

## 2026-11-20 — M0 closure verification and dependency triage

- Recorded actual local-tool availability and the safe `psql` guard result; PostgreSQL runtime security verification remains blocked and R-45 stays open.
- Recorded frontend typecheck, 32-test, and production build passes; backend API TestClient stall and incomplete full-suite result are stated without claiming a pass.
- Added npm dependency advisory triage. No dependency files, database, service, system toolchain, migration, provider, or deployment were changed.


## 2026-11-22 — Supabase platform and catalogue-ingestion reconciliation

- Reconciled current architecture and planning docs to the owner's clarification that Supabase PostgreSQL/Auth/RLS is the central data platform, with Storage limited to permitted assets where needed and FastAPI owning authoritative calculations/recommendation APIs.
- Added a post-M0, explicitly M2-scoped real food-catalogue ingestion/validation/reviewed-promotion pipeline into Supabase PostgreSQL. Synthetic/dummy data is isolated to development/testing and prohibited from production catalogue promotion.
- Preserved all authorization gates: no provisioning, spend, production data, M1/M2 execution or change to M0 status; RG-01–RG-07 remain pending.

- Follow-up consistency pass updated current product/requirements/Blueprint records and narrowed OD-09 to deployment-specific due diligence; dataset/model and release gates remain open.


## 2026-11-22 — M0 verification shifted to Supabase CLI local stack

- Superseded the standalone PostgreSQL installation plan with an isolated official Supabase CLI local-stack plan.
- Recorded current Windows/tool availability, prerequisites requiring owner approval, loopback-only port 55432, fixture isolation and local-vs-hosted test boundaries.
- No installation, system service change, hosted project, database test, paid cost or M1 work occurred. M0/R-45 remain open.

## 2026-11-27 — Hosted development project preparation

- Added frontend/backend placeholder-only environment templates and ignored local `.env` files. No project-specific keys or credentials were read or stored.
- Audited both Supabase migrations and recorded compatibility blockers in `docs/06-architecture/SUPABASE_DEV_PROJECT_PREPARATION.md`; no remote schema/history was queried, and no migration/data was applied.
- Supabase CLI/config and application Supabase client/DB integration remain absent. M0/R-45 and RG-01–RG-07 remain open.

## 2026-11-27 — Forward-only Supabase database foundation correction

- Added `supabase/migrations/202611270001_secure_database_foundation.sql`; preserved the existing Phase 2 and food-catalogue migrations unchanged.
- Added attested 18+ eligibility without DOB, owner-bound profile and workout FKs, normalized meals/items with server-only write permissions, effective-dated goal snapshots, UTC/IANA/local-date semantics, explicit catalogue source-rights read checks, and least-privilege staging/runtime role audits.
- Added 10 passing static migration-contract tests and a local-only rollback SQL fixture for RLS isolation, owner-FK violations, catalogue approval, denied recommender reads, and transaction-local claims cleanup. Runtime SQL remains unexecuted.
- Added `SUPABASE_DATABASE_FOUNDATION_ASSESSMENT.md` and reconciled current tracking. Remote migration history remains unverified; owner reports no migrations applied. No hosted SQL/migration/data operation, CLI setup, frontend change, paid service, or deployment occurred. M0/R-45 and RG-01–RG-07 remain pending.

## 2026-11-22 — Product workstream reprioritization and dataset/pipeline foundation

- Recorded the owner's explicit authorization to advance source research, Supabase schema, real ingestion, nutrition ML and API/UI integration while M0 security verification remains incomplete. This changes task sequence only, not milestone definitions or gates.
- Added a sourced source-rights audit and selected FDC Foundation Foods (CC0) for initial composition sourcing; recipe content and interactions remain unresolved as documented.
- Added an unapplied Supabase catalogue migration and a real-snapshot FDC staging normalizer with provenance/checksum, validation, quarantine and safe versioned output behavior.
- Focused pipeline/migration contract tests pass 9/9. Full backend collection is blocked by missing `psycopg`/`jwt` in the existing venv. Database runtime security remains unverified; R-45 stays open.

### Evidence update — 2026-11-22

- Acquired the official USDA FDC Foundation Foods October 2026 JSON snapshot outside the repository and staged it in a fresh v5 directory outside Git. Actual run: 424/424 foods accepted; 22,098 nutrient observations retained; 394 portions across 291 foods; 40 nutrient observations quarantined; 1 basis-review observation. The source SHA-256 and per-artifact SHA-256/row counts are in the manifest and dataset audit.
- Re-ran focused adapter/migration-contract tests after adding artifact integrity assertions: 12 passed. No migration was applied, no catalogue rows promoted, and no PostgreSQL security/runtime check was performed.
- Recipe/interactions rights remain unresolved; no ML training or metrics exist. M0/R-45 and RG-01–RG-07 remain open.

## 2026-11-27 — Database and ML readiness contracts (PC-DB-ML-002)

- Added a forward-only local preference/recommendation-event migration, schema ER diagram, nutrition-only feature/ranking/event contract, and UCI Recipe Reviews candidate audit.
- Expanded the local-only synthetic security fixture with A/B preference and recommendation-event isolation plus denied nested workout/recovery views and SECURITY DEFINER RPC access.
- Focused tests passed 31/31. Full root pytest collection is blocked by missing `psycopg`/`jwt` dependencies and a backend import path configuration issue. The SQL fixture was not executed.
- Dashboard inspection found the lowercase `platecoach` project marked production with an empty public schema; a separate title-case `PlateCoach` project was paused. The intended Dev target/history remains unverified. No hosted state, SQL, data, or secrets were changed/used. M0/R-45 and RG-01–RG-07 remain pending.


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


## ML engineering handoff - 2026-11-30

Owner accepts ML-14 as locally validated and pauses standalone ML development. Remaining hosted preference integration belongs to the active DB/runtime workflow. Consolidated checklist is now at the top of docs/06-architecture/HOSTED_SCHEMA_DEPLOYMENT_HANDOFF.md, covering separately authorized migration eight, third restricted runtime role, Supabase refresh, API routing, authorized two-owner persistence/restart verification, deterministic fallback and disabled mode. Existing runtime configuration still supports only two passwords and strips preference credentials; its third-role extension remains an explicit DB task. Five build-tool advisories are retained with conditional static-runtime versus dev/build exposure assessment in the existing npm triage. Next ML milestone is controlled beta evaluation after hosted integration and consent/privacy approval. No new deployment scripts, migration execution, beta collection, model training or dependency changes.
