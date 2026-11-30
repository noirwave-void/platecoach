# Iteration 3 — Findings and Owner Gate

**Date:** 2026-11-20  
**Status:** Feasibility pack prepared for owner review; no implementation or final selections.

## Main findings

1. The repository's React/Vite app supports goal calculation and session-local meal logging, but no authentication, server persistence, recommendation, ML pipeline, workout entry, recovery check-in or weight-history workflow is evidenced. The default verified-food catalog is deliberately empty.
2. The untracked-looking Supabase migration is not evidence of a live database. Its RLS/grant contract and parent-child ownership need policy tests and schema review before any use.
3. The preferred architecture candidate is a managed relational/auth option (Supabase is the leading candidate) plus a Python inference API; a Python-owned API with independent PostgreSQL offers control/portability; Firebase remains an alternative with relational modeling trade-offs. None is selected.
4. FoodData Central contributes nutrient references but no preference labels. Food.com may support historical interaction experiments, but current local files are absent and Kaggle lists the license as unspecified. Open Food Facts has ODbL/share-alike obligations; RecipeNLG rights need review; UCSD FitRec is expressly academic-use-only. No dataset is selected.
5. The first coherent usable release could pair user-specific persisted nutrition/training workflows with one actual trained/evaluated food recommender, but that ML claim depends on cleared rights, measured data coverage, reproducible temporal evaluation and safety/constraint checks. Recovery ML is not justified without longitudinal, consented outcomes; early recovery suggestions should be bounded and self-report based.
6. At current public prices, a conditional Supabase Pro + Vercel Pro baseline totals $45/month before taxes/overages and excludes a Python service. No credible total estimate exists without traffic, region, backup and inference requirements. Vercel Hobby terms limit the plan to personal/non-commercial use.

## Companion documents

- `TECHNICAL_ASSESSMENT.md` — repository, frontend, debt, missing functionality, environment and feasibility.
- `STACK_COMPARISON.md` — frontend, API, database/auth, storage, jobs, model hosting, deployment, logging and trade-offs.
- `DATA_ML_FEASIBILITY.md` — recommendation formulation, candidate sources/licenses, provenance, evaluation and recovery feasibility.
- `ARCHITECTURE_AND_API_PROPOSAL.md` — architecture alternatives, journeys, conceptual data entities and API boundaries.
- `SECURITY_PRIVACY_REQUIREMENTS.md` — initial security, user rights, lifecycle and recommendation safeguards.
- `MVP_SCOPE.md` — proposed smallest coherent release, exclusions and ML release gate.
- `COST_AND_OPERATIONS.md` — sourced price snapshot, conditional floor and unknown cost drivers.
- `ENGINEERING_ROADMAP.md` — dependency-aware implementation sequencing and future workstreams.
- `ARCHITECTURE_DECISION_PROPOSALS.md` — decisions presented for owner review, not approved.

## Limitations

No local data files were present, so no dataset profiling, license file audit, model execution, baseline reproduction or cost benchmark was performed. Git status remains unavailable due dubious ownership. No live Supabase/Firebase/Vercel environment was inspected; no tests/builds were run for this documentation-only feasibility task. Public vendor pricing/limits are an access-date snapshot. No users were contacted or data collected.

## Owner gate

Review the proposed MVP and architecture candidates, then tell Codex whether to proceed to Iteration 4 requirements and Project Blueprint drafting. Resolve primary research authorization separately. Before any implementation, explicitly approve frontend approach at G6 and approve provider/dataset decisions after their required follow-up evidence. Confirm available budget, development deadline, target regions, expected age eligibility, and whether the requirement for an actual trained recommendation model is a first-release gate (this pack assumes it is).

