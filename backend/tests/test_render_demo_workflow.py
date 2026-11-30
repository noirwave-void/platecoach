"""Credential-safe, exact-service deployment contracts; no hosted connections."""
import importlib
from pathlib import Path
from types import SimpleNamespace
import pytest

@pytest.fixture
def deploy(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2]/'scripts'))
    return importlib.import_module('deploy_supabase_schema')

def service(deploy,**changes):
    return {'id':deploy.RENDER_DEMO_SERVICE,'name':'platecoach-api','type':'web_service',
            'branch':'fresh-main','repo':'https://github.com/noirwave-void/platecoach',
            'serviceDetails':{'plan':'free'},**changes}

@pytest.mark.parametrize('applied,resume_only',[(False,False),(True,False),(True,True)])
@pytest.mark.parametrize('custom_ca',[False,True])
def test_private_configuration_tracks_only_demo_and_reuses_existing_password(deploy,monkeypatch,capsys,applied,resume_only,custom_ca,tmp_path):
    import requests,psycopg
    from platecoach_api import runtime_db,hosted_demo
    password='private-demo-password-32-characters';token='private-render-key'
    dsn=f'host=db.{deploy.TARGET}.supabase.co dbname=postgres user=postgres password=private-admin-secret'
    if custom_ca:
        ca=tmp_path/'root.crt';ca.write_bytes(Path(requests.certs.where()).read_bytes())
        monkeypatch.setenv('PLATECOACH_MIGRATION_CA_FILE',str(ca))
    for variable in ('PLATECOACH_MIGRATION_DATABASE_URL','PLATECOACH_DEMO_DATABASE_URL','RENDER_API_KEY','PGOPTIONS','PGHOSTADDR','PGSERVICE'):
        monkeypatch.delenv(variable,raising=False)
    monkeypatch.setattr(deploy.sys,'stdin',SimpleNamespace(isatty=lambda:True))
    inputs=iter(([f'db.{deploy.TARGET}.supabase.co',password,token] if resume_only else [dsn,token,password]+([] if applied else [password])))
    if resume_only:
        monkeypatch.setattr(deploy,'read_migration_connection',lambda:pytest.fail('Restricted resume must never request administrative credentials'))
    monkeypatch.setattr('getpass.getpass',lambda prompt:next(inputs))
    monkeypatch.setattr('builtins.input',lambda prompt:f'CONNECT DEMO {deploy.TARGET} TO RENDER {deploy.RENDER_DEMO_SERVICE}')
    class Transaction:
        def __enter__(self):return self
        def __exit__(self,*args):pass
    class DB(Transaction):
        pgconn=SimpleNamespace(encrypt_password=lambda *a:b'SCRAM-SHA-256$fixture-verifier')
        def __init__(self):self.calls=[]
        def transaction(self):return Transaction()
        def execute(self,statement,params=None):
            self.calls.append((str(statement),params));return SimpleNamespace(fetchone=lambda:(True,))
    db=DB();connections=[]
    def connect(**kwargs):connections.append(kwargs);return db
    monkeypatch.setattr(psycopg,'connect',connect)
    baseline_reads=iter([True,True] if applied else [False,False,True])
    monkeypatch.setattr(deploy,'demo_baseline',lambda *a:next(baseline_reads))
    monkeypatch.setattr(deploy,'verify_demo_schema',lambda *a:None)
    monkeypatch.setattr(deploy,'schema_state',lambda *a:{'fixture':True})
    pool=SimpleNamespace(open=lambda:None,wait=lambda **k:None,close=lambda:None)
    monkeypatch.setattr(runtime_db,'create_runtime_pool',lambda purpose:pool)
    monkeypatch.setattr(hosted_demo,'load_hosted_foods',lambda p:([{}]*13588,13648))
    monkeypatch.setattr(hosted_demo,'validate_runtime',lambda db:None)
    transferred=[]
    monkeypatch.setattr(requests,'get',lambda *a,**k:SimpleNamespace(status_code=200,json=lambda:service(deploy)))
    monkeypatch.setattr(requests,'put',lambda url,**k:transferred.append((url,k)) or SimpleNamespace(status_code=200))
    monkeypatch.setattr(requests,'post',lambda *a,**k:SimpleNamespace(status_code=201))
    assert deploy.configure_render_demo(resume_only=resume_only)==0
    if resume_only:assert all(c['user']=='platecoach_demo_runtime' for c in connections)
    assert transferred[0][0].endswith('/'+deploy.RENDER_DEMO_SERVICE+'/env-vars/PLATECOACH_DEMO_DATABASE_URL')
    runtime=transferred[0][1]['json']['value']
    assert 'user=platecoach_demo_runtime' in runtime and password in runtime and 'sslmode=verify-full' in runtime
    assert 'sslrootcert=system' in runtime
    if custom_ca:
        assert connections[-1]['sslrootcert']==str(ca)
        assert transferred[1][0].endswith('/PLATECOACH_DEMO_CA_PEM')
        assert transferred[1][1]['json']['value']==ca.read_text()
        assert str(ca) not in runtime
    assert not deploy.os.environ.get('PLATECOACH_DEMO_DATABASE_URL')
    text=capsys.readouterr().out
    assert all(secret not in text for secret in (dsn,password,token,'private-admin-secret',runtime))
    statements=[q for q,_ in db.calls]
    if applied:
        assert not any('alter role' in q.lower() or 'insert into' in q.lower() for q in statements)
    else:
        assert "set local createrole_self_grant='set'" in statements
        assert sum(q.startswith('insert into platecoach_migrations.applied') for q in statements)==1
        assert any(params and params[0]=='202611300001' for q,params in db.calls if q.startswith('insert into platecoach_migrations.applied'))
        assert not any(password in q for q in statements)
        assert not any('alter role platecoach_nutrition_writer' in q or 'alter role platecoach_recommendation_reader' in q for q in statements)

