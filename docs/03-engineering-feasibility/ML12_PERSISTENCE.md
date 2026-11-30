# ML-12 persistent individual preferences

Implemented PostgresPreferences through the ML-11 transaction/get/reset repository contract. The optional local FastAPI factory selects it when PLATECOACH_PREFERENCE_DATABASE_URL is configured. Default experimental mode remains disabled. Use restricted database credentials that can SET ROLE platecoach_preference_runtime. The adapter rejects a superuser, BYPASSRLS role, their members and members of the table-owner role. Connections use existing transaction-local verified JWT claims. Pool adapters must return idle connections.

## Schema handoff to DB workstream

Inspected public.user_food_preferences, recommendation_impressions, recommendation_candidates and recommendation_feedback from 202611270002. Dietary exclusions/preferences keep their existing representation. Existing impressions require catalogue UUID/version foreign keys and their feedback vocabulary cannot express paired choices, frozen weights, consent or reset state. The ML-11 local provider uses source identities rather than those catalogue UUIDs. No mappings or substitute IDs were created.

Draft forward-only migration supabase/migrations/202611290001_individual_preference_state.sql adds one private JSONB state table linked to existing profiles(user_id) with deletion cascade. It stores individual weights, event/model revision, feature version, complete presentation/feedback snapshots and frozen evaluation records. Separate consent, reset-generation and update-time columns support consent withdrawal and reset bookkeeping. Existing catalogue/event tables and pinned migration files were preserved. The DB workstream must reconcile this draft against actual hosted history, deployment allowlists and runtime role provisioning before authorizing execution. No hosted migration/data change was made.

FORCE RLS and explicit owner policies apply to the backend-only NOLOGIN role. Public and authenticated roles receive no direct state-table access. Operator provisioning must grant the dedicated runtime role to a restricted backend login, without privileged memberships. Do not use Supabase service-role or database-owner credentials. A durable consent grant is provisioned through repository.set_grant(subject, Grant(consent_reference, authorized, phase)) on the operator path after applicable approvals. User request bodies cannot authorize themselves. ML-11 file grants are ignored for PostgreSQL-backed consent state.

## Transactions and lifecycle

Each outer user transaction creates/locks that owner's row with INSERT ON CONFLICT and SELECT FOR UPDATE, then persists the complete aggregate at commit. The same row lock spans feedback idempotency, model update, consent recheck and reset. Exceptions roll back all changes. Thread-local transaction state prevents nested cross-owner access and supports concurrent requests. Every outer connection returns to idle through the existing recommendation_transaction helper. No process cache is authoritative.

Reconstruction of the service/repository from the same database reloads parameters, feature/model revisions, exposures, feedback and consent. Evaluation rows preserve frozen prediction/context and weights through the existing support/evaluation phase behavior. Consent is rechecked under the update lock, preventing withdrawal races from accepting new feedback. Reset clears weights, feedback and presentations and increments reset_generation while retaining consent. Old presentation IDs become unavailable. Withdrawal revokes consent and resets evidence atomically. Complete deletion removes the aggregate. Later status reads can create an empty, unconsented state, so deletion cannot restore authorization. Profile deletion cascades through the FK.

## Frontend contracts

Existing authenticated endpoints and payloads remain supported. DELETE /v1/preferences/consent withdraws consent and clears individual evidence. DELETE /v1/preferences removes all individual state. DELETE /v1/preferences/model resets learning while retaining consent. GET /v1/preferences/model reports version and persisted feature_version. Feedback replay remains idempotent for retained presentations. Duplicate conflicts, stale versions, unknown-owner presentation IDs and authorization errors retain ML-11 status codes. A database outage during recommendation scoring returns domain-filtered deterministic recommendations with preference_storage_unavailable. Feedback cannot be durably acknowledged during an outage and callers should retry the same presentation ID after recovery.

## Actual local execution

Prepared an isolated PostgreSQL 18.7 cluster under ignored data/ml12/pgdata on loopback port 55462. Tests use new randomly named platecoach_validation_ml12 databases, synthetic profiles and a restricted LOGIN role. They apply only the ML-12 draft to a minimal profile fixture, not the full hosted migration chain. A first server attempt did not survive the tool process boundary. Running server startup and tests together recovered the local test path.

PowerShell reproduction from the repository root, with the local cluster available:

    $env:PLATECOACH_ML12_NATIVE_TESTS='1'
    & data/native-pg/runtime/pgsql/bin/pg_ctl.exe -D data/ml12/pgdata -l data/ml12/postgres.log -o '-p 55462 -h 127.0.0.1' -w start
    backend/.venv/Scripts/python.exe -m pytest backend/tests/test_preference_postgres.py backend/tests/test_preference_api.py backend/tests/test_recommendation_api.py backend/tests/test_auth_boundary.py backend/tests/test_pairwise.py -q

Tests exercise actual database persistence, service reconstruction, rollback, reset/withdraw/delete, eighteen concurrent updates, concurrent duplicate feedback, direct RLS ownership isolation, consent recovery and deterministic fallback. Existing disabled/shadow/beta and nutrition tests are included. Native tests require explicit local opt-in and have no hosted-target configuration path. No real participants or beta collection were activated.

Remaining frontend dependencies are reviewed migration deployment/role provisioning, the production connection-pool factory, a trusted user-profile/catalogue provider, approved consent/retention handling and the existing frontend request/response/withdraw/reset controls. Distinct support/evaluation beta scheduling remains the ML-11 provider dependency. JSONB rewrites the individual aggregate on each transaction, so retention and history limits need review before scaling.

Final focused result: 23 passed in 16.82 s, including three native PostgreSQL tests, with one existing Starlette/HTTPX deprecation warning. Four modified API modules compile. Concurrent duplicate feedback applied exactly one update. No full hosted-chain validation is claimed.
