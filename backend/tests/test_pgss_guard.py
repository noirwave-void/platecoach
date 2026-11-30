import copy
from contextlib import nullcontext
import io
from pathlib import Path
import urllib.error
import pytest
from platecoach_catalog import pgss_guard as guard
from platecoach_catalog import deployment_checks


def evidence(name='pg_stat_statements'):
    spec=guard.EXPECTED[name]
    return {'oid':123,'schema':'extensions','name':name,'kind':'v','owner':'postgres','extension_owner':'postgres',
            'extension':'pg_stat_statements','version':'1.11','member':True,'extension_schema':'extensions',
            'server_version_num':170012,'reloptions':None,'relation_dependency_count':0,'function_count':1,
            'columns':list(zip(spec['names'],spec['types'])),
            'definition':'SELECT '+','.join(name+'.'+c for c in spec['names'])+' FROM extensions.'+name+
            '('+('true' if name=='pg_stat_statements' else '')+') '+name+';',
            'function':{'schema':'extensions','name':name,'owner':'postgres','extension':'pg_stat_statements',
                'version':'1.11','member':True,'language':'c','security_definer':False,'binary':'$libdir/pg_stat_statements',
                'symbol':spec['symbol'],'strict':True,'volatility':'v','parallel':'s','setof':spec['setof'],
                'return_type':'record','inputs':spec['inputs'],'all_types':spec['inputs']+spec['types'],
                'argnames':spec['argnames'],'modes':spec['modes'],'defaults':0,'config':None}}


@pytest.mark.parametrize('name',guard.VIEW_NAMES)
def test_exact_official_extension_objects(name):
    e=evidence(name)
    assert guard.validate_definition(e)==[]


@pytest.mark.parametrize('name',guard.VIEW_NAMES)
def test_pg17_deparser_unqualified_projection_and_identifier_boundaries(name):
    e=evidence(name)
    original=e['definition']
    # SELECT * from the official installation is deparsed this way on PG17.12.
    e['definition']=original.replace('SELECT '+name+'.','SELECT ').replace(','+name+'.',',')
    assert guard.validate_definition(e)==[]
    assert guard.reviewed_view_definition(name,e['definition'].replace('SELECT','select'))
    assert guard.reviewed_view_definition(name,e['definition'].replace('SELECT',' SELECT\n'))
    assert not guard.reviewed_view_definition(name,e['definition'].replace('SELECT ','SELECT',1))
    assert not guard.reviewed_view_definition(name,e['definition'].replace(' FROM ','FROM',1))
    assert not guard.reviewed_view_definition(name,e['definition'].replace(guard.EXPECTED[name]['names'][0], '"UNEXPECTED"',1))
    assert not guard.reviewed_view_definition(name,e['definition'].replace(' FROM ', ' /*hidden*/ FROM ',1))
    assert not guard.reviewed_view_definition(name,e['definition'].replace(' FROM ', " ||'hidden' FROM ",1))
    quoted=e['definition'].replace(guard.EXPECTED[name]['names'][0], '"'+guard.EXPECTED[name]['names'][0]+'"',1)
    assert guard.reviewed_view_definition(name,quoted)
    assert not guard.reviewed_view_definition(name,e['definition'].replace('SELECT','"select"',1))
    e['definition']=e['definition'].rstrip(';')+'('+','.join(guard.EXPECTED[name]['names'])+');'
    assert guard.validate_definition(e)==[]


@pytest.mark.parametrize('field,value',[
    ('schema','public'),('name','app_view'),('owner','supabase_admin'),('extension_owner','attacker'),
    ('member',False),('extension','spoofed_pg_stat_statements'),('version','1.12'),('extension_schema','public'),
    ('reloptions',['security_invoker=true']),('server_version_num',180000),('relation_dependency_count',1),
    ('function_count',2),('columns',[]),('definition','select * from public.workout_sessions'),
])
def test_drift_spoof_and_protected_dependencies_never_accepted(field,value):
    e=evidence();e[field]=value
    assert guard.validate_definition(e)


@pytest.mark.parametrize('field,value',[
    ('language','sql'),('security_definer',True),('binary','attacker_library'),('symbol','pg_stat_statements'),
    ('owner','attacker'),('member',False),('argnames',['renamed']),('inputs',[]),('all_types',[]),
    ('parallel','u'),('strict',False),('config',['role=postgres']),
])
def test_function_replacement_and_signature_drift_rejected(field,value):
    e=copy.deepcopy(evidence());e['function'][field]=value
    assert 'pgss_function_mismatch' in guard.validate_definition(e)


def test_nontrivial_view_expression_cannot_pass_normalization():
    e=evidence()
    for extra in (' WHERE true',' JOIN public.meals ON true',' UNION SELECT 1','; SELECT 1'):
        assert not guard.reviewed_view_definition(e['name'],e['definition'].rstrip(';')+extra)


@pytest.mark.parametrize('parent',['pg_read_all_stats','pg_monitor','pg_read_all_data','supabase_admin','postgres','service_role','pg_execute_server_program'])
def test_unauthorized_monitoring_memberships_rejected(parent):
    assert guard.role_blockers({'name':'anon','flags':[False]*5,'parents':[parent],'reset_execute':False})


