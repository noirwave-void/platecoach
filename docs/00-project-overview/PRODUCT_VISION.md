# PlateCoach Product Vision

**Status:** Approved product vision, 2026-11-19.

## Vision

PlateCoach is an intelligent, ML-powered fitness and nutrition companion for people who want to commit to improving their fitness but lack access to free, affordable, and personalized guidance. It helps people understand nutritional needs, track meals and workouts, monitor progress, and choose suitable next steps for eating, training, or recovery.

The product's central question is: **Given this user's food intake, nutritional requirements, recent training, reported recovery indicators, and goals, what is the most suitable next action?**

PlateCoach's intended differentiator is integrated, personalized, explainable recommendation support—not logging alone.

## Audience

The primary audience is people seeking fitness improvement who cannot afford or access continuous personalized guidance from trainers or nutrition professionals. The audience is not restricted to beginners. Candidate segments and their distinct needs remain to be researched and validated.

## Product intent and guardrails

- Design toward credible real-world use, including security, privacy, persistence, maintainability, scalability, accurate deterministic calculations, explainable recommendations, and usable workflows.
- An initial MVP is acceptable, but its boundary and release priority require planning.
- Product approval does not authorize public production deployment or collection of real-user data.
- Keep deterministic calculations separate from model predictions. Do not claim direct measurement of physiological recovery or strain without suitable data.
- Treat nutrition and exercise guidance responsibly, with appropriate limits and escalation language to be defined during requirements work.

## Intelligence direction

Two primary intelligence domains are approved: (1) nutrition recommendations using goals, calorie/macro budgets, food preferences/restrictions, meal history, and feedback; and (2) training/recovery suggestions using workout history, volume, duration, intensity, exertion, muscle groups, and reported fatigue/soreness/recovery inputs. Integrated daily action recommendations and adaptation are approved capabilities. This states product intent, not a selected model, dataset, or validated performance claim.

## Decision boundaries

- Dataset choice is open. Food.com is a candidate asset, not a mandatory foundation; preserve its existing research/artifacts until assessed. Do not fabricate training data or metrics.
- G6 owner-approved architecture uses Supabase PostgreSQL/Auth/RLS as the central data platform, Supabase Storage only for permitted assets when needed, and FastAPI for authoritative nutrition calculations and recommendations. Project provisioning, region/terms and production use remain gated; no second application data store is planned without an approved justification.
- The existing React/Vite frontend was assessment evidence for G6. G6 approved a focused refactor with incremental TypeScript for new/refactored modules; preserve current functionality. Implementation remains milestone-gated.
- Public deployment and real-user data collection are not approved.
