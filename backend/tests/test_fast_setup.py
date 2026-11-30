"""Existing deployer/setup contracts; actual PostgreSQL test uses test foods only."""
from contextlib import contextmanager
import hashlib
import importlib
import json
import os
from pathlib import Path
from types import SimpleNamespace

import psycopg
from psycopg.conninfo import conninfo_to_dict
import pytest

from platecoach_catalog.postgres_validation import validate_target
from platecoach_catalog import pgss_guard
from platecoach_catalog.serving import digest
from test_serving_catalog import bundle


@pytest.fixture
def deploy(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2]/'scripts'))
    return importlib.import_module('deploy_supabase_schema')


def test_p0001_allowlist_reports_actual_assertion_without_secret_details(deploy):
    def error(message):return SimpleNamespace(sqlstate='P0001',diag=SimpleNamespace(message_primary=message))
    text='Role platecoach_nutrition_writer has a role-membership edge.'
    assert deploy.reviewed_assertion(error(text))==text
    assert 'secret' not in deploy.reviewed_assertion(error('secret connection string'))
    assert 'secret' not in deploy.reviewed_assertion(error('Role secret has a role-membership edge.'))
    assert deploy.reviewed_assertion(SimpleNamespace(sqlstate='42501')) is None


def test_actual_local_catalogue_plan_checks_every_food(deploy):
    path=deploy.ROOT/'data/serving/usda-final-v1'
    if not path.exists():pytest.skip('local USDA bundle unavailable')
    plan=deploy.catalogue_plan(path)
    assert plan['counts']=={'foods':13648,'complete':13588,'portions':36868}
    assert plan['manifest']['release_id']=='6df09e79-242a-587c-b674-ceaaba2b10ec'


def test_setup_rejects_unknown_release_before_import(deploy):
    class Result:
        def fetchone(self):return ('serving_catalog_releases',)
        def fetchall(self):return [('unexpected',{})]
    class DB:
        def execute(self,*args):return Result()
    with pytest.raises(deploy.StopDeployment,match='will not replace'):
        deploy.check_setup_state(DB(),{'manifest':{'release_id':'approved'}})


def test_setup_rejects_unreviewed_bundle_before_database_access(deploy,tmp_path):
    (tmp_path/'manifest.json').write_text(json.dumps({'release_id':'unreviewed','foods_sha256':'changed'}))
    with pytest.raises(deploy.StopDeployment,match='reviewed compact USDA snapshot'):
        deploy.catalogue_plan(tmp_path)


@pytest.mark.parametrize('confirm,security_ok',[(False,True),(True,False),(True,True)])
def test_single_command_confirmation_atomicity_and_import_order(deploy,monkeypatch,confirm,security_ok):
    events=[];tracked=False
    reviewed=deploy.load_migrations(approved_only=True)
    monkeypatch.setattr(deploy,'load_migrations',lambda *args,**kwargs:reviewed)
    class DB:
        def __enter__(self):return self
        def __exit__(self,*args):pass
        @contextmanager
        def transaction(self):
            events.append('begin')
            try:yield
            except Exception:events.append('rollback');raise
            else:events.append('commit')
        def execute(self,sql,params=None):
            if sql in [m[2] for m in deploy.load_migrations()]:events.append('migration')
            return SimpleNamespace(fetchone=lambda:(True,))
    def preflight(*args,**kwargs):
        events.append('preflight');return ('already_applied' if tracked else 'fresh','same',170012)
    def verify(*args,**kwargs):
        events.append('verify');deploy.require(security_ok,'fixture security failure')
    def track(*args):
        nonlocal tracked
        tracked=True;events.append('track')
    monkeypatch.setenv('PLATECOACH_MIGRATION_DATABASE_URL','fixture_not_a_credential')
    monkeypatch.setattr(deploy,'connection_parameters',lambda value:{})
    monkeypatch.setattr(deploy.psycopg,'connect',lambda **kwargs:DB())
    monkeypatch.setattr(deploy,'preflight',preflight)
    monkeypatch.setattr(deploy,'verify',verify)
    monkeypatch.setattr(deploy,'track',track)
    monkeypatch.setattr(deploy,'history',lambda db:[(v,) for v,_,_ in deploy.load_migrations()])
    monkeypatch.setattr(deploy,'catalogue_plan',lambda bundle:{'manifest':{'release_id':'fixture-release'}})
    monkeypatch.setattr(deploy,'check_setup_state',lambda *args:None)
    monkeypatch.setattr(deploy,'setup_catalogue',lambda *args:events.append('import_publish'))
    monkeypatch.setattr(deploy.sys.stdin,'isatty',lambda:True)
    def answer(prompt):
        events.append('confirmation')
        return f'SETUP {deploy.TARGET} BASELINE {deploy.BASELINE} IMPORT fixture-release APPROVE USDA SOURCES AND PUBLISH' if confirm else 'NO'
    monkeypatch.setattr('builtins.input',answer)
    result=deploy.main(['--setup'])
    if not confirm:
        assert result==0 and 'migration' not in events and 'import_publish' not in events
    elif not security_ok:
        assert result==2 and events.count('migration')==7 and 'rollback' in events
        assert 'track' not in events and 'import_publish' not in events
    else:
        assert result==0 and events.count('migration')==7
        assert events.index('confirmation')<events.index('migration')<events.index('verify')<events.index('track')<events.index('import_publish')
        assert 'commit' in events[events.index('track'):events.index('import_publish')]