def test_no_vacuous_runtime_success_or_role_assumption_bypass():
    class Denied(Exception):sqlstate='42501'
    class Row:
        def __init__(self,row):self.row=row
        def fetchone(self):return self.row
    class DB:
        def __init__(self,counts=(2,0,2),assume_denied=False,query_denied=False):
            self.counts=counts;self.assume_denied=assume_denied;self.query_denied=query_denied;self.resets=0
        def transaction(self):return nullcontext()
        def execute(self,sql,params=None):
            if not isinstance(sql,str):
                if self.assume_denied:raise Denied()
            elif sql=='reset role':self.resets+=1
            elif 'count(*)' in sql:
                if self.query_denied:raise Denied()
                if 'pg_stat_statements_info' in sql:return Row((1,))
                return Row(self.counts)
    assert guard.runtime_masking(DB(),'anon')['masked']
    assert not guard.runtime_masking(DB((0,0,0)),'anon')['masked']
    assert not guard.runtime_masking(DB((2,1,2)),'anon')['masked']
    assert not guard.runtime_masking(DB((2,0,0)),'anon')['masked']
    assert guard.runtime_masking(DB(query_denied=True),'anon')['monitoring_access_denied']
    with pytest.raises(Denied):guard.runtime_masking(DB(assume_denied=True),'anon')


@pytest.mark.parametrize('status,code,expected',[(406,'PGRST106',True),(401,'PGRST301',False),(404,'PGRST205',False)])
def test_postgrest_profile_probe_only_accepts_explicit_schema_rejection(monkeypatch,status,code,expected):
    class Row:
        def fetchall(self):return []
        def fetchone(self):return (None,)
    class DB:
        def execute(self,*args):return Row()
    class Opener:
        def open(self,request,timeout):
            assert request.get_header('Accept-profile')=='extensions'
            assert '__platecoach_schema_probe__' in request.full_url
            assert 'query' not in request.full_url
            raise urllib.error.HTTPError(request.full_url,status,'ignored',None,io.BytesIO(('{"code":"'+code+'"}').encode()))
    monkeypatch.setattr(guard,'api_key',lambda root:'sb_publishable_fixture')
    monkeypatch.setattr(guard.urllib.request,'build_opener',lambda *args:Opener())
    assert guard.postgrest_isolation(DB(),Path('.'),'ublmaovyouwryajqrnwx')['isolated']==expected


def test_consolidated_catalog_checks_continue_after_independent_errors(monkeypatch):
    monkeypatch.setattr(deployment_checks,'definitions',lambda schemas:[('one','select 0',(),''),('two','select failure',(),''),('three','select 1',(),'')])
    class Row:
        def __init__(self,val):self.val=val
        def fetchone(self):return (self.val,)
    class DB:
        def transaction(self):return nullcontext()
        def execute(self,sql,params=None):
            if sql=='select failure':raise ValueError('SECRET must not print')
            return Row(sql=='select 1')
    results=deployment_checks.run(DB(),set())
    assert [r['passed'] for r in results[:3]]==[False,False,True]
    assert 'SECRET' not in str(results)


def test_api_role_flags_and_schema_mutation_cannot_be_whitelisted():
    safe={'name':'authenticated','flags':[False]*5,'parents':[],'reset_execute':False}
    assert guard.role_blockers(safe)==[]
    assert guard.role_blockers({**safe,'flags':[True,False,False,False,False]})
    assert guard.role_blockers({**safe,'can_create_in_extensions':True})
    assert guard.role_blockers({**safe,'reset_execute':True})


def test_immutable_migration_hashes_and_both_deployment_verification_paths():
    import importlib.util
    root=Path(__file__).parents[2]
    spec=importlib.util.spec_from_file_location('deploy_for_offline_tests',root/'scripts/deploy_supabase_schema.py')
    deployment=importlib.util.module_from_spec(spec);spec.loader.exec_module(deployment)
    assert len(deployment.load_migrations(approved_only=True))==7
    import inspect
    assert 'monitoring_checks(db)' in inspect.getsource(deployment.dependencies)
    assert 'monitoring_checks(db)' in inspect.getsource(deployment.verify)
    assert "readable-set(monitoring['accepted_view_oids'])" in inspect.getsource(deployment.verify)
    original=(root/'supabase/migrations/202611270001_secure_database_foundation.sql').read_text()
    assert "c.relkind in ('v','m')" in original
    assert 'has_table_privilege(service_role_name, c.oid, \'SELECT\')' in original
    assert 'and not platecoach_private.is_reviewed_monitoring_view(c.oid, service_role_name)' in original


def test_original_migration_audit_evidence_and_revised_manifest():
    import hashlib,json
    root=Path(__file__).parents[2]
    manifest=json.loads((root/'supabase/migration-manifest.json').read_text())
    archived=manifest['superseded_foundation']
    assert hashlib.sha256((root/'supabase'/archived['file']).read_bytes()).hexdigest()==archived['sha256']
    assert archived['sha256']=='8599c2723f25bf1433f6991261b3633fb2baec20615637f2b143a54b04c35760'
    assert archived['sha256']!=manifest['migrations']['202611270001_secure_database_foundation.sql']
    assert len(manifest['migrations'])==7
    assert manifest['postgres_major']==17
