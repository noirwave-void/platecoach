# ML-11 backend experimental preference integration

Implemented authenticated FastAPI recommendation ranking, individual feedback/version/reset APIs, three operating modes and a local source-catalogue provider. The default service mode is disabled. The existing app continues to return 503 until a candidate provider is configured. The local factory supplies the prepared USDA cards through the existing domain prepare_candidates and deterministic_fallback pipeline.

## Local demonstration

Run from the repository root in PowerShell after installing the existing backend and optional ML dependencies in its Python 3.11 environment.

    $env:PYTHONPATH='backend/src'
    backend/.venv/Scripts/python.exe -m pip install -r backend/requirements-ml08b.txt
    backend/.venv/Scripts/python.exe -m platecoach_ml.pairwise_catalog
    $env:PLATECOACH_PREFERENCE_MODE='disabled'
    backend/.venv/Scripts/python.exe -m uvicorn platecoach_api.local_preferences:create_app --factory --host 127.0.0.1 --port 8000

Supply the already supported SUPABASE_JWT_ISSUER and SUPABASE_JWKS_URL configuration, and a genuine authenticated-user JWT in a local environment variable PC_ACCESS_TOKEN. Authentication remains enforced. To request deterministic results locally:

    $headers = @{Authorization = 'Bearer ' + $env:PC_ACCESS_TOKEN}
    $body = '{"local_date":"2026-11-29","time_zone":"Asia/Kolkata","occasion":"lunch"}'
    Invoke-RestMethod -Uri http://127.0.0.1:8000/v1/recommendations -Method Post -Headers $headers -ContentType application/json -Body $body

The first-party synthetic integration demonstration, including learned ranking changes and isolation, runs without external services:

    backend/.venv/Scripts/python.exe -m pytest backend/tests/test_preference_api.py -q

## Contracts and individual lifecycle

POST /v1/recommendations retains its existing request schema. It returns filtered recommendations, operating mode, deterministic fallback reason and an optional randomly ordered A/B presentation. A verified JWT subject owns every state operation. Client-selected user IDs and raw food features are excluded from the request contract.

GET /v1/preferences/model reports the individual version, feature version and directional support count. POST initializes authorized state. DELETE purges model, feedback and outstanding exposures for that subject. A fresh reset invalidates all old presentation IDs.

POST /v1/preferences/feedback accepts presentation_id and outcome. Outcomes are prefer_a, prefer_b, reject_a, reject_b, neither, no_preference and skipped. Only prefer_a/prefer_b contribute directional model labels. Rejections do not imply a preference for the alternative. Each recorded event preserves the exact server-issued food cards, nutrient vectors, source versions, permitted occasion/date/time-zone/dietary preference context, timestamps, consent reference, phase, presentation probabilities and model version. Repeat identical feedback is idempotent while its presentation is retained. Conflicting answers and stale model revisions produce 409. Cross-user IDs return 404. Presentations expire after ten minutes. Outstanding caches are bounded to 100 per user.

GET /v1/preferences/evaluation returns that subject's later evaluation outcome counts, directional accuracy and log loss against deterministic and random baselines. Counts for rejection, neither, no preference and skipped remain separate. The support model freezes when the operator changes that participant's server grant phase to evaluation. Only support events enter the existing convergent L2 logistic fit.

## Flags and eligibility

PLATECOACH_PREFERENCE_MODE is disabled, shadow or experimental_beta. Shadow performs experimental scoring while retaining deterministic ordering. Experimental beta uses learned ranking only after three directional support answers and valid operator-issued consent/authorization. The threshold of three is an implementation screening choice, not validated sufficiency. Missing dependencies, failed/nonfinite scoring and absent/insufficient models use deterministic fallback. All ranking operates exclusively on candidates admitted by the existing nutrient-budget, allergen, ingredient and dietary-tag checks.

For a later approved beta, PLATECOACH_BETA_APPROVAL_FILE names an operator-controlled JSON file containing owner_approved and privacy_consent_approved booleans and a participants object keyed by authenticated UUID. Each value needs authorized true, a consent_reference and phase support or evaluation. The owner and applicable privacy/consent reviewers must approve activation and actual data collection first. No beta approval file was created or beta activated in this iteration.

PLATECOACH_LOCAL_PROFILES optionally points to an operator-controlled per-subject context map with targets, consumed, excluded_allergens, excluded_ingredients and required_dietary_tags. The provider uses these nutrition inputs only. It has no workout/weight/recovery data path. Source cards have unknown allergen/ingredient evidence, so corresponding restrictions exclude them.

## Storage and beta dependencies

The local repository is process-memory only, protected by an atomic lock for update/reset. Restart loses state and multiple workers cannot share it. The PreferenceRepository transaction/get/reset contract is the adapter boundary for durable, subject-scoped transactions. Production persistence must implement atomic feedback idempotency/model revision, retention/deletion, encrypted/access-controlled storage and an owner-scoped provider for real profile/catalogue records. Hosted Supabase and frontend were untouched.

The future frontend needs to display the returned portions/alternatives, acquire approved explicit consent, submit the exact response, handle stale/expired presentations, and expose reset/withdrawal. Random pairing across all eligible source foods is a local demonstration strategy. A controlled beta needs reviewed occasion-appropriate menus and source descriptions. Existing third-party experimental weights have no role in this component.

## Minimum controlled-beta protocol

Before genuine evaluation, approve a small 12-adult feasibility cohort, twenty explicit support presentations and twenty independent later evaluation pairs per participant. Review portion identity, context, storage, retention and consent. The beta operator must ensure evaluation pairs are distinct from support pairs and randomize presentation order. The API's random demonstrator does not itself enforce distinct-pair scheduling, so use the ML-10 reviewed schedule or a controlled beta provider before collection. Freeze each model and consent reference across later evaluation. Exclude these later responses from updates.

Predefine participant-macro pairwise accuracy >=0.65, improvement >=0.10 over the strongest random/deterministic baseline, log loss <=0.65 and reduction >=0.03, with positive lower paired participant-bootstrap confidence bounds. Use the ML-10 seed-23, 2,000-draw procedure, at least twelve directional participants and 120 directional evaluation responses. Report directional coverage and all nondirectional outcomes. The beta evaluation route supplies individual metrics; an approved aggregate report must consume these independent participant summaries without fitting a population model. Inadequate evidence remains inconclusive. No genuine beta performance is claimed.

Automated tests cover authenticated recommendations, actual synthetic ranking updates, identity-field rejection, cross-user feedback isolation, duplicate/stale/reset handling, consent gates, all outcomes, inference-failure fallback, frozen evaluation, disabled/shadow/beta modes and exclusion of an over-budget food. Prior experiment artifacts and test partitions remain preserved.

Executed focused suite: 22 passed, one existing FastAPI/Starlette HTTPX deprecation warning. Four API modules compile. Local factory startup verified disabled mode against the prepared source catalogue. Beta activation and participant collection were not executed.
