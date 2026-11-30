-- LOCAL-ONLY security integration fixture.
-- Run only against a fresh disposable Supabase local database after applying all local
-- migrations. Synthetic users/catalogue rows are inserted inside one transaction and
-- rolled back. Never run this against a hosted or production project.
\set ON_ERROR_STOP on
BEGIN;

SELECT gen_random_uuid()::text AS user_a_id \gset
SELECT gen_random_uuid()::text AS user_b_id \gset
SELECT gen_random_uuid()::text AS session_a_id \gset
SELECT gen_random_uuid()::text AS session_b_id \gset
SELECT gen_random_uuid()::text AS exercise_a_id \gset
SELECT gen_random_uuid()::text AS exercise_b_id \gset
SELECT gen_random_uuid()::text AS food_a_id \gset
SELECT gen_random_uuid()::text AS food_b_id \gset
SELECT gen_random_uuid()::text AS meal_a_id \gset
SELECT gen_random_uuid()::text AS meal_b_id \gset
SELECT gen_random_uuid()::text AS meal_item_a_id \gset
SELECT gen_random_uuid()::text AS goal_a_id \gset
SELECT gen_random_uuid()::text AS goal_b_id \gset
SELECT gen_random_uuid()::text AS source_approved_id \gset
SELECT gen_random_uuid()::text AS source_pending_id \gset
SELECT gen_random_uuid()::text AS version_approved_id \gset
SELECT gen_random_uuid()::text AS version_pending_id \gset
SELECT gen_random_uuid()::text AS catalog_food_approved_id \gset
SELECT gen_random_uuid()::text AS catalog_food_pending_id \gset
SELECT gen_random_uuid()::text AS impression_a_id \gset
SELECT gen_random_uuid()::text AS impression_b_id \gset
SELECT gen_random_uuid()::text AS candidate_a_id \gset
SELECT gen_random_uuid()::text AS candidate_b_id \gset
SELECT gen_random_uuid()::text AS request_a_id \gset
SELECT gen_random_uuid()::text AS request_b_id \gset

INSERT INTO auth.users (id, aud, role, email, encrypted_password, email_confirmed_at, created_at, updated_at)
VALUES
  (:'user_a_id'::uuid, 'authenticated', 'authenticated', 'fixture-' || :'user_a_id' || '@example.invalid', '', now(), now(), now()),
  (:'user_b_id'::uuid, 'authenticated', 'authenticated', 'fixture-' || :'user_b_id' || '@example.invalid', '', now(), now(), now());

INSERT INTO public.profiles (
  user_id, age, height_cm, weight_kg, sex, activity_id, goal_id,
  adult_eligibility_attested_at, adult_eligibility_attestation_version, time_zone
)
VALUES
  (:'user_a_id'::uuid, 21, 170, 65, 'female', 'moderate', 'maintenance', now(), 'test-v1', 'Asia/Kolkata'),
  (:'user_b_id'::uuid, 22, 180, 75, 'male', 'moderate', 'maintenance', now(), 'test-v1', 'Asia/Kolkata');

INSERT INTO public.user_food_preferences (user_id, preference_kind, preference_code)
VALUES
  (:'user_a_id'::uuid, 'dietary_pattern', 'vegetarian'),
  (:'user_b_id'::uuid, 'dietary_pattern', 'vegan');

INSERT INTO public.user_food (id, user_id, name, calories, protein, carbs, fat)
VALUES
  (:'food_a_id'::uuid, :'user_a_id'::uuid, 'fixture food A', 100, 10, 20, 2),
  (:'food_b_id'::uuid, :'user_b_id'::uuid, 'fixture food B', 120, 12, 24, 3);

INSERT INTO public.meals (id, user_id, local_meal_date, name, time_zone)
VALUES
  (:'meal_a_id'::uuid, :'user_a_id'::uuid, (now() AT TIME ZONE 'Asia/Kolkata')::date, 'fixture meal A', 'Asia/Kolkata'),
  (:'meal_b_id'::uuid, :'user_b_id'::uuid, (now() AT TIME ZONE 'Asia/Kolkata')::date, 'fixture meal B', 'Asia/Kolkata');

