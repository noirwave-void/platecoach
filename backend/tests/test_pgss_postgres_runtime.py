"""Opt-in PG17 contracts, actual extension and rollback-only negative mutations."""
import os
from pathlib import Path

import psycopg
from psycopg.conninfo import conninfo_to_dict
import pytest

from platecoach_catalog import pgss_guard as guard
from platecoach_catalog.postgres_validation import validate_target

ROOT = Path(__file__).parents[2]


@pytest.fixture
def db():
    dsn = os.environ.get('PLATECOACH_VALIDATION_DSN')
    if not dsn:
        pytest.skip('explicit disposable PostgreSQL DSN absent')
    validate_target(conninfo_to_dict(dsn))
    with psycopg.connect(dsn, autocommit=True) as connection:
        validate_target(connection.info.get_parameters())
        if not 170000 <= connection.info.server_version < 180000:
            pytest.skip('pg_stat_statements baseline requires PostgreSQL 17')
        if not connection.execute("select to_regclass('extensions.pg_stat_statements')").fetchone()[0]:
            pytest.skip('actual monitoring extension fixture absent')
        with connection.transaction(force_rollback=True):
            yield connection


def approved(db, name):
    return db.execute("select platecoach_private.is_reviewed_monitoring_view(%s::regclass,'platecoach_recommendation_reader')",
                      ('extensions.' + name,)).fetchone()[0]


def foundation_audit():
    source=(ROOT/'supabase/migrations/202611270001_secure_database_foundation.sql').read_text()
    # Execute the actual final migration assertion, not a test imitation.
    start=source.index('do $audit$',source.index('-- Fail closed on missing RLS'))
    return source[start:source.index('$audit$;',start)+len('$audit$;')]


@pytest.mark.parametrize('name',guard.VIEW_NAMES)
@pytest.mark.parametrize('search_path', ['public', 'extensions, public'])
def test_actual_official_definitions_and_sql_python_parity(db,name,search_path):
    db.execute('set local search_path = '+search_path)
    e=guard.inspect_definition(db,name)
    assert not guard.validate_definition(e)
    assert approved(db,name)
    # Both pretty/non-pretty deparsers, with/without visible schema qualification.
    definition=db.execute('select pg_get_viewdef(%s,false)',(e['oid'],)).fetchone()[0]
    assert guard.reviewed_view_definition(name,definition)


def test_full_foundation_audit_with_legitimate_views_and_nonvacuous_masking(db):
    db.execute(foundation_audit())
    db.execute('select 1731')  # Harmless role-owned baseline, never monitored text output.
    for role in guard.inspect_roles(db):
        assert not role['blockers']
        result=guard.runtime_masking(db,role['name'])
        assert result['masked']
        assert result['migration_role_entries_checked']>0
        assert result['info_rows_checked']==1
        assert result['unexpected_unmasked_entries']==0
    assert not db.execute("select has_function_privilege('authenticated','platecoach_private.is_reviewed_monitoring_view(oid,text)','EXECUTE')").fetchone()[0]


def test_live_shared_monitoring_checks_are_readonly_and_nonvacuous(db,monkeypatch):
    # HTTP contract is separately tested offline; no local or hosted PostgREST
    # claim is inferred from this explicitly labeled substitute.
    monkeypatch.setattr(guard,'postgrest_isolation',lambda *args:{
        'isolated':True,'reason':'test_contract_only_not_hosted_evidence'})
    with psycopg.connect(os.environ['PLATECOACH_VALIDATION_DSN'],autocommit=True) as readonly:
        with readonly.transaction():
            readonly.execute('set transaction read only')
            report=guard.evaluate(readonly,ROOT,'ublmaovyouwryajqrnwx')
            assert report['blockers']==[]
            assert len(report['accepted_view_oids'])==2
            assert len(report['runtime'])==7
            assert all(r['masked'] and r['migration_role_entries_checked']>0 for r in report['runtime'])
            assert readonly.execute('select current_user=session_user').fetchone()[0]


@pytest.mark.parametrize('mutation',[
    "create or replace view extensions.pg_stat_statements_info as select * from extensions.pg_stat_statements_info() where true",
    "create or replace view extensions.pg_stat_statements_info as select s.* from extensions.pg_stat_statements_info() s cross join public.profiles p",
    "alter extension pg_stat_statements drop view extensions.pg_stat_statements_info",
    "alter view extensions.pg_stat_statements_info owner to authenticated",
    "alter view extensions.pg_stat_statements_info set (security_barrier=true)",
    "alter function extensions.pg_stat_statements_info() security definer",
    "alter function extensions.pg_stat_statements_info() called on null input",
    "alter function extensions.pg_stat_statements_info() owner to authenticated",
    "create or replace function extensions.pg_stat_statements_info(out dealloc bigint,out stats_reset timestamptz) returns record as '$libdir/pg_stat_statements','pg_stat_statements_reset_1_11' language c strict volatile parallel safe",
])
def test_native_modified_spoofed_or_protected_monitoring_objects_rejected(db,mutation):
    db.execute(mutation)
    assert not approved(db,'pg_stat_statements_info')
    assert guard.validate_definition(guard.inspect_definition(db,'pg_stat_statements_info'))
    with pytest.raises(psycopg.errors.RaiseException,match='view/materialized view'):
        with db.transaction():db.execute(foundation_audit())


@pytest.mark.parametrize('privilege',[
    'grant pg_read_all_stats to anon',
    'grant pg_monitor to authenticated',
    'grant pg_read_all_data to platecoach_recommendation_reader',
    'create role platecoach_test_monitor_bridge nologin; grant pg_read_all_stats to platecoach_test_monitor_bridge; grant platecoach_test_monitor_bridge to anon',
    'grant execute on function extensions.pg_stat_statements_reset(oid,oid,bigint,boolean) to authenticated',
    'grant create on schema extensions to anon',
    'alter role authenticated bypassrls',
])
def test_native_inherited_privileges_and_monitoring_escalation_fail_closed(db,privilege):
    db.execute(privilege)
    assert not approved(db,'pg_stat_statements')
    assert any(r['blockers'] for r in guard.inspect_roles(db))
    with pytest.raises(psycopg.errors.RaiseException):
        with db.transaction():db.execute(foundation_audit())


@pytest.mark.parametrize('schema',['public','extensions'])
def test_arbitrary_public_view_still_blocks_actual_migration_audit(db,schema):
    db.execute(f'create view {schema}.unsafe_monitoring_copy as select * from public.workout_sessions')
    db.execute(f'grant select on {schema}.unsafe_monitoring_copy to public')
    oid=db.execute('select %s::regclass::oid',(schema+'.unsafe_monitoring_copy',)).fetchone()[0]
    assert not db.execute("select platecoach_private.is_reviewed_monitoring_view(%s,'anon')",(oid,)).fetchone()[0]
    with pytest.raises(psycopg.errors.RaiseException,match='view/materialized view'):
        with db.transaction():db.execute(foundation_audit())
    db.execute('set local role platecoach_recommendation_reader')
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with db.transaction():db.execute('select * from public.workout_sessions limit 1')