def test_native_setup_import_publication_integrity_and_retry(deploy,tmp_path,monkeypatch):
    dsn=os.environ.get('PLATECOACH_VALIDATION_DSN')
    if not dsn:pytest.skip('explicit disposable PostgreSQL DSN absent')
    validate_target(conninfo_to_dict(dsn))
    path=tmp_path/'setup';bundle(path)
    manifest=json.loads((path/'manifest.json').read_text())
    rows=[json.loads(line) for line in (path/'foods.jsonl').read_text().splitlines()]
    plan={'manifest':manifest,'counts':{'foods':2,'complete':0,'portions':0},'by_source':{'fixture':2},
          'rows_sha256':hashlib.sha256(''.join(digest(row) for row in rows).encode()).hexdigest()}
    monkeypatch.setattr(pgss_guard,'postgrest_isolation',lambda *args:{'isolated':True,'reason':'local HTTP contract fixture only'})
    with psycopg.connect(dsn,autocommit=True) as db:
        validate_target(db.info.get_parameters())
        deploy.setup_catalogue(db,path,plan)
        deploy.setup_catalogue(db,path,plan)
        assert deploy.verify_catalogue(db,plan)['foods']==2


def test_native_admin_edges_remain_noninheriting_and_deny_untrusted_members(deploy):
    dsn=os.environ.get('PLATECOACH_VALIDATION_DSN')
    if not dsn:pytest.skip('explicit disposable PostgreSQL DSN absent')
    validate_target(conninfo_to_dict(dsn))
    with psycopg.connect(dsn,autocommit=True) as db:
        validate_target(db.info.get_parameters())
        with db.transaction(force_rollback=True):
            rows=db.execute('''select m.inherit_option,platecoach_private.is_runtime_admin_edge(m.roleid,m.member,m.grantor,m.inherit_option)
                from pg_auth_members m join pg_roles p on p.oid=m.roleid
                where p.rolname='platecoach_recommendation_reader' ''').fetchall()
            assert all(not inherit and approved for inherit,approved in rows)
            db.execute('grant platecoach_recommendation_reader to anon with inherit false')
            assert not db.execute('''select platecoach_private.is_runtime_admin_edge(m.roleid,m.member,m.grantor,m.inherit_option)
                from pg_auth_members m where m.roleid='platecoach_recommendation_reader'::regrole and m.member='anon'::regrole''').fetchone()[0]
        # Actual tracking DDL/history/hash ledger share a transaction and leave
        # no partial ledger on rollback. Previous synthetic data are preserved.
        with db.transaction(force_rollback=True):
            migrations=deploy.load_migrations();deploy.track(db,migrations)
            assert deploy.history(db)==[(v,) for v,_,_ in migrations]
            assert db.execute('select version,name,sha256 from platecoach_migrations.applied order by version').fetchall()==[
                (v,n,deploy.PINS[n]) for v,n,_ in migrations]
            assert not db.execute("select has_schema_privilege('authenticated','platecoach_migrations','USAGE')").fetchone()[0]
        assert db.execute("select to_regclass('platecoach_migrations.applied')").fetchone()[0] is None