INSERT INTO public.meal_items (
  id, meal_id, user_id, position, custom_food_id, food_name_snapshot, quantity,
  quantity_unit, nutrient_basis, calories_kcal, protein_g, carbohydrate_g, fat_g
)
VALUES (:'meal_item_a_id'::uuid, :'meal_a_id'::uuid, :'user_a_id'::uuid, 0, :'food_a_id'::uuid,
  'fixture food A', 1, 'serving', 'fixture-only', 100, 10, 20, 2);

INSERT INTO public.workout_sessions (id, user_id, performed_at, local_workout_date, notes)
VALUES
  (:'session_a_id'::uuid, :'user_a_id'::uuid, NULL, current_date, 'fixture A'),
  (:'session_b_id'::uuid, :'user_b_id'::uuid, NULL, current_date, 'fixture B');
INSERT INTO public.workout_exercises (id, user_id, session_id, name, position)
VALUES
  (:'exercise_a_id'::uuid, :'user_a_id'::uuid, :'session_a_id'::uuid, 'fixture A', 0),
  (:'exercise_b_id'::uuid, :'user_b_id'::uuid, :'session_b_id'::uuid, 'fixture B', 0);
INSERT INTO public.workout_sets (user_id, exercise_id, position, reps, weight_kg)
VALUES (:'user_a_id'::uuid, :'exercise_a_id'::uuid, 0, 5, 10);

INSERT INTO public.user_goal_versions (
  id, user_id, effective_from, effective_time_zone, effective_local_date, goal_id,
  formula_version, bmr_kcal, tdee_kcal, calorie_target_kcal,
  protein_target_g, carbohydrate_target_g, fat_target_g
)
VALUES
  (:'goal_a_id'::uuid, :'user_a_id'::uuid, now(), 'Asia/Kolkata', (now() AT TIME ZONE 'Asia/Kolkata')::date, 'maintenance', 'fixture-v1', 1400, 2100, 2100, 157.5, 210, 70),
  (:'goal_b_id'::uuid, :'user_b_id'::uuid, now(), 'Asia/Kolkata', (now() AT TIME ZONE 'Asia/Kolkata')::date, 'maintenance', 'fixture-v1', 1500, 2250, 2250, 168.75, 225, 75);

INSERT INTO public.goal_calculation_inputs (
  target_version_id, user_id, age_at_calculation, sex, height_cm, weight_kg,
  activity_factor, goal_id, formula_version
)
VALUES (:'goal_a_id'::uuid, :'user_a_id'::uuid, 21, 'female', 170, 65, 1.55, 'maintenance', 'fixture-v1');

INSERT INTO public.food_catalog_sources (source_key, title, publisher, source_url, license_id, license_url, rights_status)
VALUES
  ('fixture-approved', 'Fixture approved source', 'PlateCoach local test', 'https://example.invalid/a', 'fixture', 'https://example.invalid/license', 'approved'),
  ('fixture-review', 'Fixture review source', 'PlateCoach local test', 'https://example.invalid/b', 'fixture', 'https://example.invalid/license', 'review_required');
INSERT INTO public.food_catalog_versions (id, source_key, version_key, source_release, source_sha256, normalizer_version, status)
VALUES
  (:'version_approved_id'::uuid, 'fixture-approved', 'v1', 'fixture', repeat('a', 64), 'fixture-v1', 'published'),
  (:'version_pending_id'::uuid, 'fixture-review', 'v1', 'fixture', repeat('b', 64), 'fixture-v1', 'published');
