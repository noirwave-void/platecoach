"""Explicit, unopened pools for FastAPI's restricted database roles.

Reads process environment only; never writes, prints or returns credentials in
errors. Call open()/wait() at application startup once runtime secrets are set.
"""
import os
import re
import ssl
import tempfile
from pathlib import Path

from psycopg.conninfo import conninfo_to_dict
from psycopg_pool import ConnectionPool

TARGET='ublmaovyouwryajqrnwx'
VARIABLES={
    'demo':('PLATECOACH_DEMO_DATABASE_URL','platecoach_demo_runtime'),
    'preferences':('PLATECOACH_PREFERENCE_DATABASE_URL','platecoach_preference_writer'),
    'nutrition':('PLATECOACH_NUTRITION_DATABASE_URL','platecoach_nutrition_writer'),
    'recommendation':('PLATECOACH_RECOMMENDATION_DATABASE_URL','platecoach_recommendation_reader'),
}


def create_runtime_pool(purpose):
    if purpose not in VARIABLES:raise ValueError('Unknown database purpose.')
    variable,role=VARIABLES[purpose]
    value=os.environ.get(variable)
    if not value:raise ValueError(variable+' is not configured.')
    try:params=conninfo_to_dict(value)
    except Exception:raise ValueError('Invalid runtime database configuration; details suppressed.') from None
    host=params.get('host','').lower();user=params.get('user')
    direct=host==f'db.{TARGET}.supabase.co' and user==role
    pooler=bool(re.fullmatch(r'[a-z0-9.-]+\.pooler\.supabase\.com',host)) and user==f'{role}.{TARGET}'
    if not (direct or pooler) or params.get('port','5432')!='5432' or params.get('dbname')!='postgres':
        raise ValueError('Runtime connection must use the target project, dedicated role and direct/session endpoint on port 5432.')
    if any(params.get(k) for k in ('service','servicefile','hostaddr','options')) or not params.get('password'):
        raise ValueError('Runtime configuration requires a role password and prohibits connection indirection.')
    if any(os.environ.get(k) for k in ('PGSERVICE','PGHOSTADDR','PGOPTIONS')):
        raise ValueError('Runtime connection indirection is prohibited.')
    ca_directory=None
    pem=os.environ.get('PLATECOACH_DEMO_CA_PEM' if purpose=='demo' else 'PLATECOACH_NUTRITION_CA_PEM') if purpose in ('demo','nutrition') else None
    if pem:
        if len(pem)>262144 or 'PRIVATE KEY' in pem:raise ValueError('Only a public CA certificate bundle is accepted.')
        try:ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT).load_verify_locations(cadata=pem)
        except Exception:raise ValueError('Demo CA certificate bundle is invalid; details suppressed.') from None
        ca_directory=tempfile.TemporaryDirectory(prefix='platecoach-public-ca-')
        ca_path=Path(ca_directory.name)/'root.crt';ca_path.write_text(pem,encoding='ascii')
        params['sslrootcert']=str(ca_path)
    params.update(sslmode='verify-full',sslrootcert=params.get('sslrootcert') or 'system',
                  options='',connect_timeout='15',autocommit=True,application_name='platecoach_'+purpose)
    def validate(connection):
        row=connection.execute('''select current_user,rolsuper,rolbypassrls,rolinherit,rolcreaterole,rolcreatedb,rolreplication,
          (exists(select 1 from pg_class where relowner=r.oid)
           or exists(select 1 from pg_proc where proowner=r.oid)
           or exists(select 1 from pg_namespace where nspowner=r.oid)),
          exists(select 1 from pg_auth_members where member=r.oid and (%s <> 'preferences' or roleid<>to_regrole('platecoach_preference_runtime')))
          from pg_roles r where rolname=current_user''',(purpose,)).fetchone()
        if not row or row[0]!=role or any(row[1:]):
            raise ValueError('Unsafe runtime database identity or privileges.')
    pool=ConnectionPool(kwargs=params,min_size=0,max_size=2,open=False,configure=validate,
                        name='platecoach_'+purpose,timeout=15)
    if ca_directory is not None:pool._platecoach_public_ca=ca_directory
    return pool
