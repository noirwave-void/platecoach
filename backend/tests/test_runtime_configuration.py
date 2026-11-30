import importlib
from pathlib import Path
import pytest


@pytest.fixture
def deploy(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2]/'scripts'))
    return importlib.import_module('deploy_supabase_schema')


def test_child_never_inherits_admin_or_experimental_credentials(deploy,monkeypatch):
    monkeypatch.setenv('PLATECOACH_MIGRATION_DATABASE_URL','admin_secret')
    monkeypatch.setenv('PGPASSWORD','admin_secret')
    monkeypatch.setenv('PLATECOACH_PREFERENCE_DATABASE_URL','beta_secret')
    monkeypatch.setenv('SUPABASE_SERVICE_ROLE_KEY','service_secret')
    roles={'platecoach_nutrition_writer':'nutrition_fixture','platecoach_recommendation_reader':'reader_fixture'}
    child=deploy.runtime_child_environment({'host':'aws-0-fixture.pooler.supabase.com','port':'5432','dbname':'postgres',
        'user':'postgres.'+deploy.TARGET,'password':'admin_secret'},roles,'sb_publishable_fixture')
    assert not any(k in child for k in ('PLATECOACH_MIGRATION_DATABASE_URL','PGPASSWORD','PLATECOACH_PREFERENCE_DATABASE_URL','SUPABASE_SERVICE_ROLE_KEY'))
    from psycopg.conninfo import conninfo_to_dict
    assert conninfo_to_dict(child['PLATECOACH_NUTRITION_DATABASE_URL'])['user']=='platecoach_nutrition_writer.'+deploy.TARGET
    assert conninfo_to_dict(child['PLATECOACH_RECOMMENDATION_DATABASE_URL'])['password']=='reader_fixture'
    assert child['SUPABASE_JWT_ISSUER'].endswith('/auth/v1')
    assert 'admin_secret' not in str(child)


def test_interactive_configuration_requires_a_tty_and_does_not_echo_errors(deploy,monkeypatch,capsys):
    monkeypatch.setattr(deploy.sys.stdin,'isatty',lambda:False)
    assert deploy.configure_runtime()==2
    assert 'Traceback' not in capsys.readouterr().out


def test_resume_hosted_tests_reuses_passwords_without_rotation(deploy,monkeypatch):
    calls=[]
    monkeypatch.setattr(deploy,'configure_runtime',lambda **kwargs:calls.append(kwargs) or 0)
    assert deploy.main(['--resume-hosted-tests'])==0
    assert calls==[{'rotate':False,'test_hosted':True}]


@pytest.mark.parametrize('key,connection_fails', [('not-a-key',False),('  sb_publishable_fixture  ',True)])
def test_key_and_connection_failure_are_distinguished_without_secret_output(deploy,monkeypatch,capsys,key,connection_fails):
    import psycopg
    monkeypatch.setattr(deploy.sys.stdin,'isatty',lambda:True)
    monkeypatch.setenv('PLATECOACH_MIGRATION_DATABASE_URL','secret_fixture')
    monkeypatch.setenv('SUPABASE_PUBLISHABLE_KEY',key)
    monkeypatch.setattr(deploy,'connection_parameters',lambda value:{})
    monkeypatch.setattr(deploy,'load_migrations',lambda **kwargs:[])
    def connect(**kwargs):raise psycopg.OperationalError('password authentication failed secret_fixture')
    monkeypatch.setattr(deploy.psycopg,'connect',connect)
    assert deploy.configure_runtime()==2
    output=capsys.readouterr().out
    assert 'secret_fixture' not in output and 'No runtime password rotation committed' in output
    assert ('administrative connection' if connection_fails else 'publishable key validation') in output


def test_restart_waits_for_listener_release_after_process_exit(deploy,monkeypatch):
    events=[]
    class Process:
        def poll(self):return None
        def terminate(self):events.append('terminate')
        def send_signal(self,value):events.append('signal')
        def wait(self,timeout):events.append('wait');return 0
    ports=iter([True,True,False])
    monkeypatch.setattr(deploy,'runtime_port_open',lambda:next(ports))
    import time
    monkeypatch.setattr(time,'sleep',lambda delay:events.append('listener wait'))
    deploy.stop_runtime(Process())
    assert events[-2:]==['listener wait','listener wait']
    assert events.index('wait')<events.index('listener wait')


def test_restart_refuses_listener_that_does_not_release(deploy,monkeypatch):
    class Exited:
        def poll(self):return 0
    monkeypatch.setattr(deploy,'runtime_port_open',lambda:True)
    with pytest.raises(deploy.StopDeployment,match='replacement not started'):
        deploy.stop_runtime(Exited(),timeout=0)


def test_contents_reject_another_owner_even_on_successful_response(deploy):
    with pytest.raises(deploy.StopDeployment,match='contents failed isolation'):
        deploy.assert_owner_rows([{'user_id':'other'}],'owner','weight')
    deploy.assert_owner_rows([{'user_id':'owner'}],'owner','weight')


def test_cleanup_requires_two_verified_subjects_before_connection(deploy,monkeypatch):
    monkeypatch.setattr(deploy.psycopg,'connect',lambda **kwargs:pytest.fail('must not connect'))
    subject='11111111-1111-1111-1111-111111111111'
    with pytest.raises(deploy.StopDeployment):deploy.cleanup_hosted_fixtures({},[subject,subject])


@pytest.mark.parametrize('existing', [False,True])
def test_reconcile_missing_setup_then_reuse_without_duplicate_writes(deploy,existing):
    from copy import deepcopy
    subject='11111111-1111-1111-1111-111111111111'
    initial={'user_id':subject,'age':42,'height_cm':182,'weight_kg':81,'sex':'female',
        'activity_id':'preserve_activity','goal_id':'gain','time_zone':None,'target_weight_kg':85}
    state={'profile':[initial] if existing else [],'goals':[],'weights':[]};writes=[]
    def call(method,path,token,body=None):
        key='profile' if path=='/v1/profile' else 'goals' if path.startswith('/v1/goals') else 'weights'
        if method!='GET':
            writes.append((method,path,deepcopy(body)))
            if key=='profile':
                row={**(state[key][0] if state[key] else {}),**body,'user_id':subject,
                    'adult_eligibility_attested_at':'2026-11-30T00:00:00Z',
                    'adult_eligibility_attestation_version':body['attestation_version']}
                state[key]=[row]
            else:state[key]=[{'id':key,'user_id':subject,**body}]
        return deepcopy(state[key])
    first=deploy.reconcile_test_fixtures(call,'private_token',subject)
    assert len(writes)==3
    if existing:
        saved=state['profile'][0]
        assert saved['age']==42 and saved['activity_id']=='preserve_activity'
        assert saved['target_weight_kg']==85 and saved['goal_id']=='gain'
        assert writes[0][2]['time_zone']=='UTC'
    assert deploy.reconcile_test_fixtures(call,'private_token',subject)==first
    assert len(writes)==3


def test_fixture_reconciliation_rejects_foreign_profile_before_writing(deploy):
    def call(method,path,token,body=None):
        assert method=='GET'
        return [{'user_id':'foreign'}]
    with pytest.raises(deploy.StopDeployment,match='contents failed isolation'):
        deploy.reconcile_test_fixtures(call,'private_token','owner')
