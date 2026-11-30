# M0 Threat Model

**Status:** Initial architecture-level threat model for authorized M0. It is not a penetration test, provider assessment or release approval. RG-01–RG-07 remain pending.

## Assets and trust boundaries

| Asset | Sensitivity | Authority / boundary |
|---|---|---|
| Access token and account identity | High | Supabase Auth issues token; FastAPI accepts only verified identity; browser token is never written to app logs |
| Profile and versioned goals | Sensitive personal data | Authenticated user-scoped service + database RLS |
| Meals, custom foods and nutrient context | Sensitive food/health-adjacent data | FastAPI authoritative validation/calculation for persisted values; user-scoped storage and RLS |
| Weight and workouts | Sensitive personal/fitness data | Separate authenticated application services; explicitly inaccessible to recommender role |
| Recommendation artifacts and licensed food records | Rights-sensitive | Offline rights-gated pipeline; model version pinned before serving |
| Local fixtures and environment configuration | Secret/synthetic data | Local only; no real user records or production credentials |

## Threats and planned controls

| Threat | M0 control / acceptance | Evidence status |
|---|---|---|
| Forged, expired or wrong-scope JWT | JWKS signature verification; exact configured issuer; audience authenticated; required expiry/subject/role; allow-listed asymmetric algorithm; legacy shared-secret tokens require Supabase Auth /user verification | Auth implementation scaffolded; cryptographic tests not executed because PyJWT is not installed |
| Client spoofs another account via user_id | Ignore/reject identity fields; subject is derived only from verified token; endpoint contract forbids unknown fields | Auth identity helper and request shape implemented; API integration tests not yet run |
| RLS identity leaks across pooled requests | Set only verified claims with parameterized set_config(..., true) inside explicit transaction; transaction exit rolls back/commits transaction-local setting | Unit test added; database pool integration test remains unexecuted |
| Recommender role gets escalation via owner, flags or role membership | Catalog audit rejects app-object ownership, superuser, BYPASSRLS, INHERIT, role flags, any role membership and schema CREATE | Executable SQL audit added; not run: local PostgreSQL/psql absent; runtime role/schema not present |
| Recommender reads workout/weight/recovery via table, view or RPC | No grants on protected relations; inspect readable view dependency closure; no application function/RPC execute except auth.uid(); denied direct queries for weight/workout relations | SQL checks added; not run. Existing untracked migration has no recommender role and has not been applied |
| Data enters ranking through request/model feature | Strict request DTO permits only local date, IANA zone, occasion and approved nutrition preference/portion controls; no weight, workout, recovery or user-id field | Endpoint scaffolded; automated API schema test pending dependency install |
| Debug logs or error body disclose sensitive data | No request-body/token logging; frontend maps only safe code/message/request_id; no raw upstream text rendered | API error client tests added; server logging not configured |
| Unreviewed nutrition/clinical behavior or misleading model result | No model/catalog fallback; recommendation route returns not-configured; deterministic formula and guardrail gates remain as specified | Implemented as disabled route; RG-01/RG-02/RG-03 still pending |
| Real-user data or service costs appear during local work | Placeholder environment only; synthetic/local use; no provider, migrations, deployment, or paid service | Verified task boundary; no external resource was created |

## Residual risks

- FastAPI/PyJWT/psycopg dependencies are declared but not installed/exercised in the existing virtual environment.
- Role audit SQL requires an isolated schema with the canonical role and tables; those prerequisites are absent and provider selection remains open.
- Catalog scans are defense-in-depth; review each future migration/object addition and rerun the audit. Runtime credentials must not be available to ordinary application routes.
- A successful local role audit will not satisfy privacy/legal, qualified-professional, provider, or release gates.
