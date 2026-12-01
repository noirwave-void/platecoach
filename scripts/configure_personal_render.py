"""One private, interactive step: additive profile/meal adapter and restricted free Render runtime.

Does not rotate passwords, replay migrations, ingest foods or alter sample storage.
"""
import getpass
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import socket
import sys
import time

import psycopg
from psycopg.conninfo import make_conninfo
import requests

sys.path.insert(0,str(Path(__file__).resolve().parent))
import deploy_supabase_schema as deploy
from diagnose_supabase_connection import safe_error
from platecoach_api.runtime_db import create_runtime_pool

ROOT=Path(__file__).resolve().parents[1]
FILE='202612010001_personal_meal_client_identity.sql'
VERSION='202612010001'
SERVICE='srv-dc6kr2navr4c73bjhg90'
TARGET='ublmaovyouwryajqrnwx'
MIGRATION_SHA='8d9009e8403778d9774d504c44d9adbde26186f1c0dd8d20b997af0386d43c1f'
STAGE='startup'
class GuardFailure(RuntimeError):pass

def at(name):
    global STAGE
    STAGE=name
    print('Checking '+name+'…',flush=True)

def sanitized(error):
    if isinstance(error,GuardFailure):return {'stage':STAGE,'category':'guard_rejected','detail':str(error)}
    if isinstance(error,psycopg.Error):
        return {'stage':STAGE,**safe_error(error)}
    if isinstance(error,requests.Timeout):return {'stage':STAGE,'category':'http_timeout'}
    if isinstance(error,requests.RequestException):return {'stage':STAGE,'category':'http_connection_error'}
    if isinstance(error,ValueError):return {'stage':STAGE,'category':'invalid_local_configuration'}
    return {'stage':STAGE,'category':'unexpected_error','type':type(error).__name__}

def require(condition,message):
    if not condition:raise GuardFailure(message)

def private_new_password(label,*,ask=None):
    ask=ask or getpass.getpass
    while True:
        value=ask(label+' (hidden; at least 24 characters): ')
        if len(value)<24 or '\x00' in value:
            print('Password is too short or contains an unsupported character. Retry only this password; no write has occurred.')
            continue
        if value!=ask('Repeat '+label.lower()+' (hidden): '):
            print('The two entries differ. Retry only this password; no write has occurred.')
            continue
        return value

def existing_publishable_key(path=None):
    """Reuse the already configured public frontend key; never read service secrets."""
    path=path or ROOT/'frontend/.env.local'
    values={}
    if path.is_file():
        for line in path.read_text(encoding='utf-8').splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                name,value=line.split('=',1)
                values[name.strip()]=value.strip().strip('"\'')
    if values.get('VITE_SUPABASE_URL')!=f'https://{TARGET}.supabase.co':return None
    key=values.get('VITE_SUPABASE_PUBLISHABLE_KEY','')
    return key if key.startswith('sb_publishable_') and '\n' not in key else None

def resolve_existing_endpoint(admin,*,ask=getpass.getpass,resolver=socket.getaddrinfo):
    """Use a known official session endpoint only when the configured host has no DNS answer."""
    host=admin['host'].lower()
    try:
        resolver(host,5432,type=socket.SOCK_STREAM)
        return admin
    except socket.gaierror:pass
    candidate=os.getenv('PLATECOACH_SESSION_POOLER_HOST','').strip().lower()
    if not candidate:
        candidate=ask('Existing Supabase SESSION-pooler hostname only (hidden; port 5432): ').strip().lower()
    require(bool(re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)*\.pooler\.supabase\.com',candidate)),
            'Use the existing Supabase session-pooler hostname only; no URL, port or new endpoint.')
    try:resolver(candidate,5432,type=socket.SOCK_STREAM)
    except socket.gaierror:raise GuardFailure('The supplied official session-pooler hostname also has no DNS answer.') from None
    corrected=dict(admin,host=candidate,user=f'postgres.{TARGET}')
    print('Using the resolved existing session endpoint; hostname hidden. TLS verify-full remains required.')
    return corrected

