# PlateCoach — System Architecture Proposal

**Architecture gate:** G6 System Architecture owner-approved 2026-11-20 as the agreed technical direction, including security, calculation ownership, ML acceptance and TypeScript clarifications. The owner separately authorized M0 on 2026-11-20; only M0 is in progress. No infrastructure has been created.

## Architecture recommendation

Use a modular React/Vite web client (TypeScript incrementally for new/refactored contracts and services), Supabase Auth and Supabase PostgreSQL as the central identity and application-data platform, with tested row-level security for user-owned relational records. Use Supabase Storage only for permitted food images/assets where needed, and FastAPI application services for authoritative goal/meal calculations and nutrition recommendation. FastAPI verifies Supabase JWTs before acting as a narrowly scoped RLS identity broker for recommendation reads. Keep model training offline and reproducible. Use local-only development while the initial spend limit is ₹0; do not put real-user data on free tiers or claim production reliability from free-tier quotas.

This hybrid is recommended because the product needs relational histories, date-aware records, ownership enforcement and Python ML. Supabase Auth/Postgres/RLS is the approved central account-data foundation; Python services own authoritative arithmetic and recommender code. No separate application database or duplicate persisted application dataset is introduced without a documented, justified architecture reason. Simple profile/weight/workout CRUD can use the Supabase Data API with user JWT and RLS. Goal and meal mutations use FastAPI so persisted calculations and nutrient snapshots are server-authoritative. For recommendation reads, FastAPI verifies the user JWT, derives subject from `sub` and opens a transaction with a dedicated non-BYPASSRLS role whose verified identity context is enforced by RLS. The role can read only `security_invoker` nutrition context surfaces and has no workout, weight or recovery grants. This depends on threat-tested role/pool configuration and provider due diligence under RG-07.

## Context and components

```mermaid
flowchart LR
  U[Adult user, 18+] --> WEB[React + Vite web client]
  WEB --> AUTH[Supabase Auth]
  WEB -->|User JWT; RLS scoped CRUD| DBAPI[Supabase Data API / invoker RPC]
  DBAPI --> PG[(Supabase PostgreSQL: profiles, goals, meals, weight, workouts, food catalogue and provenance)]
  PG -->|asset metadata / provenance| STORAGE[Supabase Storage: permitted assets only, when needed]
  WEB -->|User JWT + minimal request| RECO[FastAPI APIs]
  RECO -->|verify JWT; derive sub; limited DB role + RLS| NCTX[(security-invoker nutrition context views)]
  NCTX --> PG
  RECO -->|scoped read; no second catalogue store| CATALOG[Rights-cleared catalogue in Supabase PostgreSQL]
  RECO --> FILTER[Deterministic eligibility, restrictions, budget]
  FILTER --> MODEL[Immutable trained model version]
  MODEL --> RECO
  RECO --> WEB
  USERDATA[Separate workout CRUD/history service] --> PG
  USERDATA -. recommender role has no grants, route, query, join, feature or payload .-> RECO
  SRC[Approved food-data source] --> CATPIPE[Versioned catalogue ingestion, validation, quarantine and reviewed promotion]
  CATPIPE -->|idempotent reviewed load| PG
  RAW[Rights-cleared external training data] --> INGEST[Offline ML ingestion and validation]
  INGEST --> TRAIN[Offline feature, split, baseline, train and evaluate]
  TRAIN --> REG[Model manifest, metrics and immutable artifact]
  REG --> MODEL
```

## Trust boundaries and data flows

1. **Browser:** handles presentation and input; contains only public client configuration. It must not contain database owner, service-role, signing or model-registry secrets. The browser does not own `user_id` or authorize access from a client-supplied owner field.
2. **Identity:** Supabase Auth issues a user JWT. FastAPI verifies signature (JWKS for asymmetric keys; Auth `/user` validation if legacy HS256 remains), issuer, audience, expiry and subject. It derives user ID only from verified `sub`; client-supplied `user_id` is ignored/rejected.
3. **Application records:** profile/weight/workout CRUD uses user JWT + grants/RLS through the Supabase Data API. Goal and meal writes go through the authoritative FastAPI domain service, which validates/calculates and calls constrained `SECURITY INVOKER` RPCs through Data API with that user's JWT; PostgreSQL enforces RLS and persists canonical snapshots atomically. Its separate recommendation-read role is non-BYPASSRLS, non-owner and nutrition-only; verified subject is applied transaction-locally so RLS limits rows. Workout schema/table grants are absent from this role.
4. **Recommendations:** the API accepts date, occasion, optional user preference controls and user-visible constraints; it obtains target and meal context itself from an allow-listed nutrition view. It filters candidates deterministically, then calls the pinned trained ranker. It returns result, nutrition basis/provenance, portion, concise reason codes, model version and fallback/no-result state. The browser cannot submit workout/recovery features or override hard filters.
5. **Training:** external data is staged with source, license/use-rights record and checksums; the offline pipeline emits a non-personal manifest and immutable model artifact. No Release 1 PlateCoach first-party events or personal records enter shared/general-model training/fine-tuning. Training/recovery tables never feed this pipeline.
6. **User export/deletion:** user-requested export includes applicable profile, goals, meals, custom foods/preferences, weight, workout and other personal records. Deletion uses an idempotent lifecycle process, tombstones/cancellation for queued work, stale-reimport prevention and verified provider backup expiry statements. Model lineage is separated from identity.

