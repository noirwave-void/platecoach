# Authoritative Product-Owner Input — G1

**Received:** 2026-11-19  
**Status:** Product vision and all capability domains approved. This record preserves the owner's direction; detailed requirements, delivery priority, and architecture remain subject to their specified gates.

## Product vision and audience

PlateCoach is an intelligent, ML-powered fitness and nutrition companion for people committed to improving fitness who lack access to free, affordable, personalized guidance. It should help users understand nutrition needs, track meals and workouts, monitor progress, and receive intelligent suggestions about food and their next training or recovery action.

Central product question: “Given everything this user has eaten, their nutritional requirements, their recent training activity, recovery indicators, and fitness goals, what is their most suitable next action?” The differentiator is recommendation intelligence, not tracking alone. Primary audience is not restricted to beginners; user segments require research.

The intended users are real people. Design for security/privacy, persistence, maintainability, scalability, accurate nutrition calculations, explainability, good UX, and careful treatment of sensitive data. This is not authorization for public production deployment or real-user data collection.

## Approved functionality

The owner approved all functionality in the earlier approval checklist:

1. **Profile/goals:** registration, profile management, goals, dietary preferences/restrictions, baseline assessment.
2. **Nutrition:** calorie/macronutrient calculations, food database/custom foods, quantity-based meal logging, daily and historical tracking.
3. **Food recommendations:** remaining-calorie and macro awareness, personalized recipe ranking, alternatives and portions, explanations, feedback.
4. **Workout management:** workout/exercise logs, sets/reps/weights/duration, intensity/perceived exertion, history/progression.
5. **Recovery/training intelligence:** training-load estimation, fatigue/soreness, recovery status estimates, next-workout/rest suggestions.
6. **Integrated intelligence:** workout-aware food recommendations, nutrition-aware training insights, unified daily actions, adaptation.
7. **Progress:** body-weight, nutrition/calorie and workout analytics, personalized dashboard/summaries.
8. **ML infrastructure:** food recommender, features/evaluation, preference learning, cold-start/fallback logic, versioning/monitoring.

Approval covers product capabilities; their release sequencing, MVP boundary, detailed acceptance criteria, and safety requirements still need engineering and planning.

## ML and calculation boundary

Nutrition intelligence should consider goals, daily needs, intake, remaining calories/macros, preferences/restrictions, meal history, and feedback. Training/recovery intelligence should consider workout history, exercise choice, volume, duration, intensity, exertion, muscle groups, reported fatigue/soreness/recovery inputs, and goals. Do not use ML for straightforward deterministic calculations or claim direct physiological measurement without appropriate data.

## Dataset decision

The owner is free to use any suitable dataset. Food.com is not mandatory. Research alternatives for food/recipe and workout/recovery domains, nutrition/interactions/preferences coverage, quality/size, licensing/access, recommendation suitability, and meaningful combination. Preserve existing Food.com assets until assessment is complete. Never fabricate data or evaluation results. Dataset selection follows the problem definition.

## Persistence and frontend decisions

- Supabase is the preferred candidate for authentication, database, and persistence, not a final selection. Compare relevant alternatives across technical fit, auth/PostgreSQL capabilities, security/isolation, scalability, price, developer experience, operational complexity, and lock-in; final choice needs owner approval.
- Existing React/Vite frontend is assessment evidence only. Evaluate architecture, quality, reuse, debt, coverage, and fit; compare extend/refactor/rebuild. Recommendation and owner approval are reserved for G6.

## Approval status

- Product vision and all capability domains: **approved**.
- Dataset: **open**.
- Supabase: **preferred candidate; comparative feasibility and final approval pending**.
- Frontend architecture: **undecided until G6**.
- Public production deployment and real-user data collection: **not authorized**.