INSERT INTO public.catalog_foods (id, version_id, source_food_id, name, data_type, nutrient_basis)
VALUES
  (:'catalog_food_approved_id'::uuid, :'version_approved_id'::uuid, 'a', 'Fixture approved food', 'fixture', 'foundation_100g_or_percent_edible_portion'),
  (:'catalog_food_pending_id'::uuid, :'version_pending_id'::uuid, 'b', 'Fixture unapproved food', 'fixture', 'foundation_100g_or_percent_edible_portion');

INSERT INTO public.recommendation_impressions (
  id, user_id, request_key, local_date, time_zone, meal_occasion,
  catalogue_manifest_version, feature_schema_version, ranking_mode, model_version
)
VALUES
  (:'impression_a_id'::uuid, :'user_a_id'::uuid, :'request_a_id'::uuid,
   (now() AT TIME ZONE 'Asia/Kolkata')::date, 'Asia/Kolkata', 'lunch',
   'fixture-catalog-v1', 'nutrition.v1', 'trained_model', 'fixture-model-v1'),
  (:'impression_b_id'::uuid, :'user_b_id'::uuid, :'request_b_id'::uuid,
   (now() AT TIME ZONE 'Asia/Kolkata')::date, 'Asia/Kolkata', 'dinner',
   'fixture-catalog-v1', 'nutrition.v1', 'trained_model', 'fixture-model-v1');
INSERT INTO public.recommendation_candidates (
  id, impression_id, user_id, rank_position, candidate_kind,
  catalogue_version_id, food_id, explanation_reason_codes
)
VALUES
  (:'candidate_a_id'::uuid, :'impression_a_id'::uuid, :'user_a_id'::uuid, 1, 'food',
   :'version_approved_id'::uuid, :'catalog_food_approved_id'::uuid, ARRAY['macro_fit']),
  (:'candidate_b_id'::uuid, :'impression_b_id'::uuid, :'user_b_id'::uuid, 1, 'food',
   :'version_approved_id'::uuid, :'catalog_food_approved_id'::uuid, ARRAY['macro_fit']);
INSERT INTO public.recommendation_feedback (candidate_id, impression_id, user_id, action)
VALUES
  (:'candidate_a_id'::uuid, :'impression_a_id'::uuid, :'user_a_id'::uuid, 'helpful'),
  (:'candidate_b_id'::uuid, :'impression_b_id'::uuid, :'user_b_id'::uuid, 'not_relevant');

-- Synthetic-only indirect-access fixtures. These are rolled back with this script;
-- recovery collection is not part of the PlateCoach application schema.
CREATE TABLE public.fixture_recovery_signals (
  user_id uuid not null,
  session_id uuid not null,
  soreness smallint not null check (soreness between 0 and 10),
  primary key (user_id, session_id)
);
INSERT INTO public.fixture_recovery_signals (user_id, session_id, soreness)
VALUES (:'user_a_id'::uuid, :'session_a_id'::uuid, 3), (:'user_b_id'::uuid, :'session_b_id'::uuid, 7);

CREATE VIEW public.fixture_workout_recovery_v AS
SELECT w.user_id, w.id AS session_id, r.soreness
FROM public.workout_sessions AS w
JOIN public.fixture_recovery_signals AS r
  ON r.user_id = w.user_id AND r.session_id = w.id;
CREATE VIEW public.fixture_nested_workout_recovery_v AS
SELECT user_id, session_id, soreness FROM public.fixture_workout_recovery_v;
CREATE FUNCTION public.fixture_workout_recovery_rpc()
RETURNS TABLE (session_id uuid, soreness smallint)
LANGUAGE sql
SECURITY DEFINER
SET search_path = pg_catalog, public
AS $function$
  SELECT w.id, r.soreness
  FROM public.workout_sessions AS w
  JOIN public.fixture_recovery_signals AS r
    ON r.user_id = w.user_id AND r.session_id = w.id
  WHERE w.user_id = auth.uid()
$function$;
REVOKE ALL ON public.fixture_workout_recovery_v,
  public.fixture_nested_workout_recovery_v, public.fixture_recovery_signals
  FROM PUBLIC, anon, authenticated, service_role, platecoach_recommendation_reader;
