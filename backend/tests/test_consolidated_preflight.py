"""Read-only consolidated reporting and revised-baseline deployment contracts."""
from contextlib import nullcontext
import importlib
import json
from pathlib import Path
import shutil

import pytest

ROOT=Path(__file__).parents[2]


@pytest.fixture
def preflight(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT/'scripts'))
    return importlib.import_module('preflight_supabase_schema')


class Row:
    def __init__(self,value):self.value=value
    def fetchone(self):return (self.value,)


class DB:
    def transaction(self):return nullcontext()
    def execute(self,sql):
        if 'server_version_num' in sql:return Row(170012)
        return Row(None)


def arrange(preflight,monkeypatch,monitoring):
    monkeypatch.setattr(preflight,'catalog_checks',lambda *args:[{'check':'catalog_fixture','passed':True}])
    monkeypatch.setattr(preflight.deploy,'monitoring_checks',lambda *args:monitoring)
    monkeypatch.setattr(preflight.deploy,'schema_state',lambda *args:{k:[] for k in ('relations','functions','roles','constraints')})
    monkeypatch.setattr(preflight.deploy,'history',lambda *args:[])


def test_reviewed_monitoring_does_not_reintroduce_superseded_blanket_blocker(preflight,monkeypatch):
    monitoring={'blockers':[],'accepted_view_oids':[17,18],'candidate_view_oids':[17,18],'other_view_blockers':[]}
    arrange(preflight,monkeypatch,monitoring)
    report=preflight.collect(DB(),preflight.deploy.load_migrations(approved_only=True))
    assert report['read_only'] and not report['migration_execution']
    assert report['blockers']==[] and report['ready_for_schema_deployment']
    assert report['migration_compatibility']['foundation_sha256']==preflight.deploy.PINS['202611270001_secure_database_foundation.sql']
    monkeypatch.setattr('platecoach_catalog.deployment_checks.run',lambda *args:[])
    assert preflight.deploy.dependencies(DB())==170012


def test_independent_blockers_and_unavailable_evidence_collected_together(preflight,monkeypatch):
    arrange(preflight,monkeypatch,{'blockers':['anon:masking_not_proven'],'other_view_blockers':['public.unsafe']})
    monkeypatch.setattr(preflight,'catalog_checks',lambda *args:[{'check':'public_create','passed':False}])
    def unavailable(*args):raise RuntimeError('secret fixture must not appear')
    monkeypatch.setattr(preflight.deploy,'history',unavailable)
    report=preflight.collect(DB(),preflight.deploy.load_migrations(approved_only=True))
    assert {'public_create','anon:masking_not_proven','unreviewed_view:public.unsafe','supabase_migration_tracking_schema'}<=set(report['blockers'])
    assert not report['ready_for_schema_deployment']
    assert 'secret fixture' not in json.dumps(report)


@pytest.mark.parametrize('tamper',['manifest','sql'])
def test_baseline_tampering_stops_before_connection(preflight,tmp_path,tamper):
    shutil.copytree(ROOT/'supabase/migrations',tmp_path/'supabase/migrations')
    shutil.copyfile(ROOT/'supabase/migration-manifest.json',tmp_path/'supabase/migration-manifest.json')
    if tamper=='manifest':
        path=tmp_path/'supabase/migration-manifest.json'
        value=json.loads(path.read_text());value['baseline']='unreviewed'
        path.write_text(json.dumps(value))
    else:
        path=tmp_path/'supabase/migrations/202611270001_secure_database_foundation.sql'
        path.write_text(path.read_text()+'\n-- unreviewed edit\n')
    with pytest.raises(preflight.deploy.StopDeployment):preflight.deploy.load_migrations(tmp_path)
