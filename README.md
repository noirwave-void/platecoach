# PlateCoach

The public presentation uses isolated temporary sessions on free Render. Demo logs and learned preferences may reset after server restarts. It bundles the permitted compact USDA serving catalogue and uses no Supabase credentials. Existing Supabase integration is preserved for future use.

A presentation prototype for nutrition tracking and an individual, explainable
food-preference learner. React/Vite, FastAPI, deterministic nutrition arithmetic,
real USDA ingredient measurements, and a regularized pairwise logistic model.

The isolated local presentation uses a synthetic participant and durable SQLite:

```powershell
& '.\backend\.venv\Scripts\python.exe' scripts/run_presentation.py
```

Open http://127.0.0.1:5173. The existing Python 3.11 environment, frontend npm
dependencies and locally validated USDA snapshot are required. Raw and generated
datasets, credentials, session databases and external model weights are excluded
from this repository; the published hosted catalogue remains in Supabase.

The Coach offers 18 measured recipe assemblies, including chana chawal, rajma,
dal palak, tofu, paneer and egg options. Dietary eligibility uses each reviewed
source ingredient before nutrition evaluation or learned ranking:

- Vegetarian permits dairy and excludes eggs, meat and fish.
- Eggetarian additionally permits eggs.
- Non-vegetarian includes all four patterns, including vegetarian meals.
- Vegan permits plant ingredients only. Unknown compatibility is excluded from
  restricted patterns.

Dietary filtering is not verified allergen safety. Local assemblies are distinct
from USDA dish records; nutrition uses their listed gram measurements, while
original generated food photographs are illustrative. Prompts and provenance
are bundled with the images.

The local demonstration backend is loopback-only and must not be exposed as a
shared public session. Render/Vercel publication requires a separately configured
hosted runtime with isolated sessions and Supabase persistence; a static frontend
upload alone does not run the Python learner. Experimental real-participant
collection remains disabled. No real-world effectiveness or clinical claims.

The hosted presentation adapter is `platecoach_api.hosted_demo:create_hosted_demo_app`.
`render.yaml` specifies a free Python service with no persistent disk. Its dedicated
`platecoach_demo_runtime` connection reads the published Supabase USDA catalogue;
each synthetic browser session has a random 256-bit capability and separate,
RLS-protected PostgreSQL state. The actual pairwise model, meals, dietary setting
and progress survive worker restarts. Session access expires after seven days;
this is not an automatic physical deletion policy. Use synthetic examples only.

The additive `202611300001_isolated_demo_sessions.sql` is separate from the
seven deployed migrations and the pending genuine-user preference migration.
It creates only the private demo table, restricted role and read-only published
catalogue policies. It must be applied and its role configured before Render can
start. No existing runtime passwords or catalogue rows need to change.

For Vercel, select the `frontend` root, set `VITE_PRESENTATION_MODE=1` and
`VITE_DEMO_API_ORIGIN` to the actual Render HTTPS origin. Set Render's
`PLATECOACH_DEMO_ALLOWED_ORIGINS` to the exact Vercel HTTPS origin. Only Render
receives `PLATECOACH_DEMO_DATABASE_URL`; never put any database credential in
Vite variables. Hosting account access and the restricted database connection
are still required; repository publication alone does not deploy either service.

Checks:

```powershell
& '.\backend\.venv\Scripts\python.exe' -m pytest -p no:cacheprovider backend/tests -q
npm --prefix frontend test
npm --prefix frontend run typecheck
```
