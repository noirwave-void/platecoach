"""Resume committed setup without DDL; fingerprint context and drift contracts."""
from copy import deepcopy
import importlib
import os
from pathlib import Path

import psycopg
from psycopg.conninfo import conninfo_to_dict
import pytest

from platecoach_catalog.postgres_validation import validate_target


@pytest.fixture
def deploy(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2]/'scripts'))
    return importlib.import_module('deploy_supabase_schema')


@pytest.fixture
def db():
    dsn=os.environ.get('PLATECOACH_VALIDATION_DSN')
    if not dsn:pytest.skip('explicit local PostgreSQL DSN absent')
    validate_target(conninfo_to_dict(dsn))
    with psycopg.connect(dsn,autocommit=True) as connection:
        validate_target(connection.info.get_parameters())
        yield connection


def test_native_fingerprint_survives_commit_context_and_restores_search_path(deploy,db):
    original=db.execute("select current_setting('search_path')").fetchone()[0]
    try:
        db.execute("set search_path=pg_catalog")
        with db.transaction():
            db.execute('set local search_path=public')
            legacy=deploy.schema_state(db,canonical=False)
            recorded=deploy.fingerprint(legacy)
        # Exact old control flow: transaction-local public path has now reset.
        with db.transaction():
            db.execute('set transaction read only')
            raw=deploy.schema_state(db,canonical=False)
            assert recorded!=deploy.fingerprint(raw)
            corrected=deploy.schema_state(db)
            assert db.execute("select current_setting('search_path')").fetchone()[0]=='pg_catalog'
            assert deploy.reconcile_fingerprint(db,recorded,corrected) in ('canonical','legacy_membership_order')
            differences=deploy.fingerprint_differences(corrected,raw)
            assert {'constraints','policies','triggers'}<={r['category'] for r in differences}
            assert any(r['object']==['public','meal_items_serving_food_fkey'] for r in differences)
            assert any(r['object']==['public','serving_foods','serving_food_read'] for r in differences)
    finally:db.execute('select set_config(%s,%s,false)',('search_path',original))


def test_native_legacy_creator_grant_tie_order_matches_only_identical_rows(deploy,db):
    state=deploy.schema_state(db)
    legacy=deepcopy(state)
    # Reorder only rows tied under the old ORDER BY member,parent.
    groups={}
    for row in state['memberships']:groups.setdefault(row[:2],[]).append(row)
    legacy['memberships']=[row for rows in groups.values() for row in reversed(rows)]
    if legacy==state:pytest.skip('fixture has no duplicate creator-grant keys')
    assert deploy.reconcile_fingerprint(db,deploy.fingerprint(legacy),state)=='legacy_membership_order'


@pytest.mark.parametrize('mutation',[
    'alter table public.profiles disable row level security',
    'grant select on public.workout_sessions to platecoach_recommendation_reader',
    'grant pg_read_all_stats to anon',
])
def test_native_real_security_drift_is_not_adopted(deploy,db,mutation):
    recorded=deploy.fingerprint(deploy.schema_state(db))
    with db.transaction(force_rollback=True):
        db.execute(mutation)
        if mutation=='grant pg_read_all_stats to anon':
            # API membership is independently audited by dependencies(), outside
            # the original application fingerprint's platecoach-role scope.
            from platecoach_catalog.pgss_guard import inspect_roles
            assert next(r for r in inspect_roles(db) if r['name']=='anon')['blockers']
            return
        with pytest.raises(deploy.StopDeployment,match='drift remains unexplained'):
            deploy.reconcile_fingerprint(db,recorded,deploy.schema_state(db))


def test_unexplained_drift_never_rebaselines_ledger(deploy,monkeypatch):
    state={'memberships':[],'roles':[('platecoach_reader',False)]}
    monkeypatch.setattr(deploy,'schema_state',lambda *args,**kwargs:state)
    with pytest.raises(deploy.StopDeployment,match='drift remains unexplained'):
        deploy.reconcile_fingerprint(None,'0'*64,state)


