"""Opt-in actual native PG17 tests. Never reads a hosted connection variable."""
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4
import json
import os
import secrets
import re
import importlib
import pytest
import psycopg
from psycopg import sql
from psycopg_pool import ConnectionPool
from fastapi.testclient import TestClient
from platecoach_catalog.postgres_validation import initialize,validate_target
from platecoach_catalog.serving import import_bundle,publish_release
from platecoach_api.hosted_demo import create_hosted_demo_app,PostgresDemoStore,NAMESPACE
from platecoach_api.presentation import SUBJECT

pytestmark=pytest.mark.skipif(os.getenv('PLATECOACH_DEMO_NATIVE_TESTS')!='1',reason='explicit native disposable demo database test opt-in required')
ROOT=Path(__file__).resolve().parents[2]
BASE='host=127.0.0.1 port=55444 user=postgres dbname=postgres connect_timeout=5'

@pytest.fixture(scope='module')
def database():
    reuse=os.getenv('PLATECOACH_DEMO_NATIVE_REUSE')
    if reuse:
        assert re.fullmatch(r'platecoach_validation_demo_[a-f0-9]{10}',reuse)
        dsn=BASE.replace('dbname=postgres','dbname='+reuse)
        with psycopg.connect(dsn) as db:
            assert 170000<=db.info.server_version<180000
            assert db.execute('select count(*) from public.serving_foods').fetchone()[0]==13648
            assert db.execute("select relrowsecurity,relforcerowsecurity from pg_class where oid='platecoach_demo.sessions'::regclass").fetchone()==(True,True)
        return dsn,dsn.replace('user=postgres','user=platecoach_demo_runtime')
    name='platecoach_validation_demo_'+uuid4().hex[:10]
    with psycopg.connect(BASE,autocommit=True) as admin:
        assert 170000<=admin.info.server_version<180000
        creators=admin.execute("""select distinct member.rolname from pg_auth_members m
          join pg_roles member on member.oid=m.member join pg_roles parent on parent.oid=m.roleid
          where parent.rolname='platecoach_nutrition_writer' and member.rolcreaterole
          and member.rolname like 'validation_migrator_%'""").fetchall()
        assert len(creators)<=1,'Existing local creator memberships require reconciliation'
        migration_role=creators[0][0] if creators else None
        admin.execute(sql.SQL('create database {}').format(sql.Identifier(name)))
        if migration_role:
            admin.execute(sql.SQL('alter database {} owner to {}').format(sql.Identifier(name),sql.Identifier(migration_role)))
    dsn=BASE.replace('dbname=postgres','dbname='+name)
    with psycopg.connect(dsn,autocommit=True) as db:
        validate_target(db.info.get_parameters());initialize(db,ROOT,migration_role=migration_role)
        db.execute((ROOT/'supabase/migrations/202611290001_individual_preference_state.sql').read_text())
        db.execute((ROOT/'supabase/migrations/202611300001_isolated_demo_sessions.sql').read_text())
        db.execute('alter role platecoach_demo_runtime login')
        # Real preserved compact bundle, only in this disposable native database.
        db.execute('set role platecoach_catalog_ingest')
        result=import_bundle(db,ROOT/'data/serving/usda-final-v1')
        db.execute('reset role')
        db.execute("update public.food_catalog_sources set rights_status='approved' where source_key in ('usda-fdc-sr-legacy','usda-fdc-fndds','usda-fdc-foundation')")
        release=db.execute('select id from public.serving_catalog_releases').fetchone()[0]
        db.execute('set role platecoach_catalog_publisher');publish_release(db,release);db.execute('reset role')
        assert db.execute('select count(*) from public.serving_foods').fetchone()[0]==13648
    return dsn,dsn.replace('user=postgres','user=platecoach_demo_runtime')

def pool(dsn):return ConnectionPool(dsn,min_size=1,max_size=2,timeout=10)
def headers(token):return {'X-PlateCoach-Demo':'synthetic-presentation','X-PlateCoach-Session':token}

def test_native_catalogue_http_isolation_durable_learning_and_restart(database,monkeypatch):
    _,dsn=database
    monkeypatch.setenv('PLATECOACH_DEMO','1');monkeypatch.setenv('PLATECOACH_DEMO_HOSTED','1')
    a,b=secrets.token_urlsafe(32),secrets.token_urlsafe(32)
    body={'local_date':'2026-11-30','personalize':True,'dietary_pattern':'vegan'}
    session={'dietaryPattern':'vegan','profile':{'name':'Synthetic A'},'meals':[],'weights':[],'workouts':[]}
    with TestClient(create_hosted_demo_app(pool_override=pool(dsn))) as client:
        catalogue=client.get('/demo/catalogue',headers=headers(a)).json()
        assert catalogue['total']==13648 and catalogue['complete']==13588
        assert client.put('/demo/session',json=session,headers=headers(a)).status_code==200
        assert client.get('/demo/session',headers=headers(b)).json() is None
        for _ in range(3):
            result=client.post('/demo/coach',json=body,headers=headers(a)).json()
            assert len(result['recommendations'])==7
            assert all('vegan' in r['food']['dietaryPatterns'] for r in result['recommendations'])
            q=result['presentation'];choice={'presentation_id':q['id'],'outcome':'prefer_a'}
            assert client.post('/demo/feedback',json=choice,headers=headers(a)).status_code==200
            assert client.post('/demo/feedback',json=choice,headers=headers(a)).json()['duplicate']
        fitted=client.post('/demo/coach',json=body,headers=headers(a)).json()
        assert fitted['session']['complete'] and fitted['learning']['choices']==3 and fitted['learning']['converged']
        assert client.post('/demo/coach',json={'local_date':'2026-11-30'},headers=headers(b)).json()['learning']['choices']==0
    # New connection pool and new FastAPI app: no local process/file persistence.
    with TestClient(create_hosted_demo_app(pool_override=pool(dsn))) as restarted:
        assert restarted.get('/demo/session',headers=headers(a)).json()==session
        restored=restarted.post('/demo/coach',json=body,headers=headers(a)).json()
        assert restored['learning']==fitted['learning']
        assert [r['candidate_id'] for r in restored['recommendations']]==[r['candidate_id'] for r in fitted['recommendations']]
        assert restarted.get('/demo/session',headers=headers(b)).json() is None