@pytest.mark.parametrize('changes',[{'id':'srv-unrelated'},{'branch':'vercel-deploy'},
    {'repo':'https://github.com/other/repository'},{'serviceDetails':{'plan':'starter'}}])
def test_wrong_service_or_paid_plan_stops_before_any_database_connection(deploy,monkeypatch,changes,capsys):
    import requests,psycopg
    monkeypatch.setattr(deploy.sys,'stdin',SimpleNamespace(isatty=lambda:True))
    monkeypatch.setenv('PLATECOACH_MIGRATION_DATABASE_URL',f'host=db.{deploy.TARGET}.supabase.co dbname=postgres user=postgres password=private-admin')
    monkeypatch.setenv('RENDER_API_KEY','private-render-key')
    monkeypatch.setattr(requests,'get',lambda *a,**k:SimpleNamespace(status_code=200,json=lambda:service(deploy,**changes)))
    def forbidden(**kwargs):pytest.fail('Unexpected database connection before service validation')
    monkeypatch.setattr(psycopg,'connect',forbidden)
    assert deploy.configure_render_demo()==2
    assert 'identity, source or free plan differs' in capsys.readouterr().out

def test_redirected_input_is_rejected_before_credentials_or_network(deploy,monkeypatch,capsys):
    monkeypatch.setattr(deploy.sys,'stdin',SimpleNamespace(isatty=lambda:False))
    def forbidden(*a,**k):pytest.fail('Credentials must only be requested privately')
    monkeypatch.setattr('getpass.getpass',forbidden)
    assert deploy.configure_render_demo()==2
    assert 'interactive terminal' in capsys.readouterr().out


def test_separate_fields_preserve_password_characters_without_uri_encoding(deploy,monkeypatch,capsys):
    monkeypatch.delenv('PLATECOACH_MIGRATION_DATABASE_URL',raising=False)
    password="raw @:#%/ ' \\ password "
    inputs=iter(['','aws-1-ap-south-1.pooler.supabase.com',password])
    monkeypatch.setattr('getpass.getpass',lambda prompt:next(inputs))
    params=deploy.read_migration_connection()
    assert params['password']==password
    assert params['user']=='postgres.'+deploy.TARGET
    assert params['port']=='5432' and params['sslmode']=='verify-full'
    assert password not in capsys.readouterr().out


@pytest.mark.parametrize('bad_input',['\\','PLATECOACH_MIGRATION_DATABASE_URL',
    'https://ublmaovyouwryajqrnwx.supabase.co','sb_publishable_fixture',
    '$env:PLATECOACH_MIGRATION_DATABASE_URL = private-value',
    'postgresql://postgres:private%bad%value@invalid'])