@pytest.mark.parametrize('committed',[False,True])
def test_resume_never_runs_migrations_or_requests_duplicate_authorization(deploy,monkeypatch,committed):
    from contextlib import contextmanager
    from types import SimpleNamespace
    events=[]
    class DB:
        def __enter__(self):return self
        def __exit__(self,*args):pass
        @contextmanager
        def transaction(self):yield
        def execute(self,sql,params=None):
            assert sql not in [m[2] for m in deploy.load_migrations(approved_only=True)]
            return SimpleNamespace(fetchone=lambda:(True,))
    monkeypatch.setenv('PLATECOACH_MIGRATION_DATABASE_URL','fixture_not_a_credential')
    monkeypatch.setattr(deploy,'connection_parameters',lambda *args:{})
    monkeypatch.setattr(deploy.psycopg,'connect',lambda **kwargs:DB())
    monkeypatch.setattr(deploy,'history',lambda db:[(v,) for v,_,_ in deploy.load_migrations(approved_only=True)] if committed else [])
    monkeypatch.setattr(deploy,'preflight',lambda *args,**kwargs:('already_applied','stable',170012))
    monkeypatch.setattr(deploy,'catalogue_plan',lambda *args:{'manifest':{'release_id':deploy.CATALOGUE_RELEASE}})
    monkeypatch.setattr(deploy,'catalogue_status',lambda *args:None)
    monkeypatch.setattr(deploy,'check_setup_state',lambda *args:None)
    monkeypatch.setattr(deploy,'setup_catalogue',lambda *args:events.append('resume_import_publish'))
    monkeypatch.setattr(deploy,'track',lambda *args:pytest.fail('resume cannot track migrations again'))
    monkeypatch.setattr('builtins.input',lambda *args:pytest.fail('authorization already granted'))
    result=deploy.main(['--resume-setup'])
    assert result==(0 if committed else 2)
    assert events==(['resume_import_publish'] if committed else [])


def test_resume_checks_only_approved_hashes_while_fresh_deploy_rejects_pending_files(deploy,tmp_path):
    import shutil
    directory=tmp_path/'supabase/migrations';directory.mkdir(parents=True)
    shutil.copyfile(deploy.ROOT/'supabase/migration-manifest.json',tmp_path/'supabase/migration-manifest.json')
    for name in deploy.PINS:shutil.copyfile(deploy.ROOT/'supabase/migrations'/name,directory/name)
    (directory/'209901010001_unapproved.sql').write_text('-- unapproved, never executed')
    assert len(deploy.load_migrations(tmp_path,approved_only=True))==7
    with pytest.raises(deploy.StopDeployment):deploy.load_migrations(tmp_path)
    first=next(iter(deploy.PINS));(directory/first).write_text('-- changed approved migration')
    with pytest.raises(deploy.StopDeployment):deploy.load_migrations(tmp_path,approved_only=True)


@pytest.mark.parametrize('status,rights,success',[
    ('published','approved',True),('staged','review_required',True),('published','review_required',False),
])
def test_catalogue_resume_only_publishes_when_needed_and_respects_revocation(deploy,monkeypatch,status,rights,success):
    from contextlib import nullcontext
    from types import SimpleNamespace
    import platecoach_catalog.serving as serving
    events=[]
    plan={'manifest':{'release_id':'fixture'},'counts':{'foods':2},'by_source':{'fixture':2}}
    class DB:
        def transaction(self):return nullcontext()
        def execute(self,sql,params=None):
            events.append(sql)
            if 'publisher,license_id' in sql:
                rows=[('fixture','USDA','CC0-1.0','https://fdc.nal.usda.gov/download-datasets/',
                       'https://creativecommons.org/publicdomain/zero/1.0/',rights)]
                return SimpleNamespace(fetchall=lambda:rows)
            return SimpleNamespace(fetchone=lambda:('published',) if sql.startswith('select status') else (2,))
    monkeypatch.setattr(deploy,'catalogue_status',lambda *args:{'status':status})
    monkeypatch.setattr(deploy,'verify_catalogue',lambda *args:{'foods':2})
    monkeypatch.setattr(deploy,'verify',lambda *args,**kwargs:None)
    monkeypatch.setattr(serving,'import_bundle',lambda *args,**kwargs:events.append('verify_import'))
    monkeypatch.setattr(serving,'publish_release',lambda *args:events.append('publish'))
    if success:deploy.setup_catalogue(DB(),None,plan)
    else:
        with pytest.raises(deploy.StopDeployment,match='revoked'):deploy.setup_catalogue(DB(),None,plan)
    assert ('publish' in events)==(status=='staged')
    assert any(sql.startswith('update public.food_catalog_sources') for sql in events)==(status=='staged')