## System qualities and boundaries

- Nutrition calculation and hard filters are deterministic services; ML only ranks eligible candidates. No model estimates basic calories/macros or bypasses constraints.
- Workout/recovery information is excluded from first-release recommendation database access, endpoint schema, feature engineering, training, inference and ranking. Recovery check-in collection is deferred.
- Timed events store a UTC instant, IANA event-zone identifier, resolved UTC offset and the entered local date/time when applicable. Meal/day aggregation uses the saved local date and never silently rebuckets history after a profile timezone change. Date-only facts remain date-only. Historical target comparisons use effective/versioned target records.
- The product requires 18+ eligibility. The self-attestation mechanism remains subject to RG-06.
- India is the initial market. Use metric units by default and record actual rights-cleared catalogue/localization coverage; do not promise exhaustive Indian-language, cuisine or food coverage.
- No production region, host, availability target, retention period, backup objective or security certification is claimed. RG-01–RG-07 remain mandatory and pending.
- The authoritative deterministic Python domain package computes targets/macros, nutrient scaling, saved meal snapshots and daily totals. PostgreSQL is the durable source for nutrient provenance, target versions, meals, weights and workouts. Browser computations are previews only; centralized typed client service modules call server APIs.

## Alternatives and decision status

The proposal compares (A) Supabase + FastAPI, (B) API-owned FastAPI + independent managed PostgreSQL/auth, and (C) Firebase Auth/Firestore plus Python service. A is recommended for owner review; B is the portability/control fallback; C is credible but less aligned to relational user histories. Full evaluation is in `ARCHITECTURE_DECISION_RECORDS.md` and `FINAL_TECH_STACK.md`.

## Cost boundary

At ₹0, the safe working architecture is local React/Vite + local PostgreSQL/Supabase CLI + local FastAPI + synthetic fixtures and properly licensed external data. A provider's free plan is suitable only for isolated evaluation when its quotas/terms permit it, not a promise of durable real-user service. Supabase Free can pause after inactivity and lacks automatic backups; Vercel Hobby is personal/non-commercial only; Render calls free services unsuitable for production. Commercial operation, regional service, reliable backup/restore, email, observability and provider support may require paid services. No subscription or service is authorized.

## Evidence and links (checked 2026-11-20)

- Supabase [pricing](https://supabase.com/pricing), [free-project pausing](https://supabase.com/docs/guides/platform/free-project-pausing), [RLS and grants](https://supabase.com/docs/guides/database/postgres/row-level-security), [Auth sessions](https://supabase.com/docs/guides/auth/sessions).
- [FastAPI type-driven validation and OpenAPI docs](https://fastapi.tiangolo.com/python-types/), [React component model](https://react.dev/learn/describing-the-ui), [Vite production build](https://vite.dev/guide/build.html).
- Google [Firebase plans](https://firebase.google.com/docs/projects/billing/firebase-pricing-plans) and [Firestore pricing](https://firebase.google.com/docs/firestore/pricing); [Cloud Run pricing/free tier](https://cloud.google.com/run/pricing).
- [Neon plans and current free quotas](https://neon.com/blog/making-pricing-more-predictable), [Render free-service limits](https://render.com/docs/free), [Vercel pricing and plan use](https://vercel.com/pricing).
- [scikit-learn model persistence/security considerations](https://scikit-learn.org/stable/model_persistence), [MLflow model registry/versioning](https://mlflow.org/docs/latest/ml/model-registry/).
- Supabase [JWT signing keys](https://supabase.com/docs/guides/auth/signing-keys), [JWT verification](https://supabase.com/docs/guides/auth/jwts), [Postgres roles](https://supabase.com/docs/guides/database/postgres/roles) and [security-invoker views](https://supabase.com/docs/guides/database/views).

These are provider/product documentation and pricing snapshots, not contract, data-region, privacy/legal or professional approval. See `RELEASE_GATE_REGISTER.md`.

