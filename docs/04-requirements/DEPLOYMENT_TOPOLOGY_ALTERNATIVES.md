# Deployment Topology Alternatives

**Status:** Technology/provider neutral alternatives for G6; no infrastructure is selected or provisioned.

## A — Managed database/auth plus separate Python inference API

```text
Browser -> static web host
Browser -> identity provider + user-scoped data API/RLS -> managed PostgreSQL
Browser/server -> Python recommendation API -> licensed candidate store + model artifact
Offline training pipeline -> versioned artifact/manifest store -> recommendation API
Logs/alerts and encrypted backups on selected providers
```

Small operational footprint for auth/CRUD; separate Python compute supports classical ML. Risks: multiple vendor boundaries, RLS complexity, cross-provider secrets/regions/latency, model/data egress and lock-in. Suitable candidate for low-cost staged growth if provider controls and restore are satisfactory.

## B — Python-owned modular API plus managed PostgreSQL

```text
Browser -> static web host -> Python API (auth verification, domain, deterministic logic, recommender)
Python API/worker -> managed PostgreSQL + private object/artifact storage
Offline training pipeline -> artifact registry -> Python API
```

Explicit backend boundary and Python integration; more development and operations responsibility for authentication, authorization, pooling, migrations, patching, backup, rate limiting, monitoring and background processing. Easier to move providers if interfaces are kept portable.

## C — Firebase-managed client/data/functions plus Python ML service

```text
Browser -> static/Firebase Hosting + Firebase Auth/Firestore rules
Trusted function/service -> Firestore and Python inference API
Offline pipeline -> artifact storage -> Python service
```

Integrated SDK/auth and rapid client operations; document modeling, cross-record analytics, rule tests and usage-based cost require careful design. Python ML remains a separate runtime. Appropriate only if owner/team skills and relational reporting needs support this model.

## Common deployment requirements

- Separate local/dev/staging and production resources, credentials, data and model versions.
- CI verifies lint/type/schema/unit/API/security tests, build, migrations and artifact integrity; protected promotion requires owner approval.
- HTTPS, secret manager, least-privilege roles, restricted admin access, database backup/restore, encrypted artifacts, dependency/security patch process and spend alerts.
- Training is offline; inference is authenticated and bounded. Add a durable queue only if jobs require asynchronous retries. Do not deploy user datasets in frontend bundles or repositories.
- Start with single region after user geography/data residency review; availability/latency/region are unresolved. No public deployment until separately authorized.

## Decision inputs required

G6 compares provider terms and data region, account isolation tests, backup/restore objectives, allowed spend, Python serving limits, model artifact size/latency, existing frontend disposition, CI/deployment root/build behavior, export/exit strategy and operational capacity. See `docs/03-engineering-feasibility/STACK_COMPARISON.md` for current public source evidence.

