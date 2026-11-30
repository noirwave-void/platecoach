# Preliminary Security and Privacy Requirements

**Status:** minimum requirements to trace into the blueprint; not a security audit or legal opinion.

## Data classification and minimization

Treat identity/contact details, body measurements, goals, meals/intake, custom foods, workouts, perceived exertion, sleep, fatigue, soreness, weight history and recommendations as sensitive personal or health-adjacent data. Document purposes and necessity for each field before collection. Do not collect diagnoses, precise GPS, photos, wearable streams or demographics unless a separately approved capability requires them. Separate account identifiers from model features when feasible.

## Identity and access

- Authentication must restore and revoke sessions safely; account recovery and email-verification policy must be defined.
- Enforce object ownership on every read/write/export/delete. Browser-supplied `user_id` is never authorization evidence; derive identity from a verified session.
- If Supabase is selected: enable RLS on every exposed user-owned table; scope policies to intended roles; review/revoke default grants and expose only required operations; index policy filters; test allow/deny for every operation and account isolation. Never put service-role/secret keys in the browser.
- If Firebase is selected: write explicit Security Rules and emulator tests for ownership, query boundaries and nested data.
- If API-owned access is selected: centralize authorization checks, validate object ownership at parent and child levels, use least-privileged DB credentials, and test cross-account denial.
- Use private storage buckets and time-limited signed URLs if file storage is later approved.

The current unverified SQL migration is not an approval artifact: it requires policy/grant review, explicit intended roles, child-parent ownership constraints, RLS integration tests, migration reproducibility, backup/restore and delete behavior verification before any use.

## Data lifecycle and user control

Before collection, specify consent/purpose, access and correction, account export, account deletion, backup deletion windows, retention and support access. Deletion must propagate to meals, custom foods, check-ins, workouts, recommendation history, feedback and user-linked training signals, subject only to documented lawful retention. Do not promise hard delete from backups before validating provider behavior. Keep separate, non-identifying model artifacts only where source license and consent permit; define handling of derived user features.

## Secrets, transport, and operations

- HTTPS everywhere; secrets managed in host secret stores and never committed, embedded in frontend bundles or returned to client.
- Use scoped keys, separate dev/staging/prod environments, rotate credentials, restrict privileged administrative access and log security-sensitive events.
- Validate requests server-side (types, ranges, ownership, timestamps, enum values); rate-limit authentication and recommendation endpoints; prevent mass assignment and injection; bound queries and uploads.
- Encrypt data in transit and verify at-rest encryption, backup encryption, data region and subprocessors as provider-selection criteria.
- Maintain dependency updates, vulnerability response, migration backups, incident contact/runbook, restore rehearsal, uptime/error monitoring and audit of privileged actions.
- Logs should include request IDs, outcome, latency and model version while excluding raw meal text, body measurements, tokens, secrets and full profile payloads.

## Recommendation safety and transparency

- Show calculation inputs/units and distinguish estimated targets from observed food data and model ranking.
- A deterministic nutrition calculator is never described as ML. Show source, serving basis, uncertainty/missing values and timestamp for nutrient records.
- Allergy and explicit restriction constraints are hard filters; unknown ingredient status is not declared safe. Provide correction/report paths and fallback if data cannot be verified.
- Explain recommendations with auditable reason codes, disclose non-personalized fallback and model limitations, allow dismissal/feedback, and avoid medical diagnosis or treatment advice.
- Recovery prompts use explicit self-reported inputs and conservative language. Escalation language and exclusion of acute symptoms/clinical scenarios must be reviewed by an appropriately qualified human before release.

## Open decisions

Applicable jurisdiction/legal review, age eligibility, consent language, data residency, retention periods, deletion SLA, support access, telemetry vendor, allowed use of logged data for training and data-subject workflow remain open. Product-owner and qualified privacy/legal review are dependencies before real-user collection; no participant contact or real-user collection is authorized by this assessment.