def test_native_effective_permissions_and_two_session_rls(database):
    _,dsn=database
    first,second='a'*64,'b'*64
    with psycopg.connect(dsn) as db:
        assert db.execute('select current_user').fetchone()[0]=='platecoach_demo_runtime'
        for table in ('public.profiles','public.meals','public.workout_sessions','public.weight_logs'):
            assert not db.execute("select has_table_privilege(current_user,%s,'SELECT,INSERT,UPDATE,DELETE')",(table,)).fetchone()[0]
        assert not db.execute("select has_schema_privilege(current_user,'platecoach_private','USAGE')").fetchone()[0]
        db.execute("select set_config('platecoach.demo_session',%s,true)",(first,))
        db.execute('insert into platecoach_demo.sessions(session_hash,payload) values(%s,%s)',(first,json.dumps({'synthetic':True})))
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            with db.transaction():db.execute('insert into platecoach_demo.sessions(session_hash,payload) values(%s,%s)',(second,'{}'))
        db.execute("select set_config('platecoach.demo_session',%s,true)",(second,))
        assert db.execute('select count(*) from platecoach_demo.sessions where session_hash=%s',(first,)).fetchone()[0]==0
        db.execute("select set_config('platecoach.demo_session','',true)")
        assert db.execute('select count(*) from platecoach_demo.sessions').fetchone()[0]==0
        db.rollback()

def test_native_model_progress_rollback_is_atomic(database):
    _,dsn=database;connection_pool=pool(dsn);store=PostgresDemoStore(connection_pool)
    binding=NAMESPACE.set('c'*64)
    try:
        with store.transaction(SUBJECT):store.write('session',{'synthetic':True})
        with pytest.raises(RuntimeError):
            with store.transaction(SUBJECT):
                store.get(SUBJECT).version=99;store.write('personalization',{'completed':['must-not-commit']})
                raise RuntimeError('deliberate local fixture failure')
        with store.transaction(SUBJECT):
            assert store.get(SUBJECT).version==0
            assert store.read('personalization') is None
            assert store.read('session')=={'synthetic':True}
    finally:NAMESPACE.reset(binding);connection_pool.close()


def test_native_guarded_demo_verification_and_tracked_resume(database,monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT/'scripts'))
    deploy=importlib.import_module('deploy_supabase_schema')
    with psycopg.connect(database[0],autocommit=True) as db,db.transaction(force_rollback=True):
        deploy.verify_demo_schema(db)
        migrations=deploy.load_migrations(approved_only=True)
        deploy.track(db,migrations)
        for version,name,body,sha in [(*deploy.preference_migration(),deploy.PREFERENCE_SHA),(*deploy.demo_migration(),deploy.DEMO_SHA)]:
            db.execute('insert into platecoach_migrations.applied(version,name,sha256) values(%s,%s,%s)',(version,name,sha))
            db.execute('insert into supabase_migrations.schema_migrations(version,statements,name) values(%s,%s,%s)',(version,[body],name))
        assert deploy.demo_baseline(db,migrations) is True
        for mutation in ('alter table platecoach_demo.sessions disable row level security',
                         'grant select on public.workout_sessions to platecoach_demo_runtime',
                         'grant pg_read_all_stats to platecoach_demo_runtime',
                         "create policy unsafe_demo_read on platecoach_demo.sessions for select to platecoach_demo_runtime using(true)"):
            with db.transaction(force_rollback=True):
                db.execute(mutation)
                with pytest.raises((deploy.StopDeployment,RuntimeError)):deploy.verify_demo_schema(db)


def test_native_non_superuser_creator_requires_explicit_set_access(database):
    with psycopg.connect(database[0],autocommit=True) as db,db.transaction(force_rollback=True):
        creator=db.execute("select rolname from pg_roles where rolname like 'validation_migrator_%' and rolcreaterole and not rolsuper limit 1").fetchone()[0]
        db.execute(sql.SQL('set session authorization {}').format(sql.Identifier(creator)))
        assert db.execute('select rolsuper from pg_roles where rolname=current_user').fetchone()[0] is False
        for setting in ('','set'):
            name='demo_creator_regression_'+uuid4().hex[:10]
            db.execute('select set_config(%s,%s,true)',('createrole_self_grant',setting))
            db.execute(sql.SQL('create role {} nologin noinherit nosuperuser nobypassrls nocreaterole nocreatedb').format(sql.Identifier(name)))
            if not setting:
                with pytest.raises(psycopg.errors.InsufficientPrivilege):
                    with db.transaction():db.execute(sql.SQL('set local role {}').format(sql.Identifier(name)))
            else:
                edges=db.execute('select inherit_option,set_option from pg_auth_members where member=current_user::regrole and roleid=%s::regrole',(name,)).fetchall()
                assert edges and all(not edge[0] for edge in edges) and any(edge[1] for edge in edges)
                db.execute(sql.SQL('set local role {}').format(sql.Identifier(name)))
                assert db.execute('select current_user').fetchone()[0]==name
                assert not db.execute("select has_table_privilege(current_user,'public.workout_sessions','SELECT,INSERT,UPDATE,DELETE')").fetchone()[0]
                db.execute('reset role')
