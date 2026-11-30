# PlateCoach Repository Instructions

## Product and phase

PlateCoach is an ML-powered fitness and nutrition companion. Personalized, explainable next-action recommendations are central; logging and deterministic nutrition calculations support them. Read `docs/00-project-overview/PRODUCT_VISION.md` and `PRODUCT_SCOPE.md` for approved direction. G4, G5, the Project Blueprint and G6 System Architecture are owner-approved. The owner separately authorized Part 02/M0 on 2026-11-20. On 2026-11-22, the owner also explicitly authorized advancing the named dataset, schema, ingestion, nutrition-ML, and API/UI integration workstreams despite incomplete M0 verification; this changes execution order only and does not redefine milestones or waive release gates. M0 remains incomplete, and R-45 remains a production blocker. Do not provision hosted providers, spend, deploy or collect real-user data without the relevant separate authorization and downstream gates.

## Source of truth

- Follow the latest owner-approved decisions in `docs/DECISION_LOG.md` and `docs/00-project-overview/PRODUCT_DIRECTION_INPUT.md`.
- Use `docs/PROJECT_MASTER_PLAN.md`, `docs/PROJECT_STATUS.md`, and `docs/ACTIVE_TASK.md` for current state and next actions.
- Use phase documents for detailed requirements and evidence. Distinguish verified repository facts, sourced research, owner decisions, and hypotheses. Never invent user evidence, dataset properties, or model metrics.
- Preserve existing application code, datasets, research assets, and untracked files unless an explicit task requires changing a specific path.

## Security and product boundaries

- Treat profile, nutrition, fitness, and recovery-related information as sensitive. Plan for least privilege, user isolation, privacy, consent, retention, and deletion.
- Do not expose secrets or service-role credentials in client code.
- The G6-approved technical direction recommends Supabase Auth/PostgreSQL/RLS and FastAPI; provider/region selection still requires RG-07 due diligence. Dataset/algorithm remain open pending rights/label audit. Frontend direction is a focused React/Vite refactor with incremental TypeScript. Before M0 implementation, verify the recommender runtime role is not an application-table owner, superuser, `BYPASSRLS`, or member of privileged roles and cannot access workout/recovery data through privileged database objects.
- Product direction does not authorize public production deployment or real-user data collection.
- Keep deterministic calculations separate from model predictions; do not claim direct physiological recovery measurement without suitable data.

## Git and workspace safety

- Before any change, inspect the current branch and Git status. Preserve all staged, modified, and untracked work.
- Never use destructive cleanup, reset, force push, or overwrite user data to make a task easier. Do not move or replace datasets without explicit scope.
- Only one agent may actively modify the working directory. Use the sequential handoff rules in `docs/AGENT_WORKFLOW.md`.
- If Git status cannot be read, record the exact error and do not assume the tree is clean.

## Testing and reporting

- Follow task-specific acceptance criteria. Run relevant tests/builds when authorized and practical; report actual commands and results. Never claim an unrun check passed.
- At the end of each iteration, update `docs/ACTIVE_TASK.md`, `docs/ITERATION_LOG.md`, project status, and changelog as relevant.
- Provide the iteration completion report defined in `docs/AGENT_WORKFLOW.md`, including evidence limits, files, unresolved decisions, owner actions, status, and the exact next objective.

## Approval gates

- G1 product direction/capabilities and G4/G5/Project Blueprint are owner-approved as recorded in the current decision log.
- G6 architecture is owner-approved as the agreed technical direction; no provider/region or dataset is selected by this approval.
- M0 was separately authorized on 2026-11-20; do not continue to M1 without new approval. Provider provisioning/spend, public deployment, real-user collection and downstream RG-01–RG-07 remain separately gated.



## Owner reprioritization — 2026-11-22

The owner explicitly authorized advancing the product workstreams listed in the current request despite incomplete M0 environment verification: source audit/selection, Supabase schema/migrations, real data ingestion/validation, legitimate nutrition-recommender training/evaluation, and FastAPI/React integration. This is an execution-sequence override for these workstreams only; it does not redefine M0–M5, change approved product requirements, declare any milestone complete, or waive RG-01–RG-07. M0 remains incomplete. R-45 and outstanding runtime security checks remain tracked blockers before production. No hosted Supabase provisioning, paid service, deployment, production migration or real-user collection occurred.

