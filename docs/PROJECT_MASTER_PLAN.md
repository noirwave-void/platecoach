# PlateCoach Project Master Plan

## Product direction

PlateCoach is an intelligent, ML-powered fitness and nutrition companion for people seeking fitness improvement without affordable access to personalized guidance. It connects nutrition needs and intake, meals, training, reported recovery indicators, and goals to provide explainable next-action recommendations. The approved capability set is recorded in `docs/00-project-overview/PRODUCT_SCOPE.md`; approval does not yet set the MVP boundary or release order.

## Status and source of truth

- **Lifecycle:** Discovery and blueprint preparation.
- **Current phase:** Part 01 — planning and analysis.
- **Current iteration:** Iteration 1B research plan complete; execution awaits explicit owner authorization.
- **Repository:** `C:\Users\sinha\OneDrive\Desktop\_Hub\PROJECTS\platecoach`.
- **Branch:** `fresh-main`.
- **Frontend:** React/Vite is existing assessment evidence; no keep/rebuild decision before G6.
- **Persistence:** Supabase preferred by owner, pending comparative feasibility and explicit approval.
- **Data:** Dataset open; no dataset selected.
- **Agent ownership:** Codex owns Part 01. Cursor's primary implementation role begins in Part 02 after Project Blueprint approval. See `docs/AGENT_WORKFLOW.md`.

## Workstreams and gates

| Workstream | Status | Exit evidence / gate |
|---|---|---|
| Part 01 — Problem discovery and product definition | In progress | Validated problem/segments, product scope, success measures; owner review at G1 |
| Part 02 — User and market research | Not started | Sourced landscape and primary research, limitations, findings |
| Part 03 — Technical/data feasibility | Not started | Dataset alternatives, provider comparison, privacy/security/cost risks and recommendations; owner decisions for provider/dataset |
| Part 04 — Requirements engineering | Not started | Prioritized requirements, stories, acceptance/safety/privacy criteria |
| Part 05 — Project planning | Not started | Approved MVP, sequencing, estimates, risks and delivery plan |
| Part 06 — Architecture and technical design | Not started | Alternatives including frontend extend/refactor/rebuild, architecture blueprint; owner approval at G6 |
| Part 07 — UX and visual design | Not started | Validated flows/prototypes and usability criteria |
| Later parts — Build, test, integration, deployment, maintenance | Not started | Follow approved blueprint; deployment/data collection require separate authorization |

## Principles and constraints

- ML is a central product capability, with nutrition recommendation and training/recovery intelligence as primary domains. Keep deterministic calculations separate from predictions; do not claim direct physiological measurement without suitable evidence.
- Dataset selection follows the problem definition. Food.com is optional; preserve existing datasets/research as candidate assets. Never fabricate training data or scores.
- Supabase is a candidate, not irrevocable architecture. Compare security/isolation, capability, cost, scale, operations, developer experience, and lock-in.
- Treat profile, nutrition, health-adjacent, and fitness data as sensitive. Define privacy, consent, retention, access, and deletion requirements.
- No public production deployment or real-user data collection is authorized.
- Preserve existing application files, datasets, and research artifacts during assessment.

## Next objective

**Owner review/authorization:** Review `docs/01-ideation/USER_RESEARCH_PLAN.md`. If approving execution, explicitly authorize recruitment/contact, survey/interviews, channels, consent/recording, data storage/retention, and incentives; resolve any university/course ethics review first. Until then, no research execution occurs. Dataset selection, architecture finalization, and application implementation remain out of scope.
