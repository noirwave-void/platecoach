# Cost and Operational Feasibility

**Public price snapshot:** 2026-11-20; USD, before tax where the provider says so. Prices/quotas change. No user, traffic, storage, uptime or region assumptions were supplied; totals beyond explicitly stated candidate-plan arithmetic would be speculative.

## Current candidate-plan anchors

| Service | Public plan evidence | Operational implication |
|---|---|---|
| Supabase | Free $0: 500 MB database, 1 GB storage, 5 GB egress, 50,000 MAU; projects pause after one inactive week, and automatic backups are not included. Pro starts at $25/month, with 8 GB disk, 100 GB file storage, 250 GB egress and daily backups for 7 days per current pricing page; overages/features may add cost. | Fine for controlled prototype/experimentation if pause/backups limitations are accepted. For real-user persistence, budget for paid backup/support level and test restores. [Pricing](https://supabase.com/pricing). |
| Vercel | Pricing page currently lists Hobby $0 and Pro $20/month with $20 included usage credit; service compute may be metered. Hobby is limited to personal/non-commercial use by current plan terms. | Hobby is not a valid assumption for commercial real-product operation. Pro is one candidate static/frontend hosting cost, before overages/tax. [Pricing](https://vercel.com/pricing), [Hobby terms](https://vercel.com/docs/plans/hobby). |
| Firebase | Current pricing page lists free daily Firestore quotas (Standard: 1 GiB stored, 50K reads/day, 20K writes/day, 20K deletes/day; auth quotas differ by method), then Google Cloud pay-as-you-go. | Cost depends on document shape/read patterns, egress, function invocations and SMS auth; model and actual traffic before budget. [Pricing](https://firebase.google.com/pricing). |
| Python API/model host | No host selected; compute memory/CPU, always-on vs scale-to-zero, region, outbound transfer and logs will drive price. | Must benchmark artifact size, inference latency, cold starts and memory on CPU before choosing deployment profile. |
| Email, monitoring, backups, domain | No vendors or retention requirements selected. | Include transactional email delivery, error monitoring, log retention, domain and backup/restore in budget. Free quotas are not reliability evidence. |

### Conditional illustrative floor (not a quote or selected design)

If PlateCoach chooses Supabase Pro ($25/month) and Vercel Pro ($20/month) for a commercially operated frontend, the arithmetic is **$45/month before taxes, usage overages, and Python API hosting**. This excludes email, monitoring, domain, data processing, backup upgrades and any support/compute needs. It is not a full-product cost estimate; an API host adds an unknown amount. Do not interpret free plans as production approval.

## Operations approach

- Start with one web client, one relational data/auth service, one small Python API/model runtime; avoid separate microservices until measured need.
- Keep model training offline and scheduled/manual with reproducible artifacts. Initial inference can be CPU-only if benchmarking confirms acceptable latency; no GPU requirement is evidenced.
- Avoid queues until a task needs retry/durable asynchronous execution. Supabase documents a Postgres-native queue option; a separate queue/worker adds operations.
- No image upload in first release unless a validated workflow justifies storage, moderation, malware scanning, signed URLs and retention.
- Define development/staging/production separation and backup/restore before real-user data. Select logging with sensitive-field redaction and short retention.
- Cost-monitor database size, egress, auth MAUs, API CPU/memory, build/runtime usage, email, storage, monitoring and backups monthly. Set spend alerts and a hard-stop/feature-disable plan.

## Unpriced dependencies and uncertainties

Exact monthly cost cannot be credibly estimated without target countries/data regions, auth email/SMS mix, expected active users, writes/reads per user, recipe corpus size, inference requests and latency, retention, backup objective, availability target, and host choice. Confirm provider tax, currency conversion, payment restrictions, privacy terms, data location and plan terms at selection. No public deployment or real-user collection is authorized now.

