# PlateCoach Product Scope

**Status:** Capability domains approved by owner on 2026-11-19. Release priority, MVP boundary, and acceptance criteria remain open for requirements and planning.

## Approved capability domains

### A. User profile and goals
- Registration and profile management.
- Fitness goal configuration.
- Dietary preferences and restrictions.
- Fitness baseline assessment.

### B. Nutrition management
- Calorie and macronutrient calculation.
- Food database and custom food creation.
- Meal logging with quantities.
- Daily and historical nutrition tracking.

### C. ML food recommendation engine
- Remaining-calorie-based recommendations.
- Macro-aware recommendations.
- Personalized recipe ranking.
- Meal alternatives and portion suggestions.
- Recommendation explanations and user feedback.

### D. Workout management
- Workout and exercise logging.
- Sets, repetitions, weights, and duration.
- Workout intensity and perceived exertion.
- Workout history and performance progression.

### E. Recovery and training intelligence
- Training-load estimation.
- Fatigue and soreness tracking.
- Recovery-status estimation from appropriate available inputs.
- Next-workout and rest suggestions.

### F. Integrated intelligence
- Workout-aware nutrition recommendations.
- Nutrition-aware training insights.
- Unified daily action recommendations.
- Adaptive recommendations.

### G. Progress and dashboard
- Body-weight tracking.
- Nutrition and calorie analytics.
- Workout progress analytics.
- Personalized dashboard and summaries.

### H. ML infrastructure
- Food recommendation model.
- Feature engineering and model evaluation.
- User preference learning.
- Cold-start handling and fallback logic.
- Model versioning and monitoring.

## Product and research constraints

- Dataset choice is open. Investigate alternative food/recipe datasets and workout/recovery sources for nutrition coverage, interactions/preferences, size/quality, licensing/access, and algorithm suitability. Assess whether combining datasets is meaningful. Food.com is not mandatory; preserve existing Food.com assets as candidates until assessment. Never fabricate data or model results.
- G6 owner-approved architecture uses Supabase Auth and PostgreSQL/RLS as the central authentication and application-data platform, with Supabase Storage for permitted assets only when needed and FastAPI for authoritative calculations/recommendations. Project provisioning, region/terms and production use remain gated by due diligence and RG-07; do not add a second application data store without a justified approved architecture decision.
- The existing React/Vite app was assessment evidence for G6. G6 approved a focused refactor with incremental TypeScript for new/refactored modules; preserve current functionality. Implementation remains milestone-gated.
- Security, privacy, and handling of sensitive personal data are product requirements to elaborate before implementation.
- No public production deployment or real-user data collection is authorized by the product vision approval.

## Not yet specified

The first release boundary, release sequence, detailed requirements, success measures, recommendation safety rules, supported user segments, and operational constraints are not yet approved. Approval of capabilities does not mean all capabilities must ship in the first release.
