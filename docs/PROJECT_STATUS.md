# PlateCoach Project Status

**As of:** 2026-11-20  
**Lifecycle:** Discovery and blueprint preparation  
**Phase / iteration:** Part 01 — Iteration 1B research plan complete; execution awaiting owner authorization  
**Branch:** `fresh-main`

## Approved product direction

The owner has approved the product vision and all capability domains recorded in `docs/00-project-overview/PRODUCT_VISION.md` and `PRODUCT_SCOPE.md`. PlateCoach is intended for real-world use, but this approval does not authorize public production deployment or collection of real-user data. ML recommendations are central to product value; deterministic calculations remain separate from ML predictions.

## Completed

- Iteration 0 repository and planning setup, with local source inventory documented in `docs/00-project-overview/REPOSITORY_ASSESSMENT.md`.
- Iteration 1A problem discovery using owner-provided product decisions and inspected repository evidence.
- Recorded the approved vision, product capability domains, dataset freedom, and pending Supabase/frontend decisions.
- Created the problem statement, product scope, discovery analysis, and hypothesis personas.
- Established shared Codex/Cursor operating instructions in `AGENTS.md`, `docs/AGENT_WORKFLOW.md`, and `docs/ACTIVE_TASK.md`.
- Completed the Iteration 1B research protocol for the three owner-specified hypotheses, including screening, interview/survey instruments, recruitment, execution, evidence capture, validation, and segment-selection criteria.

## Evidence limits

- No external market/competitor research or primary user interviews/surveys were conducted for Iteration 1A; claims about unmet needs and alternative-product shortcomings remain hypotheses.
- Repository inspection found a React/Vite frontend and older Food.com-related project history, but no current real dataset files, SRS, EDA notebook, recommender baseline, verified metrics, or user research. See repository assessment for details.
- Dataset choice, backend/provider choice, MVP release boundary, and frontend approach remain unselected where noted below.
- Git branch inspection returned `fresh-main`; Git status could not be verified because Git reported dubious ownership/worktree permission errors. The working tree must not be assumed clean.

## Open decisions and gates

- **G1 product direction/capabilities:** approved by owner on 2026-11-19. Initial MVP prioritization and boundaries still need review.
- **Dataset selection:** open; investigate food/recipe and workout/recovery data suitability, quality, licensing, accessibility, and recommendation fit before recommending.
- **Persistence/auth provider:** Supabase is preferred by the owner, pending comparative feasibility and explicit final approval.
- **Frontend approach:** undecided until G6; assess extend/refactor/rebuild objectively and request owner approval.
- **Public deployment and real-user data collection:** not authorized.

## Current project risks

- Problem severity, audience segments, willingness to use/pay, and shortcomings in current alternatives have not yet been validated with users or sourced market research.
- Recommendations across food, training, and recovery require careful data availability, safety boundaries, explainability, and evaluation design.
- Sensitive profile, nutrition, and fitness data require privacy/security requirements before implementation.
- Existing untracked artifacts and application/data files must be preserved during subsequent assessment.

## Next iteration

Owner reviews the Iteration 1B protocol and, if desired, explicitly authorizes research execution and any required ethics review. No participants have been contacted and no personal data has been collected. Do not select a primary target segment until evidence is analyzed.