def test_invalid_input_retries_privately_without_echo_or_network(deploy,monkeypatch,capsys,bad_input):
    import psycopg
    monkeypatch.delenv('PLATECOACH_MIGRATION_DATABASE_URL',raising=False)
    inputs=iter([bad_input,'details',f'db.{deploy.TARGET}.supabase.co','private-password'])
    monkeypatch.setattr('getpass.getpass',lambda prompt:next(inputs))
    monkeypatch.setattr(psycopg,'connect',lambda **kwargs:pytest.fail('Input validation must not connect'))
    assert deploy.read_migration_connection()['password']=='private-password'
    output=capsys.readouterr().out
    assert bad_input not in output and 'private-password' not in output


def test_literal_outer_quotes_and_whitespace_are_normalized(deploy,monkeypatch,capsys):
    value=f'postgresql://postgres:encoded%40password@db.{deploy.TARGET}.supabase.co:5432/postgres'
    monkeypatch.setenv('PLATECOACH_MIGRATION_DATABASE_URL','  "'+value+'"\r\n')
    monkeypatch.setattr('getpass.getpass',lambda prompt:pytest.fail('Valid configured value should be reused'))
    assert deploy.read_migration_connection()['password']=='encoded@password'
    assert value not in capsys.readouterr().out


def test_missing_password_retries_with_fields_and_invalid_environment_is_not_echoed(deploy,monkeypatch,capsys):
    monkeypatch.setenv('PLATECOACH_MIGRATION_DATABASE_URL',f'postgresql://postgres@db.{deploy.TARGET}.supabase.co/postgres')
    inputs=iter(['',f'db.{deploy.TARGET}.supabase.co','private raw @ password'])
    monkeypatch.setattr('getpass.getpass',lambda prompt:next(inputs))
    assert deploy.read_migration_connection()['password']=='private raw @ password'
    output=capsys.readouterr().out
    assert 'no database password' in output and 'private raw @ password' not in output


@pytest.mark.parametrize('status',[401,403,404,402,429,500,302])
def test_render_errors_only_emit_status_and_fixed_hints(deploy,status):
    response=SimpleNamespace(status_code=status,text='private-token-and-server-details')
    message=deploy.render_http_failure(response,'service lookup')
    assert f'HTTP {status}' in message and 'private-token' not in message


def test_render_permission_failure_retries_key_only_without_database_access(deploy,monkeypatch,capsys):
    import requests,psycopg
    monkeypatch.setattr(deploy.sys,'stdin',SimpleNamespace(isatty=lambda:True))
    monkeypatch.setattr(deploy,'read_migration_connection',lambda:{'password':'private-db'})
    monkeypatch.setenv('RENDER_API_KEY','  Bearer private-first-key  ')
    inputs=iter(['private-second-key','private-third-key'])
    monkeypatch.setattr('getpass.getpass',lambda prompt:next(inputs))
    calls=[]
    def denied(url,**kwargs):
        calls.append(kwargs);return SimpleNamespace(status_code=403,text='private-response')
    monkeypatch.setattr(requests,'get',denied)
    monkeypatch.setattr(psycopg,'connect',lambda **kw:pytest.fail('Must not connect before Render verification'))
    assert deploy.configure_render_demo()==2 and len(calls)==3
    assert calls[0]['headers']['Authorization']=='Bearer private-first-key'
    assert all(c['allow_redirects'] is False for c in calls)
    output=capsys.readouterr().out
    assert 'HTTP 403' in output and 'Services Read' in output
    assert all(secret not in output for secret in ('private-db','private-first-key','private-second-key','private-third-key','private-response'))


def test_explicit_local_ca_preserves_hostname_verification(deploy,monkeypatch,tmp_path):
    ca=tmp_path/'trusted-root.crt';ca.write_text('fixture certificate path; no network test')
    monkeypatch.setenv('PLATECOACH_MIGRATION_CA_FILE',str(ca))
    monkeypatch.setenv('PLATECOACH_MIGRATION_DATABASE_URL',f'host=db.{deploy.TARGET}.supabase.co dbname=postgres user=postgres password=fixture')
    params=deploy.read_migration_connection()
    assert params['sslmode']=='verify-full' and params['sslrootcert']==str(ca)
