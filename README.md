# PlateCoach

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

Checks:

```powershell
& '.\backend\.venv\Scripts\python.exe' -m pytest -p no:cacheprovider backend/tests -q
npm --prefix frontend test
npm --prefix frontend run typecheck
```