REVOKE ALL ON FUNCTION public.fixture_workout_recovery_rpc()
  FROM PUBLIC, anon, authenticated, service_role, platecoach_recommendation_reader;

SELECT set_config('platecoach.test.user_a', :'user_a_id', true);
SELECT set_config('platecoach.test.user_b', :'user_b_id', true);
SELECT set_config('platecoach.test.session_a', :'session_a_id', true);
SELECT set_config('platecoach.test.session_b', :'session_b_id', true);
SELECT set_config('platecoach.test.exercise_a', :'exercise_a_id', true);
SELECT set_config('platecoach.test.exercise_b', :'exercise_b_id', true);
SELECT set_config('platecoach.test.meal_a', :'meal_a_id', true);
SELECT set_config('platecoach.test.meal_b', :'meal_b_id', true);
SELECT set_config('platecoach.test.food_a', :'food_a_id', true);
SELECT set_config('platecoach.test.food_b', :'food_b_id', true);
SELECT set_config('platecoach.test.impression_a', :'impression_a_id', true);
SELECT set_config('platecoach.test.impression_b', :'impression_b_id', true);

SET LOCAL ROLE authenticated;
DO $ownership_tests$
DECLARE
  user_a uuid := current_setting('platecoach.test.user_a')::uuid;
  user_b uuid := current_setting('platecoach.test.user_b')::uuid;
  session_a uuid := current_setting('platecoach.test.session_a')::uuid;
  session_b uuid := current_setting('platecoach.test.session_b')::uuid;
  exercise_a uuid := current_setting('platecoach.test.exercise_a')::uuid;
  meal_a uuid := current_setting('platecoach.test.meal_a')::uuid;
  meal_b uuid := current_setting('platecoach.test.meal_b')::uuid;
  food_a uuid := current_setting('platecoach.test.food_a')::uuid;
  found_count integer;
