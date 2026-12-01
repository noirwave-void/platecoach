"""Opt-in, disposable PostgreSQL 17 contract for verified personal sessions."""
import os
import subprocess
from uuid import uuid4

import psycopg
import pytest
from psycopg import sql
from psycopg_pool import ConnectionPool

from platecoach_api.auth import VerifiedIdentity
from platecoach_api.personal_storage import PersonalSessionStore
from platecoach_catalog.postgres_validation import initialize
from platecoach_catalog.serving import import_bundle,publish_release
import json

pytestmark=pytest.mark.skipif(not os.getenv('PLATECOACH_PERSONAL_TEST_DSN'),reason='local PostgreSQL 17 opt-in')

@pytest.fixture(scope='module')
def database(tmp_path_factory):
    admin_dsn=os.environ['PLATECOACH_PERSONAL_TEST_DSN']
    assert '127.0.0.1' in admin_dsn and 'port=55446' in admin_dsn
    from pathlib import Path
    root=Path(__file__).resolve().parents[2]
    base=root/'data/pg17-validation'
    control=base/'runtime/pgsql/bin/pg_ctl.exe'
    cluster=base/'cluster-nonsuper'
    if subprocess.run([str(control),'-D',str(cluster),'status'],capture_output=True).returncode:
        subprocess.run([str(control),'-D',str(cluster),'-l',str(base/'personal-adapter-server.log'),
            '-o','-p 55446 -h 127.0.0.1 -c shared_preload_libraries=pg_stat_statements -c compute_query_id=on',
            '-w','start'],check=True)
    name='platecoach_personal_'+uuid4().hex[:12]
    with psycopg.connect(admin_dsn,autocommit=True) as admin:
        assert 170000<=admin.info.server_version<180000
        creators=admin.execute("""select distinct member.rolname from pg_auth_members m
          join pg_roles member on member.oid=m.member join pg_roles parent on parent.oid=m.roleid
          where parent.rolname='platecoach_nutrition_writer' and member.rolcreaterole
          and member.rolname like 'validation_migrator_%'""").fetchall()
        assert len(creators)<=1
        migrator=creators[0][0] if creators else None
        admin.execute(sql.SQL('create database {}').format(sql.Identifier(name)))
        if migrator:admin.execute(sql.SQL('alter database {} owner to {}').format(sql.Identifier(name),sql.Identifier(migrator)))
    dsn=admin_dsn.replace('dbname=postgres','dbname='+name)
    with psycopg.connect(dsn,autocommit=True) as db:
        initialize(db,root,migration_role=migrator)
        db.execute((root/'supabase/migrations/202612010001_personal_meal_client_identity.sql').read_text())
        path=root/'data/serving/usda-final-v1'
        release=json.loads((path/'manifest.json').read_text())['release_id']
        db.execute('set role platecoach_catalog_ingest');import_bundle(db,path);db.execute('reset role')
        db.execute("update public.food_catalog_sources set rights_status='approved' where source_key in ('usda-fdc-sr-legacy','usda-fdc-fndds','usda-fdc-foundation')")
        db.execute('set role platecoach_catalog_publisher');publish_release(db,release);db.execute('reset role')
        users=[uuid4(),uuid4()]
        for user in users:db.execute('insert into auth.users(id,email) values(%s,%s)',(user,str(user)+'@example.invalid'))
        food=db.execute("select source_key,source_food_id from public.serving_foods where release_id=%s and calories_kcal is not null and protein_g is not null and carbohydrate_g is not null and fat_g is not null limit 1",(release,)).fetchone()
    try:yield dsn,users,food
    finally:subprocess.run([str(control),'-D',str(cluster),'-m','fast','-w','stop'],check=True)

def test_owner_snapshots_idempotency_rollback_and_restart(database):
    dsn,users,food=database
    def configure(connection):connection.execute('set role platecoach_nutrition_writer')
    pool=ConnectionPool(dsn,kwargs={'autocommit':True},min_size=0,max_size=2,configure=configure,open=True)
    active=[VerifiedIdentity(users[0])]
    store=PersonalSessionStore(pool,lambda:active[0])
    assert store.read('session') is None
    meal_id=str(uuid4())
    custom_id=str(uuid4())
    session={'profileComplete':True,'profile':{'name':'Local account','age':'30','heightCm':'170','weightKg':'70','sex':'male'},
        'activityId':'moderately-active','goalId':'maintenance',
        'targets':{'bmr':1650,'tdee':2557.5,'calorieTarget':2557.5,'proteinG':191.8125,
                   'carbohydrateG':255.75,'fatG':85.25},
        'customFoods':[{'id':custom_id,'name':'Measured test food','unit':'g','basisAmount':100,
            'nutrition':{'calories':100,'protein':10,'carbohydrates':15,'fat':1}}],
        'meals':[{'id':meal_id,'name':'Lunch','title':'Lunch','localDate':'2026-12-01',
            'items':[{'foodId':food[0]+':'+food[1],'quantity':100,'unit':'g'}]}]}
    store.write('session',session)
    store.write('session',session)
    with psycopg.connect(dsn) as db:
        assert db.execute('select count(*) from public.meals where user_id=%s',(users[0],)).fetchone()[0]==1
        assert db.execute('select count(*) from public.user_goal_versions where user_id=%s',(users[0],)).fetchone()[0]==1
        snapshot=db.execute('select calories_kcal,serving_release_id from public.meal_items where meal_id=%s',(meal_id,)).fetchone()
        assert snapshot[0]>=0 and snapshot[1] is not None
    restored=store.read('session')
    assert restored['profileComplete'] and restored['meals'][0]['id']==meal_id
    assert restored['profile']['name']=='Local account'
    assert restored['customFoods'][0]['id']==custom_id
    assert restored['meals'][0]['items'][0]['nutrition']['calories']==float(snapshot[0])
    broken={**session,'meals':[session['meals'][0],{'id':str(uuid4()),'name':'Invalid',
        'localDate':'2026-12-01','items':[{'foodId':'unknown:123','quantity':10,'unit':'g'}]}]}
    with pytest.raises(ValueError):store.write('session',broken)
    assert store.read('session')['meals'][0]['id']==meal_id
    active[0]=VerifiedIdentity(users[1]);assert store.read('session') is None
    active[0]=VerifiedIdentity(users[0]);assert store.read('session')['meals'][0]['id']==meal_id
    pool.close()
    restarted_pool=ConnectionPool(dsn,kwargs={'autocommit':True},min_size=0,max_size=1,configure=configure,open=True)
    try:
        restarted=PersonalSessionStore(restarted_pool,lambda:VerifiedIdentity(users[0]))
        assert restarted.read('session')['meals'][0]['id']==meal_id
    finally:restarted_pool.close()
