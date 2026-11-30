# ML-13 local frontend preference integration

Coach now includes an optional Food preferences panel using the existing authenticated API client. It supports status, initialization with an explicit consent acknowledgment, scoring/recommendations, Prefer A/B, neither, no preference, skipped, reset, withdrawal and disconnect. Tokens remain in page memory and are cleared on disconnect or 401. Choices and weights are stored through the backend. The panel displays source names, portions, nutrient values and mode/evidence status. Existing Coach cards continue to provide the local fallback experience. No workout, weight or recovery state enters preference requests.

The current local connector accepts an already-issued authenticated token. Integrating the application sign-in/refresh provider is a hosted frontend dependency. The backend initialization receipt records the approved consent reference and acceptance timestamp. Client acknowledgment cannot grant beta enrollment. The backend operator and applicable privacy/consent approvals continue to control authorization.

## Demonstration

From the repository root in PowerShell, start the existing local API factory with its required JWT issuer/JWKS configuration. Optional PLATECOACH_PREFERENCE_DATABASE_URL must use the restricted local database runtime login and the reviewed schema. The factory defaults to disabled mode.

    $env:PYTHONPATH='backend/src'
    backend/.venv/Scripts/python.exe -m uvicorn platecoach_api.local_preferences:create_app --factory --host 127.0.0.1 --port 8000

In another terminal:

    npm --prefix frontend run dev

Open the printed local Vite URL, finish or reuse local setup and open Coach. Connect a valid authenticated local session in Food preferences. With experimental access disabled, recommendations remain deterministic. Consent acknowledgment, initialization and choices require an already authorized test participant. Withdraw revokes that authorization and clears learning. Reset clears learning while preserving operator enrollment. Explicit initialization is required again after reset.

Vite proxies /api to loopback port 8000. PLATECOACH_PROXY_TARGET overrides the development proxy target. Hosted deployment must configure the corresponding reverse proxy or approved API-origin/CORS setup. No cross-origin bearer-token relaxation was added.

## Reproducible synthetic full-stack regression

Portable PostgreSQL 17 binaries already exist under data/pg17-validation/runtime/pgsql/bin. The isolated ML-13 cluster is data/ml13/pgdata on loopback port 55463. If stopped, start it once with pg_ctl -D data/ml13/pgdata -l data/ml13/postgres.log -o '-p 55463 -h 127.0.0.1' -w start. Skip server startup if it is already listening. Run:

    backend/.venv/Scripts/python.exe -u scripts/validate_ml13.py

The runner creates a fresh disposable database, applies the complete seven-migration baseline plus the ML-12 migration, inserts synthetic adult/profile fixtures, provisions a restricted synthetic runtime login and serves locally signed JWTs with a real loopback JWKS endpoint. It verifies unauthenticated rejection, four actual HTTP feedback updates, server/service restart with a new repository, persistent model recovery and a ranking change. PostgreSQL major version is asserted to be 17.

It then starts Vite on port 5187, the API on port 8087 and headless Chrome on port 9337. The browser connects through the frontend, acknowledges consent, initializes, submits a directional choice and all three nondirectional outcomes, resets, withdraws, disconnects and checks a 390px viewport for overflow. Outcomes are synthetic test actions. Screenshot and result evidence are ignored under data/ml13/. Chrome must launch outside environments that block its debugging port. No real account enrollment, participant choices or beta activation occurred.

## Results and limits

Actual executed results are 34 frontend tests passed, frontend build passed and TypeScript checking passed. The focused backend suite passed 23 tests with one existing Starlette/HTTPX deprecation warning. The full eight-migration PostgreSQL 17 chain, signed-JWT HTTP/restart checks and Chrome browser flow passed. Source descriptions and the existing local catalogue remain subject to the earlier pilot review. The full-chain test uses local Supabase Auth SQL stubs and a synthetic identity provider. Actual hosted Auth/PostgREST/provider behavior remains a deployment check.

The first end-to-end attempt exposed an obsolete synthetic goal code, corrected to the schema’s maintenance value. A later HTTP timeout was recovered with the loopback proxy configuration and a longer test startup timeout. Chrome initially could not launch in the sandbox and succeeded in the approved local test run outside it. Visual review found and corrected an initially unreadable background. None of these recoveries changed source schemas or real data.

Minimum hosted dependencies are DB-workstream approval and deployment of the forward migration, restricted runtime-role provisioning, production catalogue/profile and connection providers, the application sign-in/refresh token provider, an approved API reverse proxy and reviewed consent/retention and independent evaluation-pair scheduling. Existing beta gates remain mandatory. Hosted Supabase and real beta collection were untouched.