BEGIN
  PERFORM set_config('request.jwt.claim.sub', user_a::text, true);
  PERFORM set_config('request.jwt.claims', json_build_object('sub', user_a::text, 'role', 'authenticated')::text, true);
  SELECT count(*) INTO found_count FROM public.user_food;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User A did not see exactly one own custom food: %', found_count; END IF;
  SELECT count(id) INTO found_count FROM public.meals;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User A did not see exactly one own meal: %', found_count; END IF;
  SELECT count(id) INTO found_count FROM public.meal_items;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User A did not see exactly one own meal item: %', found_count; END IF;
  SELECT count(*) INTO found_count FROM public.workout_sessions;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User A did not see exactly one own workout: %', found_count; END IF;
  SELECT count(*) INTO found_count FROM public.user_food_preferences;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User A did not see exactly one own food preference: %', found_count; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_impressions;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User A did not see exactly one own recommendation impression: %', found_count; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_candidates;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User A did not see exactly one own recommendation candidate: %', found_count; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_feedback;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User A did not see exactly one own explicit feedback event: %', found_count; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_impressions WHERE user_id = user_b;
  IF found_count <> 0 THEN RAISE EXCEPTION 'User A can see User B recommendation events.'; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_candidates WHERE user_id = user_b;
  IF found_count <> 0 THEN RAISE EXCEPTION 'User A can see User B recommendation candidates.'; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_feedback WHERE user_id = user_b;
  IF found_count <> 0 THEN RAISE EXCEPTION 'User A can see User B recommendation feedback.'; END IF;
  SELECT count(*) INTO found_count FROM public.user_food_preferences WHERE user_id = user_b;
  IF found_count <> 0 THEN RAISE EXCEPTION 'User A can see User B preferences.'; END IF;
  SELECT count(*) INTO found_count FROM public.user_food WHERE user_id = user_b;
  IF found_count <> 0 THEN RAISE EXCEPTION 'User A can see User B food.'; END IF;
  SELECT count(id) INTO found_count FROM public.meals WHERE user_id = user_b;
  IF found_count <> 0 THEN RAISE EXCEPTION 'User A can see User B meals.'; END IF;

  BEGIN
    INSERT INTO public.workout_exercises (user_id, session_id, name, position)
      VALUES (user_a, session_b, 'cross-user fixture', 1);
    RAISE EXCEPTION 'Cross-user workout parent insert unexpectedly succeeded.';
  EXCEPTION WHEN foreign_key_violation THEN NULL;
  END;
  BEGIN
    INSERT INTO public.workout_sets (user_id, exercise_id, position, reps, weight_kg)
      VALUES (user_a, current_setting('platecoach.test.exercise_b')::uuid, 1, 5, 10);
    RAISE EXCEPTION 'Cross-user workout exercise insert unexpectedly succeeded.';
  EXCEPTION WHEN foreign_key_violation THEN NULL;
  END;
  BEGIN
    INSERT INTO public.meals (user_id, local_meal_date, name, time_zone)
      VALUES (user_a, current_date, 'unauthorized direct fixture write', 'Asia/Kolkata');
    RAISE EXCEPTION 'Authenticated client unexpectedly wrote a meal directly.';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    INSERT INTO public.recommendation_impressions (
      user_id, request_key, local_date, time_zone, meal_occasion,
      catalogue_manifest_version, feature_schema_version, ranking_mode
    ) VALUES (user_a, gen_random_uuid(), current_date, 'Asia/Kolkata', 'snack',
      'fixture-catalog-v1', 'nutrition.v1', 'deterministic_fallback');
    RAISE EXCEPTION 'Authenticated client unexpectedly created an impression outside the recommender service.';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;

  PERFORM set_config('request.jwt.claim.sub', user_b::text, true);
  PERFORM set_config('request.jwt.claims', json_build_object('sub', user_b::text, 'role', 'authenticated')::text, true);
  SELECT count(*) INTO found_count FROM public.user_food;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User B did not see exactly one own custom food.'; END IF;
  SELECT count(id) INTO found_count FROM public.meals;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User B did not see exactly one own meal.'; END IF;
  SELECT count(*) INTO found_count FROM public.workout_sessions;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User B did not see exactly one own workout.'; END IF;
  SELECT count(*) INTO found_count FROM public.user_food_preferences;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User B did not see exactly one own food preference.'; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_impressions;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User B did not see exactly one own recommendation impression.'; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_candidates;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User B did not see exactly one own recommendation candidate.'; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_feedback;
  IF found_count <> 1 THEN RAISE EXCEPTION 'User B did not see exactly one own explicit feedback event.'; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_impressions WHERE user_id = user_a;
  IF found_count <> 0 THEN RAISE EXCEPTION 'User B can see User A recommendation events.'; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_candidates WHERE user_id = user_a;
  IF found_count <> 0 THEN RAISE EXCEPTION 'User B can see User A recommendation candidates.'; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_feedback WHERE user_id = user_a;
  IF found_count <> 0 THEN RAISE EXCEPTION 'User B can see User A recommendation feedback.'; END IF;

  RAISE NOTICE 'PASS: authenticated RLS isolation and composite parent ownership constraints.';
END
$ownership_tests$;

RESET ROLE;
SET LOCAL ROLE platecoach_nutrition_writer;
DO $writer_parent_test$
BEGIN
  PERFORM set_config('request.jwt.claims', json_build_object('sub', current_setting('platecoach.test.user_a'), 'role', 'authenticated')::text, true);
  BEGIN
    INSERT INTO public.meal_items (
      meal_id, user_id, position, food_name_snapshot, quantity,
      quantity_unit, nutrient_basis, calories_kcal, protein_g, carbohydrate_g, fat_g
    ) VALUES (current_setting('platecoach.test.meal_b')::uuid,
      current_setting('platecoach.test.user_a')::uuid, 9, 'cross-user fixture', 1, 'serving', 'fixture-only', 1, 1, 1, 1);
    RAISE EXCEPTION 'Cross-user meal parent insert unexpectedly succeeded.';
  EXCEPTION WHEN foreign_key_violation THEN NULL;
  END;
