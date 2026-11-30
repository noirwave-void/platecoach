from pathlib import Path
from uuid import uuid4
import pytest
from platecoach_catalog.references import ServingReference
from platecoach_catalog.postgres_validation import MIGRATIONS, validate_target


def test_meal_and_event_reference_share_exact_composite_identity():
    r=ServingReference(str(uuid4()),'usda-fdc-fndds','2708346')
    meal=r.meal_fields(); candidate=r.candidate_fields()
    for key in ('serving_release_id','serving_source_key','serving_source_food_id'):
        assert meal[key]==candidate[key]
    assert candidate['catalogue_version_id'] is None
    assert candidate['candidate_kind']=='serving_food'
    assert meal['catalog_food_id'] is None


@pytest.mark.parametrize('params',[
    {'host':'ublmaovyouwryajqrnwx.supabase.co','dbname':'platecoach_validation_test'},
    {'host':'localhost','hostaddr':'8.8.8.8','dbname':'platecoach_validation_test'},
    {'host':'localhost','dbname':'postgres'}, {},
    {'host':'localhost','dbname':'platecoach_validation_test','service':'remote'},
])
def test_runtime_validation_rejects_non_disposable_targets(params):
    with pytest.raises(ValueError): validate_target(params)


def test_local_disposable_target_and_exact_migration_order():
    validate_target({'host':'127.0.0.1','dbname':'platecoach_validation_catalog'})
    root=Path(__file__).parents[2]
    assert set(MIGRATIONS) <= {p.name for p in (root/'supabase/migrations').glob('*.sql')}
    import json
    assert list(MIGRATIONS)==list(json.loads((root/'supabase/migration-manifest.json').read_text())['migrations'])
    sql=(root/'supabase/migrations/202611280002_serving_history_references.sql').read_text()
    assert 'match full on delete restrict' in sql
    assert 'recommendation_candidates_serving_impression_fkey' in sql
    assert 'on delete cascade' in sql  # owner/impression deletion remains supported
    assert 'update public.meal_items' not in sql.lower()
    assert 'drop table' not in sql.lower()
    assert 'security invoker' in sql.lower()
