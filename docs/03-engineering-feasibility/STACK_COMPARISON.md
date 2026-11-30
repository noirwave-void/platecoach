# Stack Alternatives and Comparison

**Reviewed:** 2026-11-20. Pricing, quotas, features and vendor terms change and must be rechecked before a provider decision.

## Evaluation criteria

Fit to existing source; relational nutrition/workout/history needs; Python model training and serving; authentication and per-user isolation; privacy/security; deployment friction; backup/recovery; operating burden; cost transparency; portability; and ability to grow without premature infrastructure.

## Candidate combinations

| Layer | A — Web client + Supabase + Python service | B — Web client + Python API + managed PostgreSQL | C — Web client + Firebase |
|---|---|---|---|
| Frontend | Existing React/Vite as candidate, subject to G6 | React/Vite candidate or alternative after G6 | React/Vite or another client after G6 |
| API/business rules | Supabase Data API/RPC for ordinary CRUD; Python API for recommendations and privileged workflows | FastAPI or Django REST API owns domain workflows and calls ML module/service | Firebase SDK + Cloud Functions/Cloud Run endpoints |
| Database | Managed PostgreSQL bundled with Supabase | Independent managed PostgreSQL (e.g. Neon/Render) | Firestore document database |
| Authentication/authorization | Supabase Auth + Postgres RLS | API-side session/JWT checks + chosen auth service | Firebase Authentication + Security Rules |
| Storage | Supabase Storage only if validated need exists | Object storage from selected host/provider | Firebase Storage |
| Background work | Start synchronous for simple tasks; optional Postgres-backed queue | Worker + managed queue/scheduler | Cloud Tasks/Functions or scheduled jobs |
| Model serving | Python-capable host for FastAPI inference; Edge Function may orchestrate only | Python API can initially serve model and domain routes | Python-capable Cloud Run/service; Functions for app glue |
| Hosting/observability | Static frontend host, managed Supabase, separate Python API; structured API logs + database/auth logs | Static client, API and managed PG; separate service/database telemetry | Firebase hosting/services and Google Cloud logs/metrics |

## Option A — Supabase-centered (preferred candidate for further validation)

**Strengths:** PostgreSQL, Auth, Storage, generated Data API and optional queue in one managed product; RLS can enforce ownership within the database. Current pricing lists Free at $0 with 500 MB DB, 1 GB storage, 5 GB egress and 50,000 MAU; free projects pause after one inactive week and do not include automatic backups. Pro currently starts at $25/month with included quotas and metered extras. Sources: [Supabase pricing](https://supabase.com/pricing), [RLS guide](https://supabase.com/docs/guides/database/postgres/row-level-security), [Queues](https://supabase.com/docs/guides/queues).

**Risks:** demands SQL/RLS skill; exposed schema, grants and policies need joint review; policy tests are essential; service-role/secret keys bypass RLS and must stay server-side; Auth/Data API/Storage create platform coupling. Hosted Edge Functions use Deno/TypeScript and currently list 256 MB memory and 2 seconds CPU time per request, making them a poor fit for heavier Python/scikit-learn packages. Use a Python service for the trained model boundary. Source: [Edge Function limits](https://supabase.com/docs/guides/functions/limits).

## Option B — Explicit Python API + independent managed PostgreSQL

**Strengths:** one Python service can own validation, authorization, recommendations and future jobs; direct access to Python ML packages; portable relational schema; explicit separation between client and domain rules. FastAPI offers a lightweight API; Django is a fuller framework with admin and integrated patterns.

**Risks:** auth/session design, access checks, migrations, connection pooling, secrets, backups, patching, workers, logs and health monitoring all become explicit team responsibilities. More control/portability costs more operational effort; it is not automatically cheaper at low traffic.

## Option C — Firebase-centric

**Strengths:** integrated client SDKs, Auth, Firestore, Storage and serverless functions. Current pricing lists no-cost Firestore Standard allowances including 1 GiB stored data, 50K document reads/day and 20K writes/day, after which pay-as-you-go applies. Source: [Firebase pricing](https://firebase.google.com/pricing).

**Risks:** reads/writes/egress are cost drivers; Security Rules and tests are a central security boundary; joins/history/reporting often need denormalized documents or server assembly; ML still needs a Python runtime such as a separate Cloud Run service. Viable with Firebase expertise, less naturally aligned to PlateCoach's connected relational records.

## Frontend alternatives (G6 remains open)

1. **Extend after a focused refactor:** preserves the current UI, calculator and meal logic; lower rewrite effort; must establish data/API boundaries, authenticated routing, typed contracts, date-aware records and loading/error states.
2. **Refactor substantially, then extend:** introduces typed/domain/data modules and explicit auth/data boundaries while retaining suitable components; more initial work, clearer security and test boundaries.
3. **Rebuild:** permits designing around validated journeys and a typed architecture; highest cost and risk of discarding working calculator/meal UI. Current evidence does not establish a need for full rewrite.

**Provisional assessment only:** focused refactor and reuse of verified calculations/components is the best starting hypothesis. It is not a G6 decision. Frontend code review and owner approval remain required.

## Recommendation and decision boundary

Carry A and B to the architecture decision gate; retain C as a credible alternative. A currently has the strongest fit-to-team-capacity hypothesis for relational user data plus Python ML, while B offers more explicit control at higher operations cost. Recheck regional availability, pricing, DPA, backups, restore, export and lock-in before a decision. This is not approval or final selection of a vendor, framework, database or deployment host.