END
$writer_parent_test$;
RESET ROLE;
SET LOCAL ROLE platecoach_recommendation_reader;
DO $recommendation_tests$
DECLARE
  user_a uuid := current_setting('platecoach.test.user_a')::uuid;
  user_b uuid := current_setting('platecoach.test.user_b')::uuid;
  found_count integer;
BEGIN
  PERFORM set_config('request.jwt.claim.sub', user_a::text, true);
  PERFORM set_config('request.jwt.claims', json_build_object('sub', user_a::text, 'role', 'authenticated')::text, true);
  SELECT count(id) INTO found_count FROM public.meals;
  IF found_count <> 1 THEN RAISE EXCEPTION 'Recommender did not see User A meal context only.'; END IF;
  SELECT count(*) INTO found_count FROM public.user_food_preferences;
  IF found_count <> 1 THEN RAISE EXCEPTION 'Recommender did not see User A preferences only.'; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_impressions;
  IF found_count <> 1 THEN RAISE EXCEPTION 'Recommender did not see User A impressions only.'; END IF;
  SELECT count(*) INTO found_count FROM public.recommendation_feedback;
  IF found_count <> 1 THEN RAISE EXCEPTION 'Recommender did not see User A explicit feedback only.'; END IF;
  SELECT count(id) INTO found_count FROM public.meals WHERE user_id = user_b;
  IF found_count <> 0 THEN RAISE EXCEPTION 'Recommender can see User B meal context.'; END IF;
  SELECT count(id) INTO found_count FROM public.catalog_foods;
  IF found_count <> 1 THEN RAISE EXCEPTION 'Catalogue approval policy exposed pending-source food: visible % rows.', found_count; END IF;
  BEGIN
    EXECUTE 'SELECT count(*) FROM public.workout_sessions' INTO found_count;
    RAISE EXCEPTION 'Recommender unexpectedly queried workout data.';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    EXECUTE 'SELECT count(*) FROM public.weight_logs' INTO found_count;
    RAISE EXCEPTION 'Recommender unexpectedly queried weight data.';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    EXECUTE 'SELECT count(*) FROM public.profiles' INTO found_count;
    RAISE EXCEPTION 'Recommender unexpectedly queried profiles.';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    EXECUTE 'SELECT count(*) FROM public.goal_calculation_inputs' INTO found_count;
    RAISE EXCEPTION 'Recommender unexpectedly queried sensitive calculation inputs.';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    EXECUTE 'SELECT count(*) FROM public.fixture_workout_recovery_v' INTO found_count;
    RAISE EXCEPTION 'Recommender unexpectedly queried a definer-context workout/recovery view.';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    EXECUTE 'SELECT count(*) FROM public.fixture_nested_workout_recovery_v' INTO found_count;
    RAISE EXCEPTION 'Recommender unexpectedly queried a nested workout/recovery view.';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    EXECUTE 'SELECT count(*) FROM public.fixture_workout_recovery_rpc()' INTO found_count;
    RAISE EXCEPTION 'Recommender unexpectedly executed a SECURITY DEFINER workout/recovery RPC.';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  RAISE NOTICE 'PASS: recommender ownership scope, approved catalogue filter, and denied protected reads.';
END
$recommendation_tests$;

RESET ROLE;
ROLLBACK;

DO $pool_cleanup$
BEGIN
  IF nullif(current_setting('request.jwt.claim.sub', true), '') IS NOT NULL
     OR nullif(current_setting('request.jwt.claims', true), '') IS NOT NULL THEN
    RAISE EXCEPTION 'Transaction-local JWT claims remained on the connection after COMMIT.';
  END IF;
  RAISE NOTICE 'PASS: transaction-local JWT claims cleared at transaction end.';
END
$pool_cleanup$;
