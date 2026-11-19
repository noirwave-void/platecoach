# Agent Workflow

## Operating model

Codex and Cursor are sequentially assigned agents. There is one active owner of the working directory at a time. Do not routinely duplicate research, implementation, or cross-review. The project owner approves significant product and architecture decisions.

## Part 01 — Planning and analysis

**Codex is the sole primary agent.** Responsibilities include discovery, user and market research, feasibility, requirements, project planning, dataset research, system/database architecture planning, UI/UX specifications, documentation, traceability, and Project Blueprint preparation. Cursor does not participate in Part 01.

Complete Part 01 and obtain project-owner approval before Part 02 implementation begins. Do not assume that approval of product capabilities selects an MVP, dataset, provider, or frontend architecture.

## Part 02 — Development and delivery

**Cursor is the primary implementation agent.** Use it for environment/infrastructure setup, frontend/backend/database implementation, ML development, feature engineering, APIs, integration, testing, debugging, refactoring, deployment preparation, and maintenance. Cursor follows the approved Project Blueprint and repository instructions. Conserve its limited Agent allowance for implementation rather than duplicate planning or routine research.

## Codex development fallback

If Cursor's Agent allowance is unavailable or uneconomical, Codex may take over development. Before resuming, Codex reads root `AGENTS.md` and these documents:

- `docs/AGENT_WORKFLOW.md`
- `docs/PROJECT_MASTER_PLAN.md`
- `docs/PROJECT_STATUS.md`
- `docs/ACTIVE_TASK.md`
- `docs/ITERATION_LOG.md`
- `docs/USER_ACTIONS.md`
- `docs/DECISION_LOG.md`

Then inspect Git status/current branch, relevant source and tests, and the exact active task. Identify what is complete, incomplete, defective, or blocked, and resume at the next unfinished task. Do not restart completed work or replace an existing implementation without a documented reason. If a required file is missing, search for an equivalent, avoid inventing history, create it only if appropriate from verified evidence, and record its creation.

## Handoff protocol

Before a sequential transfer:

1. Stop the outgoing agent and save its work.
2. Inspect Git status and branch; preserve modified and untracked files. If Git status is unavailable, report the error and do not infer a clean tree.
3. Update `docs/ACTIVE_TASK.md` with exact state, touched files, commands/checks and outcomes, defects, dependencies, and next actions.
4. Update the iteration log without erasing history.
5. Activate the incoming agent only after the handoff state is clear.

Worktrees are for genuinely independent parallel work only. Do not use them by default.

## Documentation and owner reporting

Canonical current-state records are `docs/ACTIVE_TASK.md`, `docs/PROJECT_STATUS.md`, `docs/PROJECT_MASTER_PLAN.md`, and `docs/ITERATION_LOG.md`; decisions belong in `docs/DECISION_LOG.md`. Keep source evidence and hypotheses distinct. At iteration completion, report work, created/modified files, research and sources, decisions, unresolved questions, exact owner actions, project status, and the next iteration objective/tasks. Stop when the owner requests a gate or wait.
