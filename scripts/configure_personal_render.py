"""One private, interactive step: additive profile/meal adapter and restricted free Render runtime.

Does not rotate passwords, replay migrations, ingest foods or alter sample storage.
"""
import getpass
import hashlib
import logging
import os
from pathlib import Path
import sys

import psycopg
from psycopg.conninfo import make_conninfo
import requests

sys.path.insert(0,str(Path(__file__).resolve().parent))
import deploy_supabase_schema as deploy
from platecoach_api.runtime_db import create_runtime_pool

ROOT=Path(__file__).resolve().parents[1]
FILE='202612010001_personal_meal_client_identity.sql'
VERSION='202612010001'
SERVICE='srv-dc6kr2navr4c73bjhg90'
TARGET='ublmaovyouwryajqrnwx'
MIGRATION_SHA='8d9009e8403778d9774d504c44d9adbde26186f1c0dd8d20b997af0386d43c1f'

def require(condition,message):
    if not condition:raise RuntimeError(message)

def main():
    require(sys.stdin.isatty(),'Run in an interactive PowerShell terminal.')
    sql_path=ROOT/'supabase/migrations'/FILE
    body=sql_path.read_text(encoding='utf-8-sig')
    digest=hashlib.sha256(sql_path.read_bytes()).hexdigest()
    require(digest==MIGRATION_SHA,'The reviewed personal adapter migration has changed.')
    admin=deploy.read_migration_connection()
    host=admin['host'];port=admin.get('port','5432')
    user='platecoach_nutrition_writer' if host==f'db.{TARGET}.supabase.co' else f'platecoach_nutrition_writer.{TARGET}'
    password=getpass.getpass('Existing platecoach_nutrition_writer password (hidden): ')
    require(bool(password),'Existing runtime password required; no rotation performed.')
    publishable=getpass.getpass('Existing Supabase publishable key (hidden): ')
    require(publishable.startswith('sb_publishable_'),'Expected a Supabase publishable key.')
    api_key=getpass.getpass('Render API key VALUE (hidden): ')
    require(bool(api_key) and '\n' not in api_key,'Render API key required.')
    headers={'Authorization':'Bearer '+api_key,'Content-Type':'application/json'}
    api='https://api.render.com/v1/services/'+SERVICE
    response=requests.get(api,headers=headers,timeout=25,allow_redirects=False)
    require(response.status_code==200,'Read-only Render service lookup failed.')
    service=response.json()
    require(service.get('id')==SERVICE and service.get('name')=='platecoach-api'
        and service.get('serviceDetails',{}).get('plan')=='free'
        and service.get('branch')=='fresh-main'
        and service.get('repo','').removesuffix('.git')=='https://github.com/noirwave-void/platecoach',
        'Render service identity, branch, source or free plan differs.')
    ca_path=os.getenv('PLATECOACH_MIGRATION_CA_FILE')
    ca_pem=Path(ca_path).read_text(encoding='ascii') if ca_path else None
    runtime=make_conninfo(host=host,port=port,dbname='postgres',user=user,password=password,
                          sslmode='verify-full',sslrootcert=ca_path or 'system')
    previous=os.environ.get('PLATECOACH_NUTRITION_DATABASE_URL')
    previous_pem=os.environ.get('PLATECOACH_NUTRITION_CA_PEM')
    pool_log=logging.getLogger('psycopg.pool');was_disabled=pool_log.disabled;pool_log.disabled=True
    try:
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
        print('One additive profile field and meal-ID column grant are required. No earlier migration is replayed.')
        phrase=f'GRANT PERSONAL MEAL IDS {TARGET}'
        require(input('Type '+phrase+': ').strip()==phrase,'Confirmation was not entered; no hosted write.')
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
        response=requests.put(api+'/env-vars/'+name,headers=headers,json={'value':value},timeout=30)
        require(response.status_code==200,'Render secret update failed for '+name+'. Reuse existing passwords on retry.')
    response=requests.post(api+'/deploys',headers=headers,json={'clearCache':'do_not_clear'},timeout=30)
    require(response.status_code in (200,201),'Free Render deploy request failed; retry with existing passwords.')
    print('Restricted personal runtime configured on the existing free Render service. Deployment requested.')

if __name__=='__main__':
    try:main()
    except Exception:
        print('STOP: Personal runtime configuration failed. Credential/server details suppressed. No password was rotated.',file=sys.stderr)
        raise SystemExit(2)
