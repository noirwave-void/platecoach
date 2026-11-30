import re
from pathlib import Path

AUDIT = Path(__file__).parents[1] / "security" / "recommender_role_audit.sql"
DENIED = Path(__file__).parents[1] / "security" / "recommender_denied_queries.sql"


def test_catalog_audit_encodes_required_role_and_indirect_access_invariants():
    sql = AUDIT.read_text(encoding="utf-8").lower()
    for assertion in (
        "rolsuper",
        "rolbypassrls",
        "rolinherit",
        "pg_auth_members",
        "relowner",
        "has_table_privilege",
        "has_function_privilege",
        "auth.uid",
        "security_invoker=true",
        "recursive view_edges",
    ):
        assert assertion in sql


def test_denied_query_script_attempts_weight_and_workout_reads_as_runtime_role():
    sql = DENIED.read_text(encoding="utf-8").lower()
    assert "current_user <> 'platecoach_recommendation_reader'" in sql
    for relation in ("public.weight_logs", "public.workout_sessions", "public.workout_exercises", "public.workout_sets"):
        assert relation in sql
    assert "insufficient_privilege" in sql
