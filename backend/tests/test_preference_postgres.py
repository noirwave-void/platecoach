"""Actual loopback-only disposable PostgreSQL tests, never a hosted target."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4
import os
import psycopg
from psycopg import sql
import pytest
from platecoach_api.postgres_preferences import PostgresPreferences
from platecoach_api.preferences import Grant

pytestmark=pytest.mark.skipif(os.getenv('PLATECOACH_ML12_NATIVE_TESTS')!='1',reason='explicit disposable local PostgreSQL test opt-in required')

BASE='host=127.0.0.1 port=55462 user=postgres dbname=postgres connect_timeout=3'

@pytest.fixture(scope='module')
def database():
    name='platecoach_validation_ml12_'+uuid4().hex[:8]
    login='ml12_writer_'+uuid4().hex[:8]
    with psycopg.connect(BASE,autocommit=True) as admin:
        admin.execute(sql.SQL('create database {}').format(sql.Identifier(name)))
        admin.execute(sql.SQL('create role {} login nosuperuser nobypassrls').format(sql.Identifier(login)))
        if not admin.execute("select 1 from pg_roles where rolname='authenticated'").fetchone():
            admin.execute('create role authenticated nologin')
    admin_dsn=BASE.replace('dbname=postgres','dbname='+name)
    with psycopg.connect(admin_dsn,autocommit=True) as db:
        db.execute('create table public.profiles(user_id uuid primary key)')
        db.execute(Path('supabase/migrations/202611290001_individual_preference_state.sql').read_text())
        db.execute(sql.SQL('grant platecoach_preference_runtime to {}').format(sql.Identifier(login)))
    return admin_dsn,admin_dsn.replace('user=postgres','user='+login)

@pytest.fixture
def owner(database):
    admin_dsn,dsn=database
    subject=uuid4()
    with psycopg.connect(admin_dsn,autocommit=True) as db:
        db.execute('insert into public.profiles values(%s)',(subject,))
    return subject,lambda:psycopg.connect(dsn)

def test_restart_rollback_reset_withdraw_delete(owner):
    u,factory=owner
    first=PostgresPreferences(factory)
    first.set_grant(u,Grant('synthetic-consent',True,'evaluation'))
    with first.transaction(u):
        state=first.get(u)
        state.version=4
        state.events=[{'phase':'evaluation','response':'skipped'}]
        state.presentations={'synthetic':{'version':'v1'}}
        state.model={'weights':[1],'feature_version':'test'}
    second=PostgresPreferences(factory)
    with second.transaction(u):
        assert second.get(u).version==4
        assert second.get(u).events[0]['phase']=='evaluation'
    with pytest.raises(RuntimeError):
        with second.transaction(u):
            second.get(u).version=99
            raise RuntimeError()
    with second.transaction(u):
        assert second.get(u).version==4
        second.reset(u)
    assert second.read_grant(u).phase=='evaluation'
    second.withdraw(u)
    assert second.read_grant(u) is None
    with second.transaction(u):
        assert second.get(u).version==0 and second.get(u).events==[]
    second.delete(u)
    assert PostgresPreferences(factory).read_grant(u) is None

def test_concurrent_updates_and_rls(owner,database):
    u,factory=owner
    def increment(_):
        repo=PostgresPreferences(factory)
        with repo.transaction(u):repo.get(u).version+=1
    with ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(increment,range(18)))
    repo=PostgresPreferences(factory)
    with repo.transaction(u):
        assert repo.get(u).version==18
        with pytest.raises(PermissionError):repo.get(uuid4())
    with factory() as db:
        db.execute('set role platecoach_preference_runtime')
        db.execute("select set_config('request.jwt.claims',%s,true)",('{"sub":"'+str(uuid4())+'"}',))
        assert db.execute('select count(*) from platecoach_private.individual_preference_state').fetchone()[0]==0
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            db.execute('insert into platecoach_private.individual_preference_state(user_id) values(%s)',(u,))

def test_api_restart_duplicate_feedback_and_fallback(owner):
    from fastapi.testclient import TestClient
    from decimal import Decimal
    from platecoach_api.app import app,authenticated_identity
    from platecoach_api.auth import VerifiedIdentity
    from platecoach_api.preferences import PreferenceService
    from platecoach_domain.nutrition import FoodBasis,NUTRIENTS
    from platecoach_domain.recommendations import Candidate
    u,factory=owner
    def provider(subject,request):
        return [Candidate(FoodBasis(str(j),'food '+str(j),Decimal(100),'g',dict(zip(NUTRIENTS,map(Decimal,[100,3+j,20,1]))),'synthetic','v1'),Decimal(100),'g') for j in range(2)],{'targets':None,'consumed':dict.fromkeys(NUTRIENTS,0)}
    repo=PostgresPreferences(factory)
    repo.set_grant(u,Grant('synthetic-approved',True))
    app.state.preferences=PreferenceService(provider,repo,mode='experimental_beta')
    app.dependency_overrides[authenticated_identity]=lambda:VerifiedIdentity(u)
    try:
        with TestClient(app) as client:
            body={'local_date':'2026-11-29','time_zone':'Asia/Kolkata','occasion':'lunch'}
            card=client.post('/v1/recommendations',json=body).json()['presentation']
            data={'presentation_id':card['id'],'outcome':'prefer_a'}
            assert client.post('/v1/preferences/feedback',json=data).status_code==200
            app.state.preferences=PreferenceService(provider,PostgresPreferences(factory),mode='experimental_beta')
            assert client.post('/v1/preferences/feedback',json=data).json()['duplicate']
            assert client.get('/v1/preferences/model').json()['directional_support']==1
            assert client.post('/v1/recommendations',json=body).json()['fallback']=='insufficient_evidence'
            fresh=client.post('/v1/recommendations',json=body).json()['presentation']
            service=app.state.preferences
            with ThreadPoolExecutor(max_workers=4) as pool:
                answers=list(pool.map(lambda _:service.feedback(u,fresh['id'],'prefer_b'),range(4)))
            assert sum(not answer['duplicate'] for answer in answers)==1
            assert service.status(u)['directional_support']==2
            assert client.delete('/v1/preferences/consent').status_code==200
            assert client.post('/v1/recommendations',json=body).json()['mode']=='disabled'
    finally:
        app.dependency_overrides.clear()
        del app.state.preferences