def main():
    at('local migration hash and interactive terminal')
    require(sys.stdin.isatty(),'Run in an interactive PowerShell terminal.')
    sql_path=ROOT/'supabase/migrations'/FILE
    body=sql_path.read_text(encoding='utf-8-sig')
    digest=hashlib.sha256(sql_path.read_bytes()).hexdigest()
    require(digest==MIGRATION_SHA,'The reviewed personal adapter migration has changed.')
    at('private migration connection input')
    admin=deploy.read_migration_connection()
    at('read-only DNS resolution of existing PostgreSQL endpoint')
    admin=resolve_existing_endpoint(admin)
    host=admin['host'];port=admin.get('port','5432')
    user='platecoach_nutrition_writer' if host==f'db.{TARGET}.supabase.co' else f'platecoach_nutrition_writer.{TARGET}'
    at('private existing runtime credential input')
    password=getpass.getpass('Existing platecoach_nutrition_writer password (hidden): ')
    require(bool(password),'Existing runtime password required; no rotation performed.')
    publishable=os.getenv('SUPABASE_PUBLISHABLE_KEY') or existing_publishable_key()
    if publishable and publishable.startswith('sb_publishable_'):
        print('Reusing the configured public frontend key for the verified target; key value hidden.')
    else:
        for attempt in range(3):
            publishable=getpass.getpass('Supabase publishable key VALUE (sb_publishable_…, hidden): ').strip().strip('"\'')
            if publishable.startswith('sb_publishable_'):break
            print('Enter the publishable key value from the target project, not its name, URL, anon JWT or database password.')
        require(publishable.startswith('sb_publishable_'),'Expected the target Supabase publishable key value.')
    api_key=getpass.getpass('Render API key VALUE (hidden): ')
    require(bool(api_key) and '\n' not in api_key,'Render API key required.')
    headers={'Authorization':'Bearer '+api_key,'Content-Type':'application/json'}
    api='https://api.render.com/v1/services/'+SERVICE
    at('read-only Render service identity and free plan')
    response=requests.get(api,headers=headers,timeout=25,allow_redirects=False)
    require(response.status_code==200,'Render service lookup returned HTTP '+str(response.status_code)+'.')
    service=response.json()
    require(service.get('id')==SERVICE and service.get('name')=='platecoach-api'
        and service.get('serviceDetails',{}).get('plan')=='free'
        and service.get('branch')=='fresh-main'
        and service.get('repo','').removesuffix('.git')=='https://github.com/noirwave-void/platecoach',
        'Render service identity, branch, source or free plan differs.')
    ca_path=os.getenv('PLATECOACH_MIGRATION_CA_FILE')
    at('trusted local CA configuration')
    ca_pem=Path(ca_path).read_text(encoding='ascii') if ca_path else None
    runtime=make_conninfo(host=host,port=port,dbname='postgres',user=user,password=password,
                          sslmode='verify-full',sslrootcert=ca_path or 'system')
    at('restricted nutrition-writer direct TLS and authentication')
    with psycopg.connect(runtime,autocommit=True,connect_timeout=15) as direct:
        row=direct.execute('''select current_user,rolsuper,rolbypassrls,rolinherit,
            rolcreaterole,rolcreatedb,rolreplication,
            (exists(select 1 from pg_class where relowner=r.oid)
             or exists(select 1 from pg_proc where proowner=r.oid)
             or exists(select 1 from pg_namespace where nspowner=r.oid)),
            exists(select 1 from pg_auth_members where member=r.oid)
            from pg_roles r where rolname=current_user''').fetchone()
        require(row and row[0]=='platecoach_nutrition_writer' and not any(row[1:]),
                'Restricted runtime identity or effective privileges differ from the reviewed role.')
    previous=os.environ.get('PLATECOACH_NUTRITION_DATABASE_URL')
    previous_pem=os.environ.get('PLATECOACH_NUTRITION_CA_PEM')
    pool_log=logging.getLogger('psycopg.pool');was_disabled=pool_log.disabled;pool_log.disabled=True
    try:
        at('restricted nutrition-writer connection and identity')
        os.environ['PLATECOACH_NUTRITION_DATABASE_URL']=runtime
        if ca_pem:os.environ['PLATECOACH_NUTRITION_CA_PEM']=ca_pem
        pool=create_runtime_pool('nutrition')
        try:
            pool.open(wait=True,timeout=30)
            with pool.connection() as connection:
                require(connection.execute('select current_user').fetchone()[0]=='platecoach_nutrition_writer',
                    'Restricted runtime identity differs.')
        finally:pool.close()
    finally:
        if previous is None:os.environ.pop('PLATECOACH_NUTRITION_DATABASE_URL',None)
        else:os.environ['PLATECOACH_NUTRITION_DATABASE_URL']=previous
        if previous_pem is None:os.environ.pop('PLATECOACH_NUTRITION_CA_PEM',None)
        else:os.environ['PLATECOACH_NUTRITION_CA_PEM']=previous_pem
        pool_log.disabled=was_disabled
    at('read-only hosted schema and migration reconciliation')
    with psycopg.connect(**admin,autocommit=True) as db:
        with db.transaction():
            db.execute('set transaction read only')
            require(170000<=db.info.server_version<180000,'PostgreSQL 17 required.')
            deployment=db.execute('select target_ref,schema_sha256 from platecoach_migrations.deployment where singleton').fetchone()
            require(deployment and deployment[0]==TARGET,
                'Hosted target identity differs.')
            deploy.reconcile_fingerprint(db,deployment[1],deploy.schema_state(db))
            recorded=db.execute('select name,sha256 from platecoach_migrations.applied where version=%s',(VERSION,)).fetchone()
            has_grant=db.execute("select has_column_privilege('platecoach_nutrition_writer','public.meals','id','INSERT')").fetchone()[0]
            has_name=db.execute("select exists(select 1 from information_schema.columns where table_schema='public' and table_name='profiles' and column_name='display_name')").fetchone()[0]
            require((recorded is None and not has_grant and not has_name) or (recorded==(FILE,digest) and has_grant and has_name),
                'Migration ledger and personal adapter schema disagree; stop for reconciliation.')
            require(db.execute("select relrowsecurity from pg_class where oid='public.meals'::regclass").fetchone()[0],
                'Meal RLS is disabled.')
    if not recorded:
        at('explicit additive migration authorization')
        print('One additive profile field and meal-ID column grant are required. No earlier migration is replayed.')
        phrase=f'GRANT PERSONAL MEAL IDS {TARGET}'
        require(input('Type '+phrase+': ').strip()==phrase,'Confirmation was not entered; no hosted write.')
        at('atomic additive migration and tracking')
        with psycopg.connect(**admin,autocommit=True) as db:
            with db.transaction():
                require(not db.execute('select 1 from platecoach_migrations.applied where version=%s',(VERSION,)).fetchone(),
                    'Migration state changed.')
                db.execute(body)
                require(db.execute("select has_column_privilege('platecoach_nutrition_writer','public.meals','id','INSERT')").fetchone()[0],
                    'Meal ID permission verification failed.')
                db.execute('insert into supabase_migrations.schema_migrations(version,statements,name) values(%s,%s,%s)',
                           (VERSION,[body],FILE))
                db.execute('insert into platecoach_migrations.applied(version,name,sha256) values(%s,%s,%s)',
                           (VERSION,FILE,digest))
                db.execute('update platecoach_migrations.deployment set schema_sha256=%s where singleton',
                           (deploy.fingerprint(deploy.schema_state(db)),))
    render_runtime=make_conninfo(host=host,port=port,dbname='postgres',user=user,password=password,
                                 sslmode='verify-full',sslrootcert='system')
    values={'PLATECOACH_NUTRITION_DATABASE_URL':render_runtime,
            'PLATECOACH_SUPABASE_PUBLISHABLE_KEY':publishable}
    if ca_pem:values['PLATECOACH_NUTRITION_CA_PEM']=ca_pem
    for name,value in values.items():
        at('Render restricted secret transfer: '+name)
        response=requests.put(api+'/env-vars/'+name,headers=headers,json={'value':value},timeout=30)
        require(response.status_code==200,'Render rejected this secret update with HTTP '+str(response.status_code)+'. Reuse existing passwords on retry.')
    at('free Render deploy request')
    response=requests.post(api+'/deploys',headers=headers,json={'clearCache':'do_not_clear'},timeout=30)
    require(response.status_code in (200,201),'Free Render deploy request returned HTTP '+str(response.status_code)+'. Retry with existing passwords.')
    print('Restricted personal runtime configured on the existing free Render service. Deployment requested.')
    at('live personal-storage health verification')
    for attempt in range(18):
        try:
            health=requests.get('https://platecoach-api.onrender.com/health/live',timeout=20,allow_redirects=False)
            if health.status_code==200 and health.json().get('personal_storage')=='postgres':
                print('Live backend reports PostgreSQL personal storage. Sample storage remains temporary.')
                return
        except (requests.RequestException,ValueError):pass
        time.sleep(10)
    raise GuardFailure('Deploy was requested, but the live backend did not report PostgreSQL personal storage within the verification window.')

