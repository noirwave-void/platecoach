# PlateCoach Repository Instructions

## Product and phase

PlateCoach is an ML-powered fitness and nutrition companion. Personalized, explainable next-action recommendations are central; logging and deterministic nutrition calculations support them. Read `docs/00-project-overview/PRODUCT_VISION.md` and `PRODUCT_SCOPE.md` for approved direction. Current SDLC phase: Part 01 planning and analysis; application implementation must wait for the approved Project Blueprint and owner approval.

## Source of truth

- Follow the latest owner-approved decisions in `docs/DECISION_LOG.md` and `docs/00-project-overview/PRODUCT_DIRECTION_INPUT.md`.
- Use `docs/PROJECT_MASTER_PLAN.md`, `docs/PROJECT_STATUS.md`, and `docs/ACTIVE_TASK.md` for current state and next actions.
- Use phase documents for detailed requirements and evidence. Distinguish verified repository facts, sourced research, owner decisions, and hypotheses. Never invent user evidence, dataset properties, or model metrics.
- Preserve existing application code, datasets, research assets, and untracked files unless an explicit task requires changing a specific path.

## Security and product boundaries

- Treat profile, nutrition, fitness, and recovery-related information as sensitive. Plan for least privilege, user isolation, privacy, consent, retention, and deletion.
- Do not expose secrets or service-role credentials in client code.
- Supabase is preferred but not selected until comparative feasibility and owner approval. Dataset choice is open. Frontend strategy (extend/refactor/rebuild) is reserved for G6.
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

- G1: product direction/capabilities are approved; MVP boundaries and priorities still need definition/review.
- Dataset and authentication/persistence provider recommendations require evidence and owner approval.
- G6: owner reviews the frontend and architecture alternatives before implementation approach is selected.
- Do not begin Part 02 development until Part 01 and the Project Blueprint receive owner approval.
