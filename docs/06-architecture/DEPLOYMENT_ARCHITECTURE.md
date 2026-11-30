# PlateCoach — Deployment Architecture Proposal

**Status:** Local ₹0 development architecture recommended; no cloud host selected, project created or deployment authorized. Provider-specific production design remains subject to RG-07 and separate owner approval.

## Environments

| Environment | Components | Data allowed | Gate |
|---|---|---|---|
| Local development | React/Vite, local PostgreSQL/Supabase CLI, local FastAPI, local data/model artifacts, test mail sink | Synthetic fixtures and external dataset only where rights-cleared | ₹0; no user accounts/data |
| CI/test | disposable PostgreSQL, API/frontend test runners, seeded synthetic fixtures, static and dependency checks | synthetic only; external dataset test fixtures must be rights-cleared/minimized | Secrets scoped to CI; no production DB access |
| Hosted preview (future optional) | static preview + isolated non-production API/DB | synthetic only; distinct credentials/project | Requires implementation approval and provider/terms review; never assume production-safe free tier |
| Production/pilot (future) | static client, auth/data service, FastAPI model service, relational DB, backup/restore, redacted monitoring, lifecycle worker as required | only after applicable RG-01–RG-07 and separate explicit owner authorization | Currently blocked; budget/service provisioning not approved |

## Recommended topology after explicit authorization

```mermaid
flowchart TB
  Browser --> CDN[Static client delivery]
  Browser --> Auth[Identity/Auth]
  Browser --> DBAPI[Authenticated data API + RLS]
  DBAPI --> PG[(PostgreSQL, matched region)]
  Browser --> API[FastAPI recommendation API, matched region]
  API --> PG
  API --> OBJ[Model artifact storage, immutable release versions]
  TRAIN[Offline training job] --> OBJ
  TRAIN --> META[(Non-personal model/data manifest)]
  PG --> BAK[Encrypted backups + tested restore]
  API --> OBS[Redacted logs/metrics/alerts]
  PG --> OBS
```

The picture is a logical candidate, not a provider decision. Recommend a Supabase project for Auth/Postgres and a separate Python API (Cloud Run is one candidate) only if region, terms, privacy, network path, key handling, backup/export/delete, cost caps and required observability are verified. The static host must allow the intended commercial use and keep secrets out of public build variables. Align database/API regions after RG-07; India-first does not automatically imply a particular region/data-residency claim.

## Deployment controls

- Separate dev/staging/prod identities, projects, keys, database and model promotion. Staging has synthetic records only.
- Reproducible build from lockfiles; CI runs checks, tests, migrations against disposable DB and RLS suite before any deploy.
- Migrations are reviewed/applied in sequence; schema and RLS/grants move together. Pre-deploy backup/restore path must be verified before production schema changes.
- Secrets are runtime managed, rotated and access-controlled; never commit `.env`, model signing keys, service-role/secret keys or database credentials. FastAPI's recommendation-reader DB credential is distinct from Supabase `service_role`, has only nutrition-context grants and RLS, and is never exposed to browser/build config. Public frontend configuration contains only publishable key and URL.
- HTTPS/TLS, secure cookie/session strategy, CSRF protections if cookie-based, CORS allowlist, rate limits and abuse controls are selected/tested before release.
- Artifact rollout is version-pinned; health checks, smoke checks and automatic/manual rollback are defined. Never promote an unreviewed candidate model.
- Account export/delete is observable and idempotent; backup expiry and recovery statements reflect the provider's actual contract.
- Operational logs redact personal fields and tokens. Minimal product analytics stays off by default; event collection awaits purpose/consent review.

## Provider-cost snapshot checked 2026-11-20

- Supabase Free: currently $0 with capped DB/egress/storage, may pause after one week inactivity, no automatic backups. Pro currently lists $25/month with daily backups/7-day retention; usage, tax and add-ons can raise cost.
- Firebase Spark: free quotas for some products; exceeding quota can stop that product until reset; Cloud Functions/paid Google Cloud products require Blaze/billing.
- Neon Free: official provider currently advertises up to 100 projects, 100 CU-hours/project/month, 1 GB/project (aggregate cap) and 5 GB transfer/project. It is DB-only and not a backup/identity/pilot architecture by itself.
- Cloud Run: current free allowances cover specific request/compute quantities and are aggregated by billing account; service usage beyond allowance, network transfer and region can incur charges. Not a guaranteed ₹0 invoice.
- Render free services spin down after inactivity; provider calls free service types testing/prototyping and says not to use them for production.
- Vercel Hobby is $0 but limited to personal/non-commercial use. Vercel Pro lists $20/month; the static frontend alone does not include the Python API/database.

Official sources: [Supabase pricing](https://supabase.com/pricing), [Supabase free pausing](https://supabase.com/docs/guides/platform/free-project-pausing), [Firebase billing plans](https://firebase.google.com/docs/projects/billing/firebase-pricing-plans), [Neon pricing update](https://neon.com/blog/making-pricing-more-predictable), [Cloud Run pricing](https://cloud.google.com/run/pricing), [Render free limits](https://render.com/docs/free), [Vercel pricing/terms](https://vercel.com/pricing) and [Hobby terms](https://vercel.com/legal/terms). Checked 2026-11-20. Provider capabilities, prices and relevant country/region terms require rechecking.

## ₹0 feasibility conclusion

Local work with synthetic data is feasible at ₹0. A trustworthy commercially operated service is not established as feasible at ₹0: free-tier pause/quota behavior, backup and restore, regional selection, email delivery, monitoring, commercial terms and the external Python service can exceed free allowances or violate requirements. Do not weaken security, privacy, backup or release gates to hold a zero cloud bill. Stop and request a costed owner decision if production requirements cannot be met within approved spending.
