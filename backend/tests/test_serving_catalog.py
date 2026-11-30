import json
import sqlite3
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import pytest

from platecoach_catalog.serving import (MACROS, digest, import_bundle, project_food, publish_release)
from platecoach_catalog.serving_benchmark import Harness
from platecoach_catalog.usda_catalog import sha256


def bundle(path, *, bad_second=False, first_name='Rice'):
    path.mkdir()
    rows = []
    for i in range(2):
        rows.append({'source_key': 'fixture', 'source_food_id': str(i), 'name': first_name if i == 0 else 'Dal',
                     'data_type': 'test', 'nutrients': dict(zip(MACROS, ['50','0','10',None])),
                     'additional_nutrients': {'sodium_mg': '0'}, 'energy_nutrient_id': '1008',
                     'portions': [], 'provenance': {}})
    if bad_second:
        rows[1]['nutrients']['protein_g'] = '-1'
    (path/'foods.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
    manifest = {'projection_version': 'test', 'foods_sha256': sha256(path/'foods.jsonl'),
                'counts': {'foods': 2}, 'sources': [{'source_key': 'fixture'}]}
    manifest['release_id'] = str(uuid5(NAMESPACE_URL, digest(manifest)))
    (path/'manifest.json').write_text(json.dumps(manifest))
    return manifest['release_id']


def test_batched_retry_and_frozen_release_are_idempotent(tmp_path):
    path=tmp_path/'bundle'; release=bundle(path); db=Harness()
    import_bundle(db,path,batch_size=1); import_bundle(db,path,batch_size=2)
    assert db.raw.execute('select count(*) from serving_foods').fetchone()[0] == 2
    assert db.raw.execute('select protein_g,fat_g from serving_foods limit 1').fetchone() == ('0', None)
    with pytest.raises(sqlite3.IntegrityError, match='rights'):
        publish_release(db,release)
    db.raw.execute("update food_catalog_sources set rights_status='approved'")
    publish_release(db,release); publish_release(db,release)
    import_bundle(db,path,batch_size=1)
    assert db.raw.execute('select count(*) from serving_foods').fetchone()[0] == 2


def test_failure_in_later_batch_rolls_back_entire_import(tmp_path):
    path=tmp_path/'bundle'; bundle(path,bad_second=True); db=Harness()
    with pytest.raises(ValueError,match='nutrient'):
        import_bundle(db,path,batch_size=1)
    assert db.raw.execute('select count(*) from serving_foods').fetchone()[0] == 0
    assert db.raw.execute('select count(*) from serving_catalog_releases').fetchone()[0] == 0
    assert db.raw.execute('select count(*) from food_catalog_sources').fetchone()[0] == 0


def test_tampering_and_stored_conflicts_fail_closed(tmp_path):
    path=tmp_path/'bundle'; bundle(path); db=Harness(); import_bundle(db,path)
    db.raw.execute("update serving_foods set name='tampered despite unchanged hash' where source_food_id='0'")
    with pytest.raises(ValueError,match='mismatch'):
        import_bundle(db,path)
    with (path/'foods.jsonl').open('a') as f:
        f.write('tamper')
    with pytest.raises(ValueError,match='checksum'):
        import_bundle(db,path)


def test_failed_publication_preserves_previous_active_release(tmp_path):
    p1=tmp_path/'one'; r1=bundle(p1); p2=tmp_path/'two'; r2=bundle(p2,first_name='Different rice')
    db=Harness(); import_bundle(db,p1); db.raw.execute("update food_catalog_sources set rights_status='approved'")
    publish_release(db,r1); import_bundle(db,p2)
    db.raw.execute('delete from serving_foods where release_id=? and source_food_id=?',(r2,'1'))
    with pytest.raises(sqlite3.IntegrityError,match='Incomplete'):
        publish_release(db,r2)
    assert db.raw.execute('select status from serving_catalog_releases where id=?',(r1,)).fetchone()[0]=='published'


def test_projection_keeps_null_zero_and_conflicting_extra_distinct():
    row={'source_key':'fixture','source_food_id':'1','name':'Food','data_type':'Foundation',
         'snapshot_version':'v1','nutrient_basis':'per_100g_edible_portion',
         'nutrients':[{'source_nutrient_id':'1003','amount':'0','name':'Protein','unit':'g','basis':'per_100g_edible_portion'},
                      {'source_nutrient_id':'1093','amount':'1','name':'Sodium','unit':'mg','basis':'per_100g_edible_portion'},
                      {'source_nutrient_id':'1093','amount':'2','name':'Sodium','unit':'mg','basis':'per_100g_edible_portion'},
                      {'source_nutrient_id':'1114','amount':'0','name':'Vitamin D','unit':'µg','basis':'per_100g_edible_portion'}],
         'portions':[]}
    projected=project_food(row)
    assert projected['nutrients']['protein_g']=='0'
    assert projected['nutrients']['fat_g'] is None
    assert projected['additional_nutrients']['sodium_mg'] is None
    assert projected['additional_nutrients']['vitamin_d_ug'] == '0'


def test_serving_migration_is_additive_and_rights_gated():
    sql=(Path(__file__).parents[2]/'supabase/migrations/202611280001_compact_serving_catalog.sql').read_text()
    assert 'drop table' not in sql.lower()
    assert 'using gin(search_document)' in sql
    assert "rights.rights_status='approved'" in sql
    assert 'for insert to platecoach_catalog_ingest' in sql
    assert 'grant update(status,published_at)' in sql