def finish_preferences():
    """One owner-run private handoff; reuse all existing resources and passwords."""
    from psycopg import sql
    from platecoach_api.auth import VerifiedIdentity
    from platecoach_api.postgres_preferences import PostgresPreferences
    from platecoach_api.preferences import Grant
    from contextlib import contextmanager
    from uuid import UUID
    at('private existing credentials and authorized administrative rotation')
    require(sys.stdin.isatty(),'Use an interactive PowerShell terminal.')
    admin=resolve_existing_endpoint(deploy.read_migration_connection())
    public=existing_publishable_key()
    require(bool(public),'Target-matched public frontend key is required.')
    reader=getpass.getpass('Existing recommendation-reader password (hidden): ')
    preference=private_new_password('Preference-writer initial password')
    new_admin=private_new_password('New administrative database password')
    require(len({reader,preference,new_admin,admin['password']})==4,'Use distinct role passwords.')
    render_key=getpass.getpass('Render API key (hidden): ')
    account_passwords={email:getpass.getpass(email+' existing password (hidden): ')
        for email in ('test1@platecoach.com','test2@platecoach.com')}
    api='https://api.render.com/v1/services/'+SERVICE
    headers={'Authorization':'Bearer '+render_key,'Content-Type':'application/json'}
    at('read-only existing free Render service verification')
    response=requests.get(api,headers=headers,timeout=30)
    require(response.status_code==200,'Render service lookup failed; HTTP '+str(response.status_code))
    service=response.json()
    require(service.get('id')==SERVICE and service.get('name')=='platecoach-api'
        and service.get('serviceDetails',{}).get('plan')=='free','Target free service differs.')
    migrations=deploy.load_migrations(approved_only=True)
    at('exact committed history and schema reconciliation')
    with psycopg.connect(**admin,autocommit=True) as db:
        with db.transaction():
            db.execute('set transaction read only')
            applied=deploy.committed_runtime_baseline(db,migrations,preferences=True)
        at('atomic pinned preference migration and restricted login')
        if not applied:deploy.deploy_preferences(db,migrations,preference)
        at('authorized administrative password rotation')
        with db.transaction():
            verifier=db.pgconn.encrypt_password(new_admin.encode(),b'postgres',b'scram-sha-256').decode()
            db.execute(sql.SQL('alter role postgres password {}').format(sql.Literal(verifier)))
    admin['password']=new_admin
    with psycopg.connect(**admin,autocommit=True) as db:
        db.execute('select 1')
    params={k:admin[k] for k in ('host','port','dbname','sslrootcert') if k in admin}
    def connection(role,password,render=False):
        values=dict(params,user=role if admin['host']==f'db.{TARGET}.supabase.co' else role+'.'+TARGET,
                    password=password,sslmode='verify-full',connect_timeout='15')
        if render:values['sslrootcert']='system'
        return make_conninfo(**values)
    pref_dsn=connection('platecoach_preference_writer',preference)
    at('restricted preference and recommendation identities')
    for role,password in (('platecoach_preference_writer',preference),('platecoach_recommendation_reader',reader)):
        with psycopg.connect(connection(role,password),autocommit=True) as db:
            row=db.execute('select current_user,rolsuper,rolbypassrls,rolcreaterole,rolcreatedb from pg_roles where rolname=current_user').fetchone()
            require(row[0]==role and not any(row[1:]),'Restricted runtime role check failed.')
    at('authenticate two existing dedicated synthetic accounts')
    subjects=[]
    for email,password in account_passwords.items():
        response=requests.post(f'https://{TARGET}.supabase.co/auth/v1/token?grant_type=password',
            headers={'apikey':public},json={'email':email,'password':password},timeout=25)
        require(response.status_code==200,'Dedicated test-account authentication failed for '+email+'; HTTP '+str(response.status_code))
        subjects.append(UUID(response.json()['user']['id']))
    require(len(set(subjects))==2,'Two distinct test accounts required.')
    @contextmanager
    def factory():
        with psycopg.connect(pref_dsn,autocommit=True) as db:yield db
    repository=PostgresPreferences(factory)
    for subject in subjects:
        if repository.read_grant(subject) is None:
            repository.set_grant(subject,Grant('owner-authorized-synthetic-account-verification',True))
    at('merge only preference runtime settings into existing Render service')
    values={'PLATECOACH_PREFERENCE_DATABASE_URL':connection('platecoach_preference_writer',preference,True),
            'PLATECOACH_RECOMMENDATION_DATABASE_URL':connection('platecoach_recommendation_reader',reader,True),
            'PLATECOACH_PREFERENCE_MODE':'experimental_beta'}
    for key,value in values.items():
        response=requests.put(api+'/env-vars/'+key,headers=headers,json={'value':value},timeout=30)
        require(response.status_code==200,'Render setting update failed for '+key+'; HTTP '+str(response.status_code))
    at('deploy existing free backend')
    response=requests.post(api+'/deploys',headers=headers,json={'clearCache':'do_not_clear'},timeout=30)
    require(response.status_code in (200,201),'Render deploy request failed.')
    print('Preference migration/login verified; administrative password rotated; existing nutrition/reader passwords preserved. Deployment requested. Test-account authorization stored; UI consent still required.')

if __name__=='__main__':
    try:finish_preferences() if '--finish-preferences' in sys.argv else main()
    except Exception as error:
        print('STOP: '+json.dumps(sanitized(error),sort_keys=True)+'. Committed steps are retained; if administrative rotation ran, use the new administrative password on resume. Existing runtime passwords are preserved.',file=sys.stderr)
        raise SystemExit(2)
