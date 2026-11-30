"""Offline catalog graph fixtures; no connections, view execution or grants."""
import json
import pytest
from platecoach_catalog import view_audit as audit


def node(schema='extensions',name='platform_stats',kind='v',**changes):
    return {'schema':schema,'name':name,'kind':kind,'owner':'supabase_admin',
            'security_invoker':False,'extension':'example_extension',**changes}


@pytest.mark.parametrize('nodes,functions,truncated,status',[
    ([node(),node('public','workout_sessions','r')],[],False,'blocked_protected_dependency'),
    ([node(),node('auth','users','r')],[],False,'blocked_protected_dependency'),
    ([node(),node('public','meal_items','r',security_invoker=True)],[],False,'blocked_protected_dependency'),
    ([node()],[],True,'blocked_incomplete_dependency_evidence'),
    ([node(kind='m')],[],False,'blocked_materialized_snapshot_requires_review'),
    ([node()],[{'name':'dynamic_lookup','security_definer':True}],False,'blocked_function_access_not_proven_safe'),
    ([node(),node('storage','objects','r')],[],False,'blocked_non_system_data_dependency'),
    ([node(),node('pg_catalog','pg_class','r')],[],False,'review_required_catalog_only_not_proof_of_safe_exposure'),
])
def test_no_schema_owner_extension_or_invoker_blanket_exception(nodes,functions,truncated,status):
    assert audit.classify(nodes,functions,truncated)['status']==status


def test_transitive_graph_preserves_protected_path_and_cycle(monkeypatch):
    nodes={1:node(name='top',oid=1),2:node('public','middle',oid=2),3:node('public','weight_logs','r',oid=3)}
    monkeypatch.setattr(audit,'relation',lambda db,oid,root_owner=None:nodes[oid])
    class Result:
        def __init__(self,rows):self.rows=rows
        def fetchall(self):return self.rows
    class DB:
        def execute(self,sql,params=()):
            assert sql.lstrip().lower().startswith('select')
            if 'aclexplode' in sql:return Result([(1,)])
            if 'select distinct d.refobjid' in sql:return Result({1:[(2,)],2:[(1,),(3,)]}.get(params[0],[]))
            if 'select distinct p.oid' in sql:return Result([])
            raise AssertionError('Unexpected query')
    report=audit.collect_public_view_findings(DB())
    assert report[0]['classification']['status']=='blocked_protected_dependency'
    assert any(e['path_names']==['extensions.top','public.middle','public.weight_logs'] for e in report[0]['dependency_edges'])
    assert report[0]['exception_applied'] is False


def test_definition_redacts_literals_without_backslash_quote_leak():
    sql="SELECT 'ending\\', 'SECRET', $$DOLLARSECRET$$, E'ESCAPED\\\\SECRET';"
    redacted=audit.redact_definition(sql)
    assert 'SECRET' not in redacted and 'ending' not in redacted
    assert 'SELECT' in redacted
    assert 'public.table_name' in audit.redact_definition("select 'secret' from public.table_name")


def test_recorded_function_dependency_cannot_hide_protected_table(monkeypatch):
    nodes={1:node(oid=1),3:node('public','workout_sessions','r',oid=3)}
    monkeypatch.setattr(audit,'relation',lambda db,oid,root_owner=None:nodes[oid])
    class Result:
        def __init__(self,rows):self.rows=rows
        def fetchall(self):return self.rows
    class DB:
        def execute(self,sql,params=()):
            assert sql.lstrip().lower().startswith('select')
            if 'aclexplode' in sql:return Result([(1,)])
            if 'select distinct d.refobjid' in sql:return Result([])
            if 'select distinct p.oid' in sql:return Result([(50,'public','hidden_reader','',True,'sql','v',None,'supabase_admin')])
            if "classid='pg_proc'" in sql:return Result([(3,)])
            raise AssertionError('Unexpected query')
    finding=audit.collect_public_view_findings(DB())[0]
    assert finding['classification']['status']=='blocked_protected_dependency'
    assert finding['dependency_edges'][0]['via_function']=='public.hidden_reader'


def test_report_masks_known_passwords_even_in_identifiers_and_remains_json():
    password='p@ss"\\word'
    from psycopg.conninfo import make_conninfo
    dsn=make_conninfo(host='example',password=password)
    finding={'view':node(name=password),'definition_literals_redacted':audit.redact_definition("select 'OTHER_SECRET'")}
    report=audit.render_report([finding],dsn)
    loaded=json.loads(report)
    assert password not in loaded['findings'][0]['view']['name']
    assert 'OTHER_SECRET' not in report and dsn not in report
    assert loaded['deployment_allowed'] is False


def test_empty_view_findings_do_not_certify_deployment():
    assert json.loads(audit.render_report([]))['deployment_allowed'] is None


def test_security_invoker_option_boolean_spellings_and_default():
    assert not audit.security_invoker(None)
    assert not audit.security_invoker(['security_invoker=false'])
    assert audit.security_invoker(['security_invoker=on'])
    assert audit.security_invoker(['security_invoker=true'])
