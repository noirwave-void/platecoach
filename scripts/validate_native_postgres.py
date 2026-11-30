"""Explicit local-only validation runner. No hosted/provider connection path."""
import os
import json
import hashlib
from pathlib import Path
import subprocess
import sys
import psycopg

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend/src'))
from platecoach_catalog.postgres_validation import initialize,validate_target
from platecoach_catalog.serving import import_bundle,publish_release

DSN='host=127.0.0.1 port=55441 user=postgres dbname=platecoach_validation_runtime connect_timeout=5'
PSQL=ROOT/'data/native-pg/runtime/pgsql/bin/psql.exe'

def run(args,**kwargs):
    result=subprocess.run(args,cwd=ROOT,**kwargs)
    if result.returncode:raise SystemExit(result.returncode)

def main():
    with psycopg.connect(DSN,autocommit=True) as db:
        validate_target(db.info.get_parameters())
        if db.execute("select to_regclass('public.profiles')").fetchone()[0] is None:
            initialize(db,ROOT)
            print('MIGRATIONS_APPLIED',flush=True)
        db.execute((ROOT/'supabase/migrations/202611280003_runtime_permissions.sql').read_text())
    env={**os.environ,'PLATECOACH_VALIDATION_DSN':DSN}
    run([sys.executable,'-m','pytest','-p','no:cacheprovider','backend/tests/test_postgres_serving_runtime.py','-q'],env=env)
    run([str(PSQL),'-X','-v','ON_ERROR_STOP=1','-d',DSN,'-f','supabase/tests/secure_foundation_ownership.sql'])
    run([str(PSQL),'-X','-v','ON_ERROR_STOP=1','-d',DSN,'-f','backend/security/recommender_role_audit.sql'])
    run([str(PSQL),'-X','-v','ON_ERROR_STOP=1','-d',DSN,'-c','set role platecoach_recommendation_reader','-f','backend/security/recommender_denied_queries.sql'])
    run([sys.executable,'-m','pytest','-p','no:cacheprovider','backend/tests','-q'],env=env)
    real_dsn=DSN.replace('platecoach_validation_runtime','platecoach_validation_catalogue')
    with psycopg.connect(DSN,autocommit=True) as admin:
        if not admin.execute("select 1 from pg_database where datname='platecoach_validation_catalogue'").fetchone():
            admin.execute('create database platecoach_validation_catalogue')
    bundle=ROOT/'data/serving/usda-final-v1'
    manifest=json.loads((bundle/'manifest.json').read_text())
    with psycopg.connect(real_dsn,autocommit=True) as db:
        validate_target(db.info.get_parameters())
        if db.execute("select to_regclass('public.serving_foods')").fetchone()[0] is None:initialize(db,ROOT)
        db.execute('set role platecoach_catalog_ingest')
        first=import_bundle(db,bundle); retry=import_bundle(db,bundle)
        db.execute('reset role'); db.execute('set role authenticated')
        staged_visible=db.execute('select count(*) from public.serving_foods').fetchone()[0]
        db.execute('reset role')
        # Local validation control only: not professional/source production approval.
        db.execute("update public.food_catalog_sources set rights_status='approved'")
        db.execute('set role platecoach_catalog_publisher');publish_release(db,manifest['release_id']);db.execute('reset role')
        db.execute('set role authenticated')
        visible=db.execute('select count(*) from public.serving_foods').fetchone()[0]
        rows=db.execute('''select source_key,count(*),count(*) filter(where calories_kcal is not null and protein_g is not null
             and carbohydrate_g is not null and fat_g is not null),sum(jsonb_array_length(portions))
             from public.serving_foods group by source_key order by source_key''').fetchall()
        examples=db.execute("""select source_key,source_food_id,name,calories_kcal,protein_g,carbohydrate_g,fat_g
             from public.serving_foods where search_document @@ plainto_tsquery('simple','paneer') order by name""").fetchall()
        db.execute('reset role')
        db.execute('vacuum analyze public.serving_foods')
        db.execute('vacuum analyze public.serving_catalog_releases')
        sizes=db.execute("""select relname,pg_table_size(c.oid),pg_indexes_size(c.oid),pg_total_relation_size(c.oid)
            from pg_class c join pg_namespace n on n.oid=c.relnamespace
            where n.nspname='public' and relname in ('serving_foods','serving_catalog_releases','food_catalog_sources') order by relname""").fetchall()
        indexes=db.execute("""select indexrelname,pg_relation_size(indexrelid) from pg_stat_user_indexes
            where relname in ('serving_foods','serving_catalog_releases') order by indexrelname""").fetchall()
        hashes=db.execute('select row_sha256 from public.serving_foods order by source_key,source_food_id').fetchall()
        role=db.execute("""select rolname,rolsuper,rolbypassrls,rolinherit,rolcreatedb,rolcreaterole from pg_roles
            where rolname like 'platecoach_%' order by rolname""").fetchall()
        assert visible==13648
        assert sum(r[2] for r in rows)==13588 and sum(r[3] for r in rows)==36868
        result={'server':db.execute('select version()').fetchone()[0], 'database':'platecoach_validation_catalogue',
                'auth_mode':'simulated Supabase Auth fixtures; local approval controls only',
                'first_import':first,'idempotent_retry':retry,'visible_before_publication':staged_visible,
                'visible_after_publication':visible,'source_counts_complete_portions':rows,
                'manifest':manifest,'stored_row_hash_aggregate_sha256':hashlib.sha256(''.join(r[0] for r in hashes).encode()).hexdigest(),
                'sizes_name_heap_indexes_total':sizes,'indexes':indexes,'paneer_examples':examples,'role_attributes':role}
        (ROOT/'data/native-pg/runtime-results.json').write_text(json.dumps(result,indent=2,default=str))
        print(json.dumps(result,indent=2,default=str),flush=True)

def finalize():
    with psycopg.connect(DSN,autocommit=True) as db:
        validate_target(db.info.get_parameters())
        memberships=db.execute("""select member.rolname,parent.rolname from pg_auth_members m
            join pg_roles member on member.oid=m.member join pg_roles parent on parent.oid=m.roleid
            where member.rolname like 'platecoach_%' order by member.rolname""").fetchall()
        ownership=db.execute("""select count(*) from pg_class c join pg_roles r on r.oid=c.relowner
            where r.rolname='platecoach_recommendation_reader'""").fetchone()[0]
        assert ownership==0
        assert memberships==[('platecoach_catalog_ingest_login','platecoach_catalog_ingest')]
        metadata={'role_memberships':memberships,'recommender_owned_relations':ownership,
                  'migration_files_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sorted((ROOT/'supabase/migrations').glob('*.sql'))}}
        master=ROOT/'data/staged/usda-unified-final-v1/foods.jsonl'
        with master.open('rb') as f:metadata['master_sha256_after_validation']=hashlib.file_digest(f,'sha256').hexdigest()
        assert metadata['master_sha256_after_validation']=='063ac396ec2c4a3001db05aaaaa282a0e10ff689d55891a4399bbe9cdd2985a4'
        (ROOT/'data/native-pg/validation-final-metadata.json').write_text(json.dumps(metadata,indent=2))
        print(json.dumps(metadata,indent=2))
    run([str(PSQL.with_name('pg_ctl.exe')),'-D',str(ROOT/'data/native-pg/cluster-validation-v2'),'-m','fast','-w','stop'])

if __name__=='__main__':
    finalize() if '--finalize' in sys.argv else main()
