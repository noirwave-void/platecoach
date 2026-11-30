import re
from pathlib import Path


ROOT = Path(__file__).parents[2]
MIGRATION = ROOT / "supabase" / "migrations" / "202611270001_secure_database_foundation.sql"
BASE_MIGRATION = ROOT / "supabase" / "migrations" / "202611050001_phase2_schema.sql"
CATALOG_MIGRATION = ROOT / "supabase" / "migrations" / "202611220001_food_catalog.sql"
OWNERSHIP_TEST = ROOT / "supabase" / "tests" / "secure_foundation_ownership.sql"


def _sql() -> str:
    return MIGRATION.read_text(encoding="utf-8-sig").lower()


def test_corrective_migration_is_forward_only_and_preserves_legacy_files():
    sql = _sql()
    assert "alter table public.profiles" in sql
    assert "legacy json payload retained" in sql
    assert "alter table public.meals rename column meal_date to local_meal_date" in sql
    # The correction is additive/forward-only; old migrations remain untouched.
    assert BASE_MIGRATION.exists()
    assert CATALOG_MIGRATION.exists()


def test_adult_gate_does_not_collect_dob_and_covers_all_owned_records():
    sql = _sql()
    assert "adult_eligibility_attested_at timestamptz" in sql
    assert "adult_eligibility_attestation_version text" in sql
    assert "references public.profiles (user_id) on delete cascade" in sql
    assert not re.search(r"\b(date_of_birth|birth_date)\b", sql)
    assert "age >= 18" in sql
    for table in (
        "user_food", "meals", "weight_logs", "workout_sessions", "workout_exercises",
        "workout_sets", "user_goal_versions", "goal_calculation_inputs", "meal_items",
    ):
        assert f"alter table public.{table}" in sql or f"create table public.{table}" in sql


def test_workout_children_have_validated_composite_owner_foreign_keys():
    sql = _sql()
    assert "unique (id, user_id)" in sql
    assert re.search(
        r"foreign key \(session_id, user_id\)\s+references public\.workout_sessions \(id, user_id\) on delete cascade;",
        sql,
    )
    assert re.search(
        r"foreign key \(exercise_id, user_id\)\s+references public\.workout_exercises \(id, user_id\) on delete cascade;",
        sql,
    )


def test_meals_are_normalized_with_server_owned_nutrient_snapshots():
    sql = _sql()
    assert "create table public.meal_items" in sql
    for column in ("quantity", "quantity_unit", "food_name_snapshot", "calories_kcal", "protein_g", "carbohydrate_g", "fat_g"):
        assert column in sql
    assert "revoke insert, update, delete on public.meals from authenticated" in sql
    assert "grant select, insert, update, delete on public.meal_items to platecoach_nutrition_writer" in sql
    assert "legacy json payload retained" in sql
    assert "not authoritative" in sql


def test_targets_are_effective_dated_and_calculation_inputs_are_not_recommender_readable():
    sql = _sql()
    assert "effective_from timestamptz not null" in sql
    assert "effective_time_zone text not null" in sql
    assert "effective_local_date date not null" in sql
    assert "unique (user_id, effective_from)" in sql
    assert "references public.user_goal_versions (id, user_id)" in sql
    assert "grant select, insert on public.user_goal_versions, public.goal_calculation_inputs to platecoach_nutrition_writer" in sql
    assert "revoke all on public.goal_calculation_inputs from platecoach_recommendation_reader" in sql


def test_event_dates_use_iana_zones_and_explicit_local_calendar_fields():
    sql = _sql()
    assert "platecoach_private.is_valid_iana_timezone" in sql
    assert "position('/' in zone_name) > 0" in sql
    assert "event_at timestamptz" in sql
    assert "local_meal_date" in sql
    assert "event_offset_seconds" in sql
    assert "time_zone is not null" in sql
    assert "at time zone time_zone" in sql
    assert "alter column local_meal_date drop default" in sql


def test_catalogue_read_policies_explicitly_require_approved_source_rights():
    sql = _sql()
    policy_names = (
        "food_catalog_sources_read_approved", "food_catalog_versions_read_published",
        "catalog_foods_read_published", "catalog_food_nutrients_read_published",
        "catalog_food_portions_read_published", "catalog_recipes_read_published",
        "catalog_recipe_ingredients_read_published",
    )
    for name in policy_names:
        start = sql.index(f"create policy {name}")
        following = sql.find("create policy ", start + len("create policy "))
        policy_sql = sql[start:] if following < 0 else sql[start:following]
        assert "rights_status = 'approved'" in policy_sql


def test_service_roles_are_nonprivileged_and_protected_records_have_no_effective_grants():
    sql = _sql()
    for role in ("platecoach_nutrition_writer", "platecoach_recommendation_reader", "platecoach_catalog_ingest"):
        assert role in sql
        assert "nosuperuser" in sql
        assert "noinherit" in sql
        assert "nobypassrls" in sql
        assert "pg_auth_members" in sql
        assert "pg_authid" in sql
    assert "revoke all on public.weight_logs, public.workout_sessions, public.workout_exercises, public.workout_sets" in sql
    assert "has_table_privilege(service_role_name" in sql
    assert "has_column_privilege('platecoach_recommendation_reader'" in sql
    assert "relkind in ('v','m')" in sql
    assert "p.prosecdef" in sql
    assert "platecoach_catalog_ingest nologin" in sql
    assert "platecoach_catalog_ingest_login login" in sql
    assert "noinherit" in sql
    assert "grant platecoach_catalog_ingest to platecoach_catalog_ingest_login" in sql
    assert "revoke create on schema public, auth, platecoach_private" in sql


def test_all_user_owned_tables_have_rls_and_checked_owner_policies():
    sql = _sql()
    for table in (
        "profiles", "user_food", "meals", "meal_items", "weight_logs", "workout_sessions",
        "workout_exercises", "workout_sets", "user_goal_versions", "goal_calculation_inputs",
    ):
        assert f"'{table}'" in sql
    assert "enable row level security" in sql
    assert "p.cmd = 'all'" in sql
    assert "p.with_check" in sql
    assert "auth.uid()" in sql


def test_sql_security_fixture_is_synthetic_transactional_and_local_only():
    sql = OWNERSHIP_TEST.read_text(encoding="utf-8-sig").lower()
    assert "local-only" in sql
    assert "never run this against a hosted or production project" in sql
    assert "begin;" in sql
    assert "rollback;" in sql
    assert "@example.invalid" in sql
    assert "request.jwt.claims" in sql
    assert "cross-user workout parent insert unexpectedly succeeded" in sql
    assert "cross-user meal parent insert unexpectedly succeeded" in sql
    assert "recommender unexpectedly queried workout data" in sql
    assert "fixture_workout_recovery_v" in sql
    assert "fixture_nested_workout_recovery_v" in sql
    assert "fixture_workout_recovery_rpc" in sql
    assert "security definer" in sql
    assert "recommender unexpectedly executed a security definer workout/recovery rpc" in sql
    assert "catalogue approval policy exposed pending-source food" in sql
    assert "transaction-local jwt claims cleared" in sql
