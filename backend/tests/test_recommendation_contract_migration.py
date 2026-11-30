from pathlib import Path


ROOT = Path(__file__).parents[2]
MIGRATION = ROOT / "supabase/migrations/202611270002_recommendation_events_and_preferences.sql"
FOUNDATION = ROOT / "supabase/migrations/202611270001_secure_database_foundation.sql"
SECURITY_FIXTURE = ROOT / "supabase/tests/secure_foundation_ownership.sql"
FEATURE_CONTRACT = ROOT / "docs/06-architecture/RECOMMENDATION_DATA_CONTRACT.md"
UCI_AUDIT = ROOT / "docs/03-engineering-feasibility/UCI_RECIPE_REVIEWS_CANDIDATE_AUDIT.md"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig").lower()


def test_addendum_is_forward_only_and_depends_on_existing_catalogue():
    sql = read(MIGRATION)
    assert "forward-only addendum" in sql
    assert "202611270001_secure_database_foundation.sql" in sql
    assert "create table public.user_food_preferences" in sql
    assert "create table public.recommendation_impressions" in sql
    assert "create table public.recommendation_candidates" in sql
    assert "create table public.recommendation_feedback" in sql
    assert "references public.food_catalog_versions(id)" in sql
    assert "alter table public.catalog_foods" in sql
    assert "alter table public.catalog_recipes" in sql
    assert FOUNDATION.exists()


def test_impression_and_candidate_rows_pin_rank_and_catalogue_model_versions():
    sql = read(MIGRATION)
    for fragment in (
        "request_key uuid not null",
        "served_at timestamptz not null",
        "local_date date not null",
        "time_zone text not null",
        "meal_occasion text not null",
        "catalogue_manifest_version text not null",
        "feature_schema_version text not null",
        "ranking_mode text not null",
        "model_version text",
        "rank_position integer not null check (rank_position > 0)",
        "catalogue_version_id uuid not null",
        "unique (impression_id, rank_position)",
        "foreign key (impression_id, user_id)",
    ):
        assert fragment in sql


def test_user_owned_preferences_and_event_relations_have_owner_rls():
    sql = read(MIGRATION)
    for table in (
        "user_food_preferences",
        "recommendation_impressions",
        "recommendation_candidates",
        "recommendation_feedback",
    ):
        assert f"alter table public.{table} enable row level security" in sql
    for table in ("user_food_preferences", "recommendation_impressions", "recommendation_candidates", "recommendation_feedback"):
        assert f"auth.uid() = user_id" in sql
    assert "foreign key (candidate_id, impression_id, user_id)" in sql
    assert "references public.recommendation_candidates(id, impression_id, user_id)" in sql


def test_feedback_is_explicit_and_does_not_encode_ignored_as_negative():
    sql = read(MIGRATION)
    feature = read(FEATURE_CONTRACT)
    actions = (
        "'helpful'", "'not_helpful'", "'saved'", "'not_relevant'",
        "'portion_too_large'", "'portion_too_small'", "'nutrition_inaccurate'",
        "'allergen_or_restriction_issue'",
    )
    for action in actions:
        assert action in sql
    assert "ignored" not in sql
    assert "no negative label" in feature
    assert "not automatically a training label" in feature


def test_recommender_allowlist_excludes_workouts_and_first_party_shared_training():
    feature = read(FEATURE_CONTRACT)
    assert "workout, exercise, weight history, soreness, fatigue, sleep and recovery" in feature
    assert "excluded from release 1 shared-model training and fine-tuning" in feature
    assert "ranker can only reorder eligible candidates" in feature
    assert "server-derived" in feature


def test_two_account_sql_fixture_covers_preferences_impressions_and_feedback():
    sql = read(SECURITY_FIXTURE)
    assert "local-only" in sql
    assert "never run this against a hosted or production project" in sql
    assert "recommendation_impressions" in sql
    assert "recommendation_candidates" in sql
    assert "recommendation_feedback" in sql
    assert "user_food_preferences" in sql
    assert "user a can see user b recommendation" in sql
    assert "user b can see user a recommendation" in sql
    assert "begin;" in sql and "rollback;" in sql


def test_uci_review_dataset_is_candidate_not_production_evidence():
    audit = read(UCI_AUDIT)
    assert "experimental candidate only" in audit
    assert "cc by 4.0" in audit
    assert "cannot by itself support calorie/macro-aware eligibility" in audit
    assert "was not downloaded" in audit
    assert "not used to train or evaluate a model" in audit
