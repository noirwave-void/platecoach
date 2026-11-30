import re
from pathlib import Path

MIGRATION = Path(__file__).parents[2] / "supabase" / "migrations" / "202611220001_food_catalog.sql"


def test_catalog_schema_is_versioned_read_only_to_authenticated_users():
    sql = MIGRATION.read_text(encoding="utf-8-sig").lower()
    for name in (
        "food_catalog_sources", "food_catalog_versions", "catalog_foods",
        "catalog_food_nutrients", "catalog_food_portions", "catalog_recipes",
        "catalog_recipe_ingredients",
    ):
        assert f"alter table public.{name} enable row level security" in sql
        assert name in sql
    assert "source_sha256" in sql
    assert "source_basis_review_required" in sql
    assert "unique (source_key, version_key)" in sql
    assert "rights_status = 'approved'" in sql
    assert "status = 'published'" in sql
    assert "grant select on" in sql
    assert "service_role" in sql
    assert re.search(r"grant select, insert on .* to platecoach_catalog_ingest", sql, re.S)
    assert not re.search(r"\bgrant\s+(update|delete|all)\b", sql)
    assert "create role platecoach_catalog_ingest nologin nosuperuser nocreatedb nocreaterole noinherit nobypassrls" in sql
    assert "rolcanlogin or rolsuper or rolcreatedb or rolcreaterole or rolinherit or rolbypassrls" in sql
    assert "rights_status = 'review_required'" in sql
    assert "status = 'staged'" in sql
    for private_relation in ("workout_sessions", "weight_logs", "recovery"):
        assert private_relation not in sql


def test_catalog_migration_has_no_seed_or_synthetic_food_records():
    sql = MIGRATION.read_text(encoding="utf-8-sig").lower()
    assert not re.search(r"\binsert\s+into\b", sql)
    assert "test_chicken_rice" not in sql
