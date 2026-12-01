"""User-run schema deployment, with opt-in verified compact catalogue setup.

No user creation, browser or infrastructure setup. Credentials are never emitted.
Schema/permissions/tracking commit atomically. --setup additionally requires
explicit consent for atomic import and subsequent verified publication.
"""
from __future__ import annotations

import hashlib
import argparse
import json
import os
from pathlib import Path
import re
import sys
from itertools import groupby,permutations,product

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend/src'))
from platecoach_catalog.view_audit import collect_public_view_findings, render_report,render_evidence

import psycopg
from psycopg.conninfo import conninfo_to_dict

ROOT = Path(__file__).resolve().parents[1]
TARGET = 'ublmaovyouwryajqrnwx'
BASELINE = '20261129-pg17-role-creator'
CATALOGUE_RELEASE = '6df09e79-242a-587c-b674-ceaaba2b10ec'
CATALOGUE_SHA256 = '807ef595f62ebab09ba3924108ac8fea650ebb8eccc0ab3f5c11ad33bef107df'
CONFIRMATION = f'APPLY SCHEMA {TARGET}'
# Pinned to successful native PostgreSQL execution, not a mutable generated file.
PINS = {
    '202611050001_phase2_schema.sql': 'e4d0e12a8719e763b8ba889630d83c7b1e083919df71265ccef829f51b13b80a',
    '202611220001_food_catalog.sql': '193db04ad1158e3f4f8fa008fdcb35b437c225186d3efa20b9e8a66a7ba5abae',
    '202611270001_secure_database_foundation.sql': 'baf0ff5e7fd8e30d58e9cf99f2d9ef4df21472d2dbfbe4d9d7b5a6c9f5122324',
    '202611270002_recommendation_events_and_preferences.sql': '60182f2d3bfb86ad94c1349e38f8b81250d713ad9a8b6516b4627eea4bdec183',
    '202611280001_compact_serving_catalog.sql': 'ff1c3e0491dbc7c11e0042f34fedb8e8335365d43f617be36ce50ed0d0086f6c',
    '202611280002_serving_history_references.sql': '2cc40c2e88710ffe2eb482aeaa2e1daaaf3d301913991b6e1e4889431413e25c',
    '202611280003_runtime_permissions.sql': 'b4e385ce19648320bf18f667690a08da7a71e1934eda108839f394353f17033b',
}
TABLES = {
    'profiles','user_food','meals','weight_logs','workout_sessions','workout_exercises','workout_sets',
    'food_catalog_sources','food_catalog_versions','catalog_foods','catalog_food_nutrients',
    'catalog_food_portions','catalog_recipes','catalog_recipe_ingredients','user_goal_versions',
    'goal_calculation_inputs','meal_items','user_food_preferences','recommendation_impressions',
    'recommendation_candidates','recommendation_feedback','serving_catalog_releases','serving_foods',
}
RUNTIME_ROLES = ('platecoach_nutrition_writer','platecoach_recommendation_reader',
                 'platecoach_catalog_ingest','platecoach_catalog_ingest_login','platecoach_catalog_publisher')
PLATFORM_SCHEMAS = {'public','auth','extensions','storage','realtime','vault','graphql','graphql_public',
                    'supabase_migrations','supabase_functions','net','pgbouncer','_realtime','_analytics',
                    'information_schema','pgsodium','pgsodium_masks'}
APP_SCHEMAS = ('public','platecoach_private')


class StopDeployment(Exception):
    """Messages must be fixed non-secret diagnostics, never server/DSN content."""


def require(condition, message):
    if not condition:
        raise StopDeployment(message)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def load_migrations(root=ROOT, *, approved_only=False):
    directory=root/'supabase/migrations'
    manifest=json.loads((root/'supabase/migration-manifest.json').read_text())
    require(manifest.get('baseline')==BASELINE and manifest.get('migrations')==PINS,
            'Reviewed baseline manifest differs from the deployment pins.')
    present={p.name for p in directory.glob('*.sql')}
    require(set(PINS)<=present if approved_only else present==set(PINS),
            'Migration file set differs from the seven reviewed files.')
    result=[]
    for name, expected in PINS.items():
        raw=(directory/name).read_bytes()
        require(hashlib.sha256(raw).hexdigest()==expected, 'A migration hash differs from native validation. Stop for review.')
        result.append((name.split('_',1)[0], name, raw.decode('utf-8-sig')))
    return result


PREFERENCE_FILE='202611290001_individual_preference_state.sql'
PREFERENCE_SHA='4154b4b309c86945d8e3a66e2a99cb704c87a60b8d47eba25cdd41570e892918'


def preference_migration():
    raw=(ROOT/'supabase/migrations'/PREFERENCE_FILE).read_bytes()
    manifest=json.loads((ROOT/'supabase/pending-ml12.json').read_text())
    require(hashlib.sha256(raw).hexdigest()==PREFERENCE_SHA and manifest['sha256']==PREFERENCE_SHA
            and manifest['file']==PREFERENCE_FILE,'Reviewed eighth migration pin differs; no deployment allowed.')
    return ('202611290001',PREFERENCE_FILE,raw.decode('utf-8-sig'))


def verify_preference_schema(db):
    for role,login in (('platecoach_preference_runtime',False),('platecoach_preference_writer',True)):
        row=db.execute('select rolcanlogin,rolsuper,rolbypassrls,rolinherit,rolcreaterole,rolcreatedb,rolreplication from pg_roles where rolname=%s',(role,)).fetchone()
        require(row and row[0]==login and not any(row[1:]),'Unsafe preference role attributes.')
        require(not db.execute("""select exists(select 1 from pg_class where relowner=%s::regrole)
            or exists(select 1 from pg_proc where proowner=%s::regrole)
            or exists(select 1 from pg_namespace where nspowner=%s::regrole)""",(role,role,role)).fetchone()[0],
            'Preference runtime owns database objects.')
        parents=db.execute('select roleid::regrole::text,admin_option,inherit_option,set_option from pg_auth_members where member=%s::regrole order by 1',(role,)).fetchall()
        require(parents==([('platecoach_preference_runtime',False,False,True)] if login else []),
            'Unexpected preference runtime membership or grant options.')
        for privileged in ('pg_read_all_stats','pg_monitor','pg_read_all_data','pg_write_all_data','pg_signal_backend','postgres'):
            require(not db.execute("select pg_has_role(%s,%s,'MEMBER')",(role,privileged)).fetchone()[0],
                'Preference role has privileged inherited membership.')
        db.execute('set local role '+role)
        if login:db.execute('set local role platecoach_preference_runtime')
        try:
            require(not db.execute("""select exists(select 1 from pg_attribute a join pg_class c on c.oid=a.attrelid
                join pg_namespace n on n.oid=c.relnamespace where n.nspname='public' and c.relkind in ('r','p')
                and a.attnum>0 and not a.attisdropped and
                (has_column_privilege(current_user,c.oid,a.attnum,'SELECT') or has_column_privilege(current_user,c.oid,a.attnum,'INSERT')
                 or has_column_privilege(current_user,c.oid,a.attnum,'UPDATE')))""").fetchone()[0],
                'Preference role reaches unrelated application data.')
            require(not db.execute("""select exists(select 1 from pg_namespace where nspname not like 'pg_%'
                and nspname<>'information_schema' and has_schema_privilege(current_user,oid,'CREATE'))""").fetchone()[0],
                'Preference role can create objects.')
        finally:db.execute('reset role')
    edges=db.execute("""select m.member::regrole::text,m.roleid::regrole::text from pg_auth_members m
        where m.roleid in ('platecoach_preference_writer'::regrole,'platecoach_preference_runtime'::regrole)
        and not (m.member='platecoach_preference_writer'::regrole and m.roleid='platecoach_preference_runtime'::regrole
          and not m.admin_option and not m.inherit_option and m.set_option)
        and not platecoach_private.is_runtime_admin_edge(m.roleid,m.member,m.grantor,m.inherit_option)""").fetchall()
    require(not edges,'Unreviewed incoming preference role membership.')
    row=db.execute("""select relrowsecurity,relforcerowsecurity from pg_class
        where oid='platecoach_private.individual_preference_state'::regclass""").fetchone()
    require(row==(True,True),'Preference table must enforce and force RLS.')
    for role in ('anon','authenticated','service_role','platecoach_nutrition_writer','platecoach_recommendation_reader'):
        require(not db.execute("select has_table_privilege(%s,'platecoach_private.individual_preference_state','SELECT,INSERT,UPDATE,DELETE')",(role,)).fetchone()[0],
            'Unauthorized role has private preference privileges.')
    monitoring=monitoring_checks(db)
    require(not monitoring['blockers'] and not monitoring['other_view_blockers'],'Preference deployment inherited-access audit failed.')


def committed_runtime_baseline(db,migrations,*,preferences=False):
    expected=[(v,n,PINS[n]) for v,n,_ in migrations]
    actual=db.execute('select version,name,sha256 from platecoach_migrations.applied order by version').fetchall()
    eighth=preference_migration() if preferences else None
    additions={}
    demo=demo_migration()
    additions[demo[0]]=(demo[0],demo[1],DEMO_SHA)
    personal_name='202612010001_personal_meal_client_identity.sql'
    personal_sha='8d9009e8403778d9774d504c44d9adbde26186f1c0dd8d20b997af0386d43c1f'
    require(hashlib.sha256((ROOT/'supabase/migrations'/personal_name).read_bytes()).hexdigest()==personal_sha,
            'Reviewed personal-storage migration hash differs.')
    additions['202612010001']=('202612010001',personal_name,personal_sha)
    if eighth:additions[eighth[0]]=(eighth[0],eighth[1],PREFERENCE_SHA)
    core={row[0]:row for row in expected}
    require(len(actual)==len({row[0] for row in actual}) and
            all(row in actual for row in expected) and
            all(row==core.get(row[0],additions.get(row[0])) for row in actual),
            'Committed migration hashes/history differ from approved baseline and reviewed additions.')
    applied=bool(eighth and additions[eighth[0]] in actual)
    versions=[(r[0],) for r in actual]
    require(history(db)==versions,'Hosted and private migration histories disagree.')
    recorded=db.execute('select target_ref,schema_sha256 from platecoach_migrations.deployment where singleton').fetchone()
    require(recorded and recorded[0]==TARGET,'Deployment target record differs.')
    reconcile_fingerprint(db,recorded[1],schema_state(db))
    if applied:verify_preference_schema(db)
    return applied


def deploy_preferences(db,migrations,password):
    """Only migration eight and its restricted login; preserve the seven-file baseline."""
    from psycopg import sql
    eighth=preference_migration()
    with db.transaction():
        require(db.execute('select pg_try_advisory_xact_lock(61128002)').fetchone()[0], 'Another schema deployment holds the lock.')
        if committed_runtime_baseline(db,migrations,preferences=True):return
        require(db.execute("select current_setting('server_version_num')::integer/10000").fetchone()[0]==17,
                'Preference deployment requires reviewed PostgreSQL major 17.')
        require(db.execute("select to_regclass('platecoach_private.individual_preference_state'),to_regrole('platecoach_preference_runtime'),to_regrole('platecoach_preference_writer')").fetchone()==(None,None,None),
                'Untracked preference objects exist; no adoption or password reset allowed.')
        monitoring=monitoring_checks(db)
        require(not monitoring['blockers'] and not monitoring['other_view_blockers'],'Pre-deployment inherited-access checks failed.')
        db.execute("set local createrole_self_grant='set'")
        db.execute(eighth[2])
        db.execute('create role platecoach_preference_writer login noinherit nosuperuser nobypassrls nocreaterole nocreatedb noreplication')
        db.execute('grant platecoach_preference_runtime to platecoach_preference_writer with inherit false, set true, admin false')
        verifier=db.pgconn.encrypt_password(password.encode(),b'platecoach_preference_writer',b'scram-sha-256').decode()
        db.execute(sql.SQL('alter role platecoach_preference_writer password {}').format(sql.Literal(verifier)))
        verify_preference_schema(db)
        db.execute('insert into supabase_migrations.schema_migrations(version,statements,name) values(%s,%s,%s)',(eighth[0],[eighth[2]],eighth[1]))
        db.execute('insert into platecoach_migrations.applied(version,name,sha256) values(%s,%s,%s)',(eighth[0],eighth[1],PREFERENCE_SHA))
        db.execute('update platecoach_migrations.deployment set schema_sha256=%s where singleton',(fingerprint(schema_state(db)),))
    print('Migration eight and restricted preference login committed; seven original migrations preserved.')
    with db.transaction():
        db.execute('set transaction read only')
        require(committed_runtime_baseline(db,migrations,preferences=True),'Eighth migration post-commit verification failed.')


def connection_parameters(dsn):
    try:
        p=conninfo_to_dict(dsn)
    except Exception:
        raise StopDeployment('Migration connection configuration is invalid.') from None
    host=p.get('host','').lower()
    require(not p.get('service') and not p.get('hostaddr') and not p.get('options'),
            'Connection service, hostaddr or options overrides are prohibited.')
    require(p.get('port','5432')=='5432', 'Use direct PostgreSQL or the session pooler on port 5432; transaction pooling is prohibited.')
    direct=host==f'db.{TARGET}.supabase.co' and p.get('user')=='postgres'
    pooler=bool(re.fullmatch(r'[a-z0-9.-]+\.pooler\.supabase\.com',host)) and p.get('user')==f'postgres.{TARGET}'
    require(direct or pooler, 'Connection does not identify the authorized Supabase project and administrative migration account.')
    require(p.get('dbname')=='postgres', 'Expected the project postgres database.')
    require(not any(os.environ.get(k) for k in ('PGSERVICE','PGHOSTADDR','PGOPTIONS')),
            'Remove PGSERVICE, PGHOSTADDR and PGOPTIONS indirection from this process before deployment.')
    # Clear libpq environment indirection. Explicit options are our own constants.
    p.pop('hostaddr',None)
    p.pop('service',None)
    p.update(sslmode='verify-full', sslrootcert=p.get('sslrootcert') or 'system',
             options='', connect_timeout='15',
             application_name='platecoach_schema_deployment')
    return p


def read_migration_connection():
    """Private, retryable input. Separate fields avoid password URI-encoding errors."""
    import getpass
    from psycopg.conninfo import make_conninfo
    candidate=os.getenv('PLATECOACH_MIGRATION_DATABASE_URL')
    for attempt in range(4):
        if candidate is None:
            candidate=getpass.getpass('PostgreSQL connection VALUE (hidden; Enter for separate host/password): ')
        value=candidate.strip()
        # Clipboard copies sometimes include literal PowerShell/string quotes.
        if len(value)>1 and value[0]==value[-1] and value[0] in ('"',"'"):
            value=value[1:-1].strip()
        try:
            if not value or value.casefold()=='details':
                print('Use your existing direct/session-pooler database HOST on port 5432. Enter the database password separately; no URI encoding is needed.')
                host=getpass.getpass('Supabase database host only (hidden): ').strip().lower()
                direct=host==f'db.{TARGET}.supabase.co'
                require(direct or bool(re.fullmatch(r'[a-z0-9.-]+\.pooler\.supabase\.com',host)),
                        'Enter only the target direct hostname or existing Supabase session-pooler hostname; no URL, port or path.')
                password=getpass.getpass('Existing postgres database password (raw, not URI-encoded; hidden): ')
                require(bool(password) and password not in ('[YOUR-PASSWORD]','YOUR_PASSWORD','<password>'),
                        'The actual existing database password is required; placeholders are not accepted.')
                value=make_conninfo(host=host,port='5432',dbname='postgres',
                    user='postgres' if direct else f'postgres.{TARGET}',password=password)
            elif value.startswith(('https://','http://','sb_','eyJ')):
                raise StopDeployment('This prompt needs a PostgreSQL database connection, not the Supabase web URL, publishable key, secret key or JWT.')
            elif value.startswith(('psql ','$env:','PLATECOACH_MIGRATION_DATABASE_URL=')):
                raise StopDeployment('Paste only the connection value, not a terminal command, assignment or variable name.')
            elif value in ('\\','PLATECOACH_MIGRATION_DATABASE_URL'):
                raise StopDeployment('A placeholder or variable name is not a database connection value.')
            params=connection_parameters(value)
            ca_file=os.getenv('PLATECOACH_MIGRATION_CA_FILE')
            if ca_file:
                require(Path(ca_file).is_file(),'PLATECOACH_MIGRATION_CA_FILE must identify an existing trusted CA certificate file.')
                params['sslrootcert']=ca_file
            require(bool(params.get('password')),'The connection has no database password. Press Enter on retry to enter it separately.')
            return params
        except StopDeployment as error:
            print(str(error))  # Only fixed messages; never echo input/parser details.
            if attempt==3:raise StopDeployment('Private database input could not be validated. No network or hosted writes were attempted.') from None
            print('Retry privately, or press Enter to provide the host and password separately. Do not paste credentials into chat.')
            candidate=None


def schema_state(db, *, canonical=True):
    """Stable definition/permission snapshot, not application rows or secrets."""
    queries={
        'relations': """select n.nspname,c.relname,c.relkind,c.relrowsecurity,pg_get_userbyid(c.relowner),c.relacl::text
          from pg_class c join pg_namespace n on n.oid=c.relnamespace
          where n.nspname in ('public','platecoach_private')
            and not exists(select 1 from pg_depend d where d.classid='pg_class'::regclass and d.objid=c.oid and d.deptype='e') order by 1,2""",
        'columns': """select n.nspname,c.relname,a.attname,format_type(a.atttypid,a.atttypmod),a.attnotnull,
          pg_get_expr(ad.adbin,ad.adrelid) from pg_attribute a join pg_class c on c.oid=a.attrelid
          join pg_namespace n on n.oid=c.relnamespace left join pg_attrdef ad on ad.adrelid=c.oid and ad.adnum=a.attnum
          where n.nspname in ('public','platecoach_private') and a.attnum>0 and not a.attisdropped
          order by 1,2,a.attnum""",
        'constraints': """select n.nspname,c.conname,c.contype,c.convalidated,pg_get_constraintdef(c.oid)
          from pg_constraint c join pg_namespace n on n.oid=c.connamespace
          where n.nspname in ('public','platecoach_private') order by 1,2""",
        'indexes': """select schemaname,indexname,indexdef from pg_indexes
          where schemaname in ('public','platecoach_private') order by 1,2""",
        'policies': """select schemaname,tablename,policyname,roles::text,cmd,qual,with_check from pg_policies
          where schemaname in ('public','platecoach_private') order by 1,2,3""",
        'functions': """select n.nspname,p.proname,pg_get_function_identity_arguments(p.oid),p.prosecdef,p.proacl::text,pg_get_functiondef(p.oid)
          from pg_proc p join pg_namespace n on n.oid=p.pronamespace
          where n.nspname in ('public','platecoach_private') and p.prokind='f'
          and not exists(select 1 from pg_depend d where d.classid='pg_proc'::regclass and d.objid=p.oid and d.deptype='e') order by 1,2,3""",
        'triggers': """select n.nspname,c.relname,t.tgname,pg_get_triggerdef(t.oid) from pg_trigger t
          join pg_class c on c.oid=t.tgrelid join pg_namespace n on n.oid=c.relnamespace
          where n.nspname='public' and not t.tgisinternal order by 1,2,3""",
        'roles': """select rolname,rolsuper,rolbypassrls,rolinherit,rolcreatedb,rolcreaterole,rolreplication,rolcanlogin
          from pg_roles where rolname like 'platecoach_%' order by rolname""",
        'memberships': """select member.rolname,parent.rolname,m.admin_option from pg_auth_members m
          join pg_roles member on member.oid=m.member join pg_roles parent on parent.oid=m.roleid
          where member.rolname like 'platecoach_%' or parent.rolname like 'platecoach_%' order by 1,2""",
        'default_acls': "select defaclrole::regrole::text,defaclnamespace::regnamespace::text,defaclobjtype,defaclacl::text from pg_default_acl order by 1,2,3",
    }
    def read():return {key:db.execute(sql).fetchall() for key,sql in queries.items()}
    if not canonical:return read()
    # track() historically ran with SET LOCAL search_path=public. PostgreSQL
    # deparsers qualify referenced objects differently after that setting resets.
    # Restore the caller's context even within a surrounding read-only transaction.
    with db.transaction():
        previous=db.execute("select current_setting('search_path')").fetchone()[0]
        try:
            db.execute("select set_config('search_path','public',true)")
            state=read()
        finally:
            db.execute("select set_config('search_path',%s,true)",(previous,))
    # PG17 can have two creator-grant rows for one member/parent, with different
    # grantors/admin flags. The old ORDER BY 1,2 did not order those ties.
    state['memberships']=sorted(state['memberships'])
    return state


def fingerprint_differences(left,right):
    """Object identities/field numbers only; never emit function bodies or SQL."""
    changes=[]
    for category in left:
        if left[category]==right.get(category):continue
        if sorted(json.dumps(r,default=str) for r in left[category])==sorted(json.dumps(r,default=str) for r in right.get(category,[])):
            changes.append({'category':category,'difference':'row_order_only'});continue
        # Match by documented query identity, retaining duplicate role edges.
        width=3 if category in {'columns','policies','functions','triggers','default_acls'} else 2
        if category=='roles':width=1
        a={tuple(r[:width]):r for r in left[category]}
        b={tuple(r[:width]):r for r in right.get(category,[])}
        for key in sorted(a.keys()|b.keys()):
            if a.get(key)==b.get(key):continue
            indices=[] if key not in a or key not in b else [i+1 for i,(x,y) in enumerate(zip(a[key],b[key])) if x!=y]
            changes.append({'category':category,'object':list(key),'changed_columns':indices})
        if not any(c['category']==category for c in changes):
            changes.append({'category':category,'difference':'row_order_only'})
    return changes


def reconcile_fingerprint(db,recorded,state):
    require(recorded,'Deployment fingerprint record is missing.')
    session=schema_state(db,canonical=False)
    def report(message):
        print(render_evidence({'fingerprint_reconciliation':message,
            'representation_differences':fingerprint_differences(state,session)},
            os.environ.get('PLATECOACH_MIGRATION_DATABASE_URL','')))
    if recorded==fingerprint(state):
        if fingerprint(session)!=recorded:report('Stored deployment hash matches; session deparsing/ordering caused the discrepancy. No ledger change.')
        return 'canonical'
    # This is comparison only: no adoption, new baseline, ledger UPDATE or DDL.
    # Every legacy candidate contains precisely the current catalog rows. The
    # original digest must match byte-for-byte before any resume can proceed.
    if recorded==fingerprint(session):
        report('Exact stored hash matched the legacy session representation. No ledger change.')
        return 'legacy_session_representation'
    grouped=[list(rows) for _,rows in groupby(state['memberships'],key=lambda row:row[:2])]
    choices=[list(set(permutations(rows))) for rows in grouped]
    count=1
    for option in choices:count*=len(option)
    require(count<=256,'Ambiguous legacy membership ordering exceeds reviewed bounds.')
    for combination in product(*choices):
        candidate={**state,'memberships':[r for group in combination for r in group]}
        if recorded==fingerprint(candidate):
            print('Fingerprint reconciled: creator-membership row ordering; no schema/role/grant change.')
            return 'legacy_membership_order'
    print('Fingerprint mismatch cannot be explained by reviewed comparator differences. No ledger or schema changes attempted.')
    report('Unexplained drift remains; refusing writes.')
    raise StopDeployment('Schema/role/grant drift remains unexplained; refusing catalogue writes.')


def history(db):
    table=db.execute("select to_regclass('supabase_migrations.schema_migrations')").fetchone()[0]
    if not table:
        return []
    columns=dict(db.execute("""select a.attname,format_type(a.atttypid,a.atttypmod)
      from pg_attribute a where a.attrelid='supabase_migrations.schema_migrations'::regclass
      and a.attnum>0 and not a.attisdropped""").fetchall())
    require(all(columns.get(k)==v for k,v in {'version':'text','statements':'text[]','name':'text'}.items()),
            'Existing Supabase migration tracking schema is incompatible; no automatic alteration attempted.')
    return db.execute('select version::text from supabase_migrations.schema_migrations order by version').fetchall()


def monitoring_checks(db):
    from platecoach_catalog.pgss_guard import evaluate
    findings=collect_public_view_findings(db)
    if not findings:
        return {'blockers':[], 'accepted_view_oids':[], 'other_view_blockers':[]}
    report=evaluate(db,ROOT,TARGET)
    report['candidate_view_oids']=[f['view']['oid'] for f in findings if f['view']['schema']=='extensions' and f['view']['name'] in ('pg_stat_statements','pg_stat_statements_info')]
    accepted=set(report['accepted_view_oids'])
    report['other_view_blockers']=[f['view']['schema']+'.'+f['view']['name'] for f in findings if f['view']['oid'] not in accepted]
    return report


def dependencies(db):
    from platecoach_catalog.deployment_checks import run
    checks=run(db,PLATFORM_SCHEMAS)
    monitoring=monitoring_checks(db)
    failed=[c['check'] for c in checks if not c['passed']]
    if failed or monitoring['blockers'] or monitoring['other_view_blockers']:
        from platecoach_catalog.view_audit import render_evidence
        print(render_evidence({'catalog_checks':checks,'monitoring':monitoring},os.environ.get('PLATECOACH_MIGRATION_DATABASE_URL','')))
    require(not failed, 'Catalog preflight blockers remain; see combined report.')
    require(not monitoring['blockers'] and not monitoring['other_view_blockers'], 'Monitoring/view exception conditions failed; see combined report.')
    return int(db.execute("select current_setting('server_version_num')").fetchone()[0])


def preflight(db, migrations, *, allow_catalogue=False):
    version=dependencies(db)
    state=schema_state(db)
    applied=history(db)
    ledger=db.execute("select to_regclass('platecoach_migrations.applied')").fetchone()[0]
    if ledger:
        require(applied==[(v,) for v,_,_ in migrations], 'Hosted migration history differs from reviewed chain.')
        expected=[(v,n,PINS[n]) for v,n,_ in migrations]
        require(db.execute('select version,name,sha256 from platecoach_migrations.applied order by version').fetchall()==expected,
                'Deployment hash ledger is incomplete or differs.')
        recorded=db.execute('select schema_sha256 from platecoach_migrations.deployment where singleton').fetchone()
        reconcile_fingerprint(db,recorded[0] if recorded else None,state)
        verify(db,allow_catalogue=allow_catalogue)
        return 'already_applied',fingerprint(state),version
    require(not applied, 'Pre-existing migration history requires manual reconciliation; no automatic adoption or repair.')
    require(not state['relations'] and not state['functions'] and not state['roles'] and not state['constraints'],
            'Untracked application objects or roles detected; only an empty first-deployment schema is accepted.')
    require(not db.execute("select exists(select 1 from pg_namespace where nspname in ('platecoach_private','platecoach_migrations'))").fetchone()[0],
            'Untracked application/tracking namespace detected.')
    return 'fresh',fingerprint(state),version


def verify(db, *, allow_catalogue=False):
    monitoring=monitoring_checks(db)
    require(not monitoring['blockers'] and not monitoring['other_view_blockers'], 'Post-migration monitoring security checks failed.')
    relations=db.execute("""select c.relname,c.relrowsecurity from pg_class c join pg_namespace n on n.oid=c.relnamespace
       where n.nspname='public' and c.relkind in ('r','p')
       and not exists(select 1 from pg_depend d where d.classid='pg_class'::regclass and d.objid=c.oid and d.deptype='e')""").fetchall()
    require({r[0] for r in relations}==TABLES and all(r[1] for r in relations), 'Resulting application table set or RLS differs.')
    for table in TABLES:
        if not (allow_catalogue and table in {'food_catalog_sources','serving_catalog_releases','serving_foods'}):
            require(not db.execute(f'select exists(select 1 from public.{table} limit 1)').fetchone()[0], 'Unexpected application data found; setup does not adopt user data.')
        require(db.execute('select exists(select 1 from pg_policies where schemaname=%s and tablename=%s)',('public',table)).fetchone()[0], 'Application table lacks policies.')
    for role in RUNTIME_ROLES:
        attrs=db.execute('select rolsuper,rolbypassrls,rolinherit,rolcreatedb,rolcreaterole,rolreplication from pg_roles where rolname=%s',(role,)).fetchone()
        require(attrs and not any(attrs), 'Runtime role has unsafe attributes.')
        require(not db.execute('select exists(select 1 from pg_class where relowner=(select oid from pg_roles where rolname=%s))',(role,)).fetchone()[0], 'Runtime role owns a relation.')
        require(not db.execute('''select exists(select 1 from pg_proc where proowner=(select oid from pg_roles where rolname=%s))
          or exists(select 1 from pg_namespace where nspowner=(select oid from pg_roles where rolname=%s))''',(role,role)).fetchone()[0],
                'Runtime role owns a function or schema.')
        require(not db.execute("""select exists(select 1 from pg_namespace where nspname not like 'pg_%%'
          and nspname<>'information_schema' and has_schema_privilege(%s,oid,'CREATE'))""",(role,)).fetchone()[0],
                'Runtime role can create application objects.')
        for table in ('weight_logs','workout_sessions','workout_exercises','workout_sets'):
            for privilege in ('SELECT','INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER'):
                require(not db.execute('select has_table_privilege(%s,%s,%s)',(role,'public.'+table,privilege)).fetchone()[0], 'Runtime role reaches protected workout/weight tables.')
            require(not db.execute("""select exists(select 1 from pg_attribute a where a.attrelid=%s::regclass
              and a.attnum>0 and not a.attisdropped and (
                has_column_privilege(%s,a.attrelid,a.attnum,'SELECT') or has_column_privilege(%s,a.attrelid,a.attnum,'INSERT')
                or has_column_privilege(%s,a.attrelid,a.attnum,'UPDATE') or has_column_privilege(%s,a.attrelid,a.attnum,'REFERENCES')))""",
                ('public.'+table,role,role,role,role)).fetchone()[0], 'Runtime role has protected column privileges.')
        require(not db.execute("""select exists(select 1 from pg_proc p join pg_namespace n on n.oid=p.pronamespace
          where n.nspname not in ('pg_catalog','information_schema','pg_toast') and p.prosecdef
          and not(n.nspname='auth' and p.proname='uid') and has_function_privilege(%s,p.oid,'EXECUTE'))""",(role,)).fetchone()[0], 'Runtime role can execute a privileged function.')
        readable={r[0] for r in db.execute("""select c.oid from pg_class c join pg_namespace n on n.oid=c.relnamespace
          where n.nspname not in ('pg_catalog','information_schema','pg_toast') and c.relkind in ('v','m')
          and has_table_privilege(%s,c.oid,'SELECT')""",(role,)).fetchall()}
        require(not readable-set(monitoring['accepted_view_oids']), 'Runtime role has an unreviewed view access path.')
    memberships=db.execute("""select member.rolname,parent.rolname,m.admin_option,m.inherit_option,m.set_option,
      platecoach_private.is_runtime_admin_edge(m.roleid,m.member,m.grantor,m.inherit_option)
      from pg_auth_members m
      join pg_roles member on member.oid=m.member join pg_roles parent on parent.oid=m.roleid
      where member.rolname like 'platecoach_%' or parent.rolname like 'platecoach_%' order by 1,2""").fetchall()
    runtime_edges=[r for r in memberships if not r[5]]
    require(runtime_edges==[('platecoach_catalog_ingest_login','platecoach_catalog_ingest',False,False,True,False)],
            'Unexpected runtime role membership or grant options.')
    for table in ('profiles','goal_calculation_inputs'):
        require(not db.execute("""select exists(select 1 from pg_attribute a where a.attrelid=%s::regclass
          and a.attnum>0 and not a.attisdropped and has_column_privilege('platecoach_recommendation_reader',a.attrelid,a.attnum,'SELECT'))""",
            ('public.'+table,)).fetchone()[0], 'Recommender can read sensitive profile/calculation columns.')
    for constraint in ('meal_items_serving_food_fkey','recommendation_candidates_serving_food_fkey','recommendation_candidates_serving_impression_fkey'):
        require(db.execute("select count(*) from pg_constraint where conname=%s and contype='f' and convalidated",(constraint,)).fetchone()[0]==1, 'A serving history FK is absent or unvalidated.')
    require(db.execute("select to_regclass('public.serving_foods_search_idx') is not null").fetchone()[0], 'Serving search index is absent.')
    require(not db.execute("""select exists(select 1 from pg_index i join pg_class c on c.oid=i.indexrelid
      join pg_namespace n on n.oid=c.relnamespace where n.nspname='public' and (not i.indisvalid or not i.indisready))""").fetchone()[0],
            'An application index is invalid or not ready.')
    require(not db.execute("select has_table_privilege('platecoach_catalog_ingest','public.serving_catalog_releases','UPDATE')").fetchone()[0], 'Ingest role can publish releases.')
    require(not db.execute("select has_table_privilege('authenticated','public.meals','INSERT')").fetchone()[0], 'Direct client meal writes are unexpectedly enabled.')


def track(db,migrations):
    db.execute('create schema if not exists supabase_migrations')
    db.execute('''create table if not exists supabase_migrations.schema_migrations
      (version text primary key, statements text[], name text)''')
    db.execute('create schema platecoach_migrations')
    db.execute('''create table platecoach_migrations.applied
      (version text primary key,name text not null,sha256 text not null,applied_at timestamptz not null default now())''')
    db.execute('''create table platecoach_migrations.deployment
      (singleton boolean primary key default true check(singleton),target_ref text not null,schema_sha256 text not null)''')
    db.execute('revoke all on schema platecoach_migrations from public,anon,authenticated,service_role')
    db.execute('revoke all on all tables in schema platecoach_migrations from public,anon,authenticated,service_role')
    for version,name,sql in migrations:
        db.execute('insert into supabase_migrations.schema_migrations(version,statements,name) values(%s,%s,%s)',(version,[sql],name))
        db.execute('insert into platecoach_migrations.applied(version,name,sha256) values(%s,%s,%s)',(version,name,PINS[name]))
    db.execute('insert into platecoach_migrations.deployment(singleton,target_ref,schema_sha256) values(true,%s,%s)',(TARGET,fingerprint(schema_state(db))))


def reviewed_assertion(error):
    """Emit only messages matching pinned migration templates and fixed IDs.

    Never print arbitrary server DETAIL, CONTEXT, SQL, exception text or DSNs.
    """
    if getattr(error,'sqlstate',None)!='P0001':return None
    message=getattr(getattr(error,'diag',None),'message_primary',None)
    if not isinstance(message,str):return None
    values=sorted(set(RUNTIME_ROLES)|TABLES|{'public.'+t for t in TABLES},key=len,reverse=True)
    substitution='(?:'+'|'.join(re.escape(v) for v in values)+')'
    for _,_,source in load_migrations(approved_only=True):
        for literal in re.findall(r"raise\s+exception\s+'((?:[^']|'')*)'",source,re.I):
            template=literal.replace("''", "'")
            pattern=substitution.join(re.escape(part) for part in template.split('%'))
            if re.fullmatch(pattern,message):return message
    return 'Unrecognized assertion; server details remain suppressed.'


def catalogue_plan(bundle):
    from platecoach_catalog.serving import MACROS,digest,validate_food
    from platecoach_catalog.usda_catalog import sha256
    from uuid import uuid5,NAMESPACE_URL
    manifest=json.loads((bundle/'manifest.json').read_text())
    require(manifest.get('release_id')==CATALOGUE_RELEASE and manifest.get('foods_sha256')==CATALOGUE_SHA256,
            'Catalogue differs from the reviewed compact USDA snapshot.')
    require(manifest.get('projection_version')=='usda-serving-v1','Unexpected compact projection.')
    identity={k:v for k,v in manifest.items() if k!='release_id'}
    require(str(uuid5(NAMESPACE_URL,digest(identity)))==manifest.get('release_id'),'Catalogue manifest identity differs.')
    require(sha256(bundle/'foods.jsonl')==manifest.get('foods_sha256'),'Compact catalogue file checksum differs.')
    require(manifest.get('master_sha256')=='063ac396ec2c4a3001db05aaaaa282a0e10ff689d55891a4399bbe9cdd2985a4',
            'Catalogue does not reference the validated master.')
    sources={s['source_key'] for s in manifest['sources']}
    require(sources=={'usda-fdc-foundation','usda-fdc-fndds','usda-fdc-sr-legacy'},'Unreviewed catalogue sources.')
    hashes={};counts={'foods':0,'complete':0,'portions':0};by_source={s:0 for s in sources}
    with (bundle/'foods.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row=json.loads(line);validate_food(row,sources)
            key=(row['source_key'],row['source_food_id'])
            require(key not in hashes,'Duplicate compact food identity.')
            hashes[key]=digest(row);counts['foods']+=1;by_source[key[0]]+=1
            counts['complete']+=all(row['nutrients'][k] is not None for k in MACROS)
            counts['portions']+=len(row['portions'])
    require(counts==manifest['counts'],'Compact counts differ from manifest.')
    return {'manifest':manifest,'counts':counts,'by_source':by_source,
            'rows_sha256':hashlib.sha256(''.join(hashes[k] for k in sorted(hashes)).encode()).hexdigest()}


def verify_catalogue(db,plan):
    release=plan['manifest']['release_id']
    require(db.execute('select count(*) from public.serving_catalog_releases').fetchone()[0]==1,
            'Unexpected catalogue releases; setup will not replace them.')
    rows=db.execute('select source_key,source_food_id,row_sha256 from public.serving_foods where release_id=%s',(release,)).fetchall()
    actual=hashlib.sha256(''.join(r[2] for r in sorted(rows)).encode()).hexdigest()
    require(len(rows)==plan['counts']['foods'] and actual==plan['rows_sha256'],'Imported catalogue count/checksum differs.')
    counts=db.execute('''select count(*),count(*) filter(where calories_kcal is not null and protein_g is not null
        and carbohydrate_g is not null and fat_g is not null),coalesce(sum(jsonb_array_length(portions)),0)
        from public.serving_foods where release_id=%s''',(release,)).fetchone()
    require(tuple(counts)==tuple(plan['counts'][k] for k in ('foods','complete','portions')),'Imported nutrient/portion counts differ.')
    return {'release_id':release,**plan['counts'],'row_hash_aggregate':actual}


def check_setup_state(db,plan):
    if not db.execute("select to_regclass('public.serving_catalog_releases')").fetchone()[0]:return
    rows=db.execute('select id::text,manifest from public.serving_catalog_releases').fetchall()
    require(not rows or rows==[(plan['manifest']['release_id'],plan['manifest'])],
            'Existing catalogue differs from this approved release; setup will not replace it.')


def catalogue_status(db,plan):
    check_setup_state(db,plan)
    row=db.execute('select status from public.serving_catalog_releases where id=%s',(plan['manifest']['release_id'],)).fetchone()
    count=db.execute('select count(*) from public.serving_foods where release_id=%s',(plan['manifest']['release_id'],)).fetchone()[0]
    result={'release_id':plan['manifest']['release_id'],'status':row[0] if row else 'not_imported','stored_foods':count}
    print('CATALOGUE STATE: '+json.dumps(result,sort_keys=True),flush=True)
    return result


def setup_catalogue(db,bundle,plan):
    from platecoach_catalog.serving import import_bundle,publish_release
    # import_bundle verifies reconstructed stored contents, not only hash columns,
    # and owns its atomic transaction. Switch to the restricted ingest role first.
    status=catalogue_status(db,plan)['status']
    db.execute('set role platecoach_catalog_ingest')
    try:import_bundle(db,bundle,batch_size=500)
    finally:db.execute('reset role')
    report=verify_catalogue(db,plan)
    with db.transaction():
        # Approval is explicit in SETUP confirmation; validate source provenance
        # before approving only this manifest's three USDA rows.
        sources=sorted(plan['by_source'])
        rows=db.execute('''select source_key,publisher,license_id,source_url,license_url,rights_status from public.food_catalog_sources
            order by source_key for update''').fetchall()
        require([r[0] for r in rows]==sources and all(r[1:5]==('USDA','CC0-1.0',
            'https://fdc.nal.usda.gov/download-datasets/','https://creativecommons.org/publicdomain/zero/1.0/') for r in rows),
            'Source provenance differs; no source approval/publication attempted.')
        if status=='published':
            require(all(r[5]=='approved' for r in rows),'Published source approval was revoked; refusing automatic reapproval.')
        else:
            require(status in ('staged','not_imported'),'Release is not eligible for initial setup publication.')
            db.execute("update public.food_catalog_sources set rights_status='approved' where source_key=any(%s)",(sources,))
            db.execute('set local role platecoach_catalog_publisher')
            publish_release(db,plan['manifest']['release_id'])
            db.execute('reset role')
    # Frozen retry revalidates every stored content hash without altering foods.
    db.execute('set role platecoach_catalog_ingest')
    try:import_bundle(db,bundle,batch_size=500)
    finally:db.execute('reset role')
    require(db.execute("select status from public.serving_catalog_releases where id=%s",(plan['manifest']['release_id'],)).fetchone()[0]=='published',
            'Publication verification failed.')
    db.execute('set role authenticated')
    try:
        visible=db.execute('select count(*) from public.serving_foods where release_id=%s',(plan['manifest']['release_id'],)).fetchone()[0]
        require(visible==plan['counts']['foods'],'Authenticated catalogue visibility differs.')
    finally:db.execute('reset role')
    verify(db,allow_catalogue=True)
    print('CATALOGUE PUBLISHED AND VERIFIED: '+json.dumps(report,sort_keys=True))
    print('Database catalogue ready for FastAPI. Use dedicated nutrition/recommendation runtime credentials and verified JWT transaction claims; never use the migration account in the application.')


def runtime_child_environment(admin,passwords,publishable):
    from psycopg.conninfo import make_conninfo
    result={k:v for k,v in os.environ.items() if not k.startswith('PG') and k not in (
        'PLATECOACH_MIGRATION_DATABASE_URL','PLATECOACH_PREFERENCE_DATABASE_URL','DATABASE_URL','SUPABASE_SERVICE_ROLE_KEY')}
    result.update(SUPABASE_URL=f'https://{TARGET}.supabase.co',SUPABASE_JWT_ISSUER=f'https://{TARGET}.supabase.co/auth/v1',
                  SUPABASE_JWKS_URL=f'https://{TARGET}.supabase.co/auth/v1/.well-known/jwks.json',
                  SUPABASE_PUBLISHABLE_KEY=publishable,APP_ENV='local',PLATECOACH_PREFERENCE_MODE='disabled')
    for purpose,role in (('NUTRITION','platecoach_nutrition_writer'),('RECOMMENDATION','platecoach_recommendation_reader'),('PREFERENCE','platecoach_preference_writer')):
        if role not in passwords:continue
        # Deliberate allowlist: no admin user, password, options or service is copied.
        params={k:admin[k] for k in ('host','port','dbname','sslrootcert') if k in admin}
        params.update(user=role if admin['host']==f'db.{TARGET}.supabase.co' else role+'.'+TARGET,
                      password=passwords[role],sslmode='verify-full')
        result['PLATECOACH_'+purpose+'_DATABASE_URL']=make_conninfo(**params)
    return result


def runtime_port_open():
    import socket
    try:
        with socket.create_connection(('127.0.0.1',8000),timeout=.3):return True
    except OSError:return False


def stop_runtime(process,*,timeout=30):
    """Stop only our owned process group, then wait for its listener to close."""
    import subprocess,time,signal
    if process.poll() is None:
        if os.name=='nt':
            try:process.send_signal(signal.CTRL_BREAK_EVENT)
            except OSError:pass
        else:process.terminate()
        try:process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            if os.name=='nt':
                result=subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],
                    stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                require(result.returncode==0,'Owned backend process tree could not be stopped.')
            else:process.kill()
            process.wait(timeout=10)
    deadline=time.monotonic()+timeout
    while runtime_port_open():
        require(time.monotonic()<deadline,'Owned backend exited but port 8000 remains occupied; replacement not started.')
        time.sleep(.1)


def cleanup_hosted_fixtures(admin,subjects):
    """Owner-authorized cleanup; never used to assert runtime/RLS isolation."""
    from uuid import UUID
    subjects=[str(UUID(str(subject))) for subject in subjects]
    require(len(set(subjects))==2,'Cleanup requires two distinct authenticated subjects.')
    counts={}
    pattern=r'^PlateCoach authorized integration [0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
    with psycopg.connect(**admin) as db:
        # Meals cascade to their snapshots; workouts cascade to their exercises/sets.
        # Fixed table/field names, bound subjects, exact marker and reserved date.
        for table,field,day in (('meals','name','local_meal_date'),('workout_sessions','notes','local_workout_date')):
            from psycopg import sql
            result=db.execute(sql.SQL('delete from public.{} where user_id=any(%s::uuid[]) and {}=%s and {} ~ %s returning id').format(
                sql.Identifier(table),sql.Identifier(day),sql.Identifier(field)),(subjects,'2099-12-30',pattern))
            counts[table]=len(result.fetchall())
    print('Authorized marked fixture cleanup: '+json.dumps(counts,sort_keys=True)+'. Unmarked profiles/goals/weights preserved.')


def assert_owner_rows(rows,subject,label):
    require(isinstance(rows,list) and all(str(row.get('user_id'))==str(subject) for row in rows),
            'Cross-account '+label+' response contents failed isolation.')


def preference_runtime_evidence(child,subjects):
    """Read actual forced-RLS results using only the dedicated preference login."""
    result=[]
    for subject in subjects:
        with psycopg.connect(child['PLATECOACH_PREFERENCE_DATABASE_URL']) as db:
            with db.transaction():
                db.execute('set local role platecoach_preference_runtime')
                db.execute("select set_config('request.jwt.claims',%s,true)",(json.dumps({'sub':subject,'role':'authenticated'}),))
                rows=db.execute('select user_id,state,consent,reset_generation from platecoach_private.individual_preference_state order by user_id').fetchall()
                require(all(str(row[0])==subject for row in rows),'Preference forced RLS exposes another account.')
                foreign=db.execute('select user_id from platecoach_private.individual_preference_state where user_id=%s',(subjects[1-subjects.index(subject)],)).fetchall()
                require(not foreign,'Preference explicit foreign-owner query succeeded.')
                result.append(rows)
    return result


def cleanup_preference_fixtures(child,subjects,created):
    for subject,is_new in zip(subjects,created):
        if not is_new:continue
        with psycopg.connect(child['PLATECOACH_PREFERENCE_DATABASE_URL']) as db:
            db.execute('set local role platecoach_preference_runtime')
            db.execute("select set_config('request.jwt.claims',%s,true)",(json.dumps({'sub':subject,'role':'authenticated'}),))
            rows=db.execute('''delete from platecoach_private.individual_preference_state where user_id=%s
                and consent is null and state->'model'='null'::jsonb and state->'events'='[]'::jsonb
                and state->'presentations'='{}'::jsonb returning user_id''',(subject,)).fetchall()
            require(len(rows)==1,'Preference fixture changed unexpectedly; cleanup refused.')
            require(not db.execute('select user_id from platecoach_private.individual_preference_state').fetchall(),
                'Preference cleanup verification failed.')


def reconcile_test_fixtures(call,token,subject):
    """Fill absent setup fields through the authenticated API; preserve existing values."""
    rows=call('GET','/v1/profile',token)
    assert_owner_rows(rows,subject,'profile')
    require(len(rows)<=1,'Test profile returned multiple rows; inspect profile ownership before retrying.')
    current=rows[0] if rows else {}
    defaults={'age':30,'height_cm':170,'weight_kg':70,'sex':'male',
        'activity_id':'integration_fixture','goal_id':'maintenance','time_zone':'UTC'}
    missing=[key for key in defaults if current.get(key) is None or
             isinstance(current.get(key),str) and not current[key].strip()]
    attestation=current.get('adult_eligibility_attestation_version')
    if not current.get('adult_eligibility_attested_at'):missing.append('adult_eligibility_attested_at')
    if not attestation or not attestation.strip():missing.append('adult_eligibility_attestation_version')
    if missing:
        print('Reconciling authorized test profile missing fields: '+', '.join(missing)+'.')
        payload={key:default if key in missing else current[key] for key,default in defaults.items()}
        payload.update(adult_attested=True,attestation_version=attestation if attestation and attestation.strip() else 'authorized-test-fixture')
        call('PUT','/v1/profile',token,payload)
        rows=call('GET','/v1/profile',token)
        assert_owner_rows(rows,subject,'profile')
        require(len(rows)==1 and all(rows[0].get(k) is not None and rows[0].get(k)!='' for k in defaults)
                and rows[0].get('adult_eligibility_attested_at') and rows[0].get('adult_eligibility_attestation_version'),
                'Profile reconciliation did not persist required fields; inspect nutrition-writer profile grants and API validation.')
    day='2099-12-30'
    goals=call('GET','/v1/goals?local_date='+day,token)
    assert_owner_rows(goals,subject,'goal')
    if not goals:
        call('POST','/v1/goals',token,{'goal_id':'maintenance','time_zone':'UTC','bmr_kcal':1500,
            'tdee_kcal':2000,'calories_kcal':2000,'protein_g':100,'carbohydrate_g':250,'fat_g':60})
        goals=call('GET','/v1/goals?local_date='+day,token)
        assert_owner_rows(goals,subject,'goal')
        require(bool(goals),'Test goal insert was not visible; inspect goal effective date and owner RLS.')
    weights=call('GET','/v1/weight-logs',token)
    assert_owner_rows(weights,subject,'weight')
    if not weights:
        call('POST','/v1/weight-logs',token,{'logged_date':day,'weight_kg':70,'time_zone':'UTC'})
        weights=call('GET','/v1/weight-logs',token)
        assert_owner_rows(weights,subject,'weight')
        require(bool(weights),'Test weight insert was not visible; inspect authenticated PostgREST grants and RLS.')
    return rows,goals,weights


def run_runtime(child,*,test_hosted=False,cleanup=None):
    import subprocess,time,getpass,requests
    command=[sys.executable,'-m','uvicorn','platecoach_api.app:app','--app-dir','backend/src','--host','127.0.0.1','--port','8000']
    process=None
    def start():
        nonlocal process
        require(not runtime_port_open(),'Port 8000 is already in use; stop that backend before this workflow.')
        options={'creationflags':subprocess.CREATE_NEW_PROCESS_GROUP} if os.name=='nt' else {}
        process=subprocess.Popen(command,cwd=ROOT,env=child,**options)
        for _ in range(180):
            if process.poll() is not None:raise StopDeployment('Backend startup failed; no hosted test results claimed.')
            try:
                if requests.get('http://127.0.0.1:8000/health/live',timeout=1).status_code==200:return process
            except requests.RequestException:pass
            time.sleep(.25)
        raise StopDeployment('Backend did not become ready.')
    def call(method,path,token=None,body=None):
        response=requests.request(method,'http://127.0.0.1:8000'+path,
            headers={'Authorization':'Bearer '+token} if token else {},json=body,timeout=30)
        require(response.status_code in (200,201),
            f'Hosted prerequisite/API check failed: {method} {path.split("?")[0]} HTTP {response.status_code}. '
            'For 422 inspect the fixture/API contract; for 409/503 inspect restricted runtime grants and PostgREST access. Response bodies/tokens suppressed.')
        return response.json()
    try:
        process=start()
        if test_hosted:
            from uuid import uuid4,UUID
            import re
            tokens=[];subjects=[]
            for number in (1,2):
                email=getpass.getpass(f'Existing authorized TEST account {number} email (hidden): ').strip().lower()
                require(email in ('test1@platecoach.example','test2@platecoach.example'),
                    'Fixture reconciliation is restricted to the two authorized dedicated test accounts.')
                password=getpass.getpass('Test account password (hidden): ')
                response=requests.post(child['SUPABASE_URL']+'/auth/v1/token?grant_type=password',
                    headers={'apikey':child['SUPABASE_PUBLISHABLE_KEY']},json={'email':email,'password':password},timeout=20)
                require(response.status_code==200,'Test-account sign-in failed; account/password details suppressed.')
                data=response.json();tokens.append(data['access_token']);subjects.append(str(UUID(data['user']['id'])))
            require(subjects[0]!=subjects[1],'Use two different authorized test accounts.')
            require(cleanup is not None,'Authorized fixture cleanup must be configured.')
            require(requests.get('http://127.0.0.1:8000/v1/profile',timeout=10).status_code==401,'Unauthenticated access was accepted.')
            day='2099-12-30';meals=[];workouts=[];snapshots=[];setup=[]
            marker='PlateCoach authorized integration '+str(uuid4())
            pattern=r'PlateCoach authorized integration [0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}'
            for token,subject in zip(tokens,subjects):
                # Reuse the already completed run's setup and marked records.
                setup.append(reconcile_test_fixtures(call,token,subject))
                existing=call('GET','/v1/meals?local_date='+day,token)
                marked=[m for m in existing if re.fullmatch(pattern,m['name'])]
                meal=None
                for candidate in marked:
                    previous=call('GET',f"/v1/meals/{candidate['id']}/items",token)
                    assert_owner_rows(previous,subject,'meal snapshot')
                    if previous:meal=candidate;break
                if meal is None:
                    foods=call('GET','/v1/foods?q=rice',token)
                    food=next((f for f in foods if all(f[k] is not None for k in ('calories_kcal','protein_g','carbohydrate_g','fat_g'))),None)
                    require(food is not None,'No complete real rice food found for test.')
                    meal=call('POST','/v1/meals',token,{'local_date':day,'time_zone':'UTC','name':marker,
                        'items':[dict((k,food[k]) for k in ('release_id','source_key','source_food_id'))|{'grams':1}]})
                meals.append(meal['id'])
                items=call('GET',f"/v1/meals/{meal['id']}/items",token)
                require(bool(items),'Own historical snapshot is missing.')
                assert_owner_rows(items,subject,'meal snapshot');snapshots.append(items)
                weights=call('GET','/v1/weight-logs',token);assert_owner_rows(weights,subject,'weight')
                require(bool(weights),'No existing weight fixture; weight isolation evidence would be empty.')
                sessions=call('GET','/v1/workouts',token);assert_owner_rows(sessions,subject,'workout')
                marked=[w for w in sessions if w['local_workout_date']==day and re.fullmatch(pattern,w['notes'])]
                if not marked:
                    marked=call('POST','/v1/workouts',token,{'local_workout_date':day,'notes':marker})
                workouts.append(marked[0]['id'])
            def verify():
                for i,token in enumerate(tokens):
                    profile,goals,weights=setup[i]
                    require(call('GET','/v1/profile',token)==profile,'Test profile changed/lost across verification.')
                    require(call('GET','/v1/goals?local_date='+day,token)==goals,'Test goals changed/lost across verification.')
                    require(call('GET','/v1/weight-logs',token)==weights,'Test weights changed/lost across verification.')
                    own=call('GET',f'/v1/meals/{meals[i]}/items',token)
                    require(own==snapshots[i],'Restart changed/lost historical snapshots.')
                    require(call('GET',f'/v1/meals/{meals[1-i]}/items',token)==[],
                        'Cross-account historical snapshots were visible.')
                    visible=call('GET','/v1/meals?local_date='+day,token)
                    require(meals[i] in [m['id'] for m in visible] and meals[1-i] not in [m['id'] for m in visible],
                        'Meal list contents failed two-account isolation.')
                    sessions=call('GET','/v1/workouts',token);assert_owner_rows(sessions,subjects[i],'workout')
                    require(workouts[i] in [w['id'] for w in sessions] and workouts[1-i] not in [w['id'] for w in sessions],
                        'Workout list contents failed two-account isolation.')
                    assert_owner_rows(call('GET','/v1/weight-logs',token),subjects[i],'weight')
            preferences_enabled=bool(child.get('PLATECOACH_PREFERENCE_DATABASE_URL'))
            if preferences_enabled:
                initial=preference_runtime_evidence(child,subjects)
                created=[not rows for rows in initial]
                for i,token in enumerate(tokens):
                    status=call('GET','/v1/preferences/model',token)
                    require(status['mode']=='disabled' and not status['authorized'],
                            'Experimental collection or test-account authorization unexpectedly enabled.')
                    if created[i]:call('DELETE','/v1/preferences/model',token)
                    response=requests.post('http://127.0.0.1:8000/v1/preferences/feedback',
                        headers={'Authorization':'Bearer '+token},json={'presentation_id':'disabled-test','outcome':'skipped'},timeout=20)
                    require(response.status_code==403,'Disabled preference feedback was accepted.')
                    rec=call('POST','/v1/recommendations',token,{'local_date':day,'time_zone':'UTC','occasion':'lunch'})
                    require(rec['mode']=='disabled' and rec['presentation'] is None,'Disabled deterministic fallback produced a collection presentation.')
                preference_before=preference_runtime_evidence(child,subjects)
                require(all(preference_before),'Preference rows did not persist for both accounts.')
            verify()
            stop_runtime(process);process=None
            process=start();verify()
            if preferences_enabled:
                require(preference_runtime_evidence(child,subjects)==preference_before,
                        'Preference state/reset generation changed or disappeared after restart.')
                cleanup_preference_fixtures(child,subjects,created)
                print('PASS durable preference forced-RLS two-account isolation, restart recovery, disabled feedback/collection and fixture cleanup. No synthetic interactions or model training.')
            cleanup(subjects)
            for token in tokens:
                require(not any(re.fullmatch(pattern,m['name']) for m in call('GET','/v1/meals?local_date='+day,token)),
                    'Marked meal cleanup verification failed.')
                require(not any(w['local_workout_date']==day and re.fullmatch(pattern,w['notes']) for w in call('GET','/v1/workouts',token)),
                    'Marked workout cleanup verification failed.')
            for i,token in enumerate(tokens):
                require(call('GET',f'/v1/meals/{meals[i]}/items',token)==[],'Marked snapshot cleanup failed.')
            print('PASS hosted response-content two-account isolation, historical snapshot restart persistence, marked fixture reconciliation and cleanup. Existing unmarked setup records preserved. Backend remains running; migration eight/third runtime role require separate authorization.')
        return process.wait()
    finally:
        if process is not None:stop_runtime(process)


def configure_runtime(*,rotate=True,test_hosted=False,preferences=False):
    import getpass,logging,subprocess
    from psycopg import sql
    stage='local configuration';rotation_committed=False
    try:
        require(sys.stdin.isatty(),'Interactive terminal required; redirected secrets are prohibited.')
        if preferences and not os.environ.get('PLATECOACH_MIGRATION_DATABASE_URL'):
            os.environ['PLATECOACH_MIGRATION_DATABASE_URL']=getpass.getpass('Authorized migration connection (hidden; process memory only): ')
        require(bool(os.environ.get('PLATECOACH_MIGRATION_DATABASE_URL')),'Migration process variable is required for the approved runtime-password configuration only.')
        admin=connection_parameters(os.environ['PLATECOACH_MIGRATION_DATABASE_URL'])
        migrations=load_migrations(approved_only=True)
        roles=('platecoach_nutrition_writer','platecoach_recommendation_reader')
        stage='publishable key validation'
        publishable=(os.environ.get('SUPABASE_PUBLISHABLE_KEY') or getpass.getpass('Supabase publishable key (hidden): ')).strip()
        require(publishable.startswith('sb_publishable_'),'A publishable key is required; service keys are prohibited.')
        stage='administrative connection'
        with psycopg.connect(**admin,autocommit=True) as db:
            stage='read-only committed-baseline verification'
            with db.transaction():
                db.execute('set transaction read only')
                # Runtime configuration must allow existing Auth/app records;
                # the first-deployment preflight intentionally forbids them.
                applied_preferences=committed_runtime_baseline(db,migrations,preferences=preferences)
            if preferences:roles=roles+('platecoach_preference_writer',)
            action='rotate ONLY the two runtime passwords' if rotate else 'reuse existing runtime passwords'
            tests=' and run the authorized two-account hosted integration checks' if test_hosted else ''
            print('Will '+action+', verify their connections, then start localhost FastAPI'+tests+'. No migrations or catalogue changes.')
            if rotate and input(f'Type ROTATE RUNTIME PASSWORDS {TARGET}: ').strip()!=f'ROTATE RUNTIME PASSWORDS {TARGET}':
                print('Cancelled; no passwords changed.');return 0
            passwords={}
            stage='runtime password input'
            for role in roles:
                new_password=rotate or (preferences and role=='platecoach_preference_writer' and not applied_preferences)
                password=getpass.getpass(role+(' new' if new_password else ' existing')+' password (hidden): ')
                require(len(password)>=20 and '\x00' not in password,'Password must contain at least 20 characters.')
                if new_password:require(password==getpass.getpass('Repeat password: '),'Passwords differ.')
                require(password not in passwords.values(),'Use a different password for each role.')
                passwords[role]=password
            if preferences:
                stage='eighth migration and preference role integration'
                deploy_preferences(db,migrations,passwords['platecoach_preference_writer'])
            if rotate:
              stage='atomic runtime password rotation'
              with db.transaction():
                for role in roles:
                    # libpq creates the SCRAM verifier locally; plaintext never
                    # appears in a SQL statement or a command-line argument.
                    verifier=db.pgconn.encrypt_password(passwords[role].encode(),role.encode(),b'scram-sha-256').decode()
                    db.execute(sql.SQL('alter role {} password {}').format(sql.Identifier(role),sql.Literal(verifier)))
              rotation_committed=True
              print('Both runtime passwords committed. Store your entered passwords in your password manager; this workflow saves no secret files.')
        child=runtime_child_environment(admin,passwords,publishable)
        stage='restricted runtime connection verification'
        from platecoach_api.runtime_db import create_runtime_pool
        # Validate with the same factory as application startup. Suppress driver
        # connection diagnostics so upstream errors cannot echo secret material.
        logger=logging.getLogger('psycopg.pool');previous=logger.disabled;logger.disabled=True
        changed={k:os.environ.get(k) for k in child if k.startswith('PLATECOACH_')}
        try:
            for k in changed:os.environ[k]=child[k]
            for purpose in (('nutrition','recommendation','preferences') if preferences else ('nutrition','recommendation')):
                pool=create_runtime_pool(purpose)
                try:
                    pool.open(wait=True,timeout=20)
                    with pool.connection() as connection:
                        with connection.transaction():
                            connection.execute('set transaction read only')
                            require(not connection.execute("select has_table_privilege(current_user,'public.workout_sessions','SELECT')").fetchone()[0],
                                    'Runtime role reaches workout data.')
                    print(purpose+' runtime identity, TLS connection and restricted permissions verified.')
                finally:pool.close()
        finally:
            logger.disabled=previous
            for k,old in changed.items():
                if old is None:os.environ.pop(k,None)
                else:os.environ[k]=old
        print('Starting FastAPI on http://127.0.0.1:8000 ; experimental preference collection disabled. Ctrl+C stops the backend. Secrets exist only in process memory.')
        stage='backend startup and hosted tests'
        return run_runtime(child,test_hosted=test_hosted,cleanup=lambda subjects:cleanup_hosted_fixtures(admin,subjects))
    except KeyboardInterrupt:
        print('Interrupted. If password rotation committed, the entered role passwords remain active.');return 130
    except Exception as error:
        print('STOP during '+stage+'.')
        if isinstance(error,StopDeployment):print(str(error))
        else:
            from diagnose_supabase_connection import safe_error
            # Existing allowlist classifier emits labels/hints, never raw text.
            print(json.dumps(safe_error(error),sort_keys=True))
        print('Runtime password rotation committed; entered passwords remain active.' if rotation_committed else
              'No runtime password rotation committed in this attempt.')
        return 2


DEMO_FILE='202611300001_isolated_demo_sessions.sql'
DEMO_SHA='b96fd3d0bfae232a927dd7cec843af610ba5f7f509a6b96a5ed5f70a0de30fe1'
RENDER_DEMO_SERVICE='srv-dc6kr2navr4c73bjhg90'


def demo_migration():
    raw=(ROOT/'supabase/migrations'/DEMO_FILE).read_bytes()
    manifest=json.loads((ROOT/'supabase/pending-demo.json').read_text())
    require(hashlib.sha256(raw).hexdigest()==DEMO_SHA and manifest['sha256']==DEMO_SHA
            and manifest['file']==DEMO_FILE,'Isolated demo migration differs from its reviewed pin.')
    return ('202611300001',DEMO_FILE,raw.decode('utf-8-sig'))


def execute_demo_migration(db,body):
    """Execute the exact pinned file, reporting its failed public SQL statement."""
    require(hashlib.sha256((ROOT/'supabase/migrations'/DEMO_FILE).read_bytes()).hexdigest()==DEMO_SHA,'Demo SQL pin differs.')
    head,separator,tail=body.partition('end $$;')
    require(bool(separator),'Pinned demo DO boundary differs.')
    statements=[head+separator]+[s.strip()+';' for s in tail.split(';') if s.strip()]
    actor=db.execute('select current_user').fetchone()[0]
    actor_label=actor if actor=='postgres' else 'non-postgres migration identity'
    for number,statement in enumerate(statements,1):
        clean=re.sub(r'--[^\n]*','',statement).strip()
        try:db.execute(statement)
        except psycopg.errors.InsufficientPrivilege as error:
            # SQL comes exclusively from the hash-pinned, credential-free file.
            reason=getattr(error.diag,'message_primary','')
            known=('permission denied to create role','permission denied for schema public',
                   'permission denied for database postgres','must be owner of table serving_foods',
                   'must be owner of table serving_catalog_releases','must be owner of table food_catalog_sources')
            detail=reason if reason in known else 'Server permission detail suppressed; inspect the reported pinned statement.'
            raise StopDeployment(f'PostgreSQL42501; effective role={actor_label}; pinned demo statement {number}: {clean} Missing permission: {detail} Transaction will roll back.') from None


def verify_demo_schema(db):
    from platecoach_api.hosted_demo import validate_runtime
    role='platecoach_demo_runtime'
    require(db.execute("select relrowsecurity,relforcerowsecurity,relowner<>%s::regrole from pg_class where oid='platecoach_demo.sessions'::regclass",(role,)).fetchone()==(True,True,True),
            'Demo session RLS or ownership is unsafe.')
    objects=db.execute("select c.relname,c.relkind from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname='platecoach_demo' and c.relkind in ('r','p','v','m','f') order by 1").fetchall()
    require(objects==[('sessions','r')],'Unexpected objects exist in the private demo schema.')
    require(db.execute("select count(*) from pg_policies where schemaname='platecoach_demo' and tablename='sessions'").fetchone()[0]==1,
            'Unexpected demo isolation policies.')
    require(not db.execute("select exists(select 1 from pg_namespace where nspname='platecoach_demo' and (has_schema_privilege('anon',oid,'USAGE') or has_schema_privilege('authenticated',oid,'USAGE')))").fetchone()[0],
            'Demo schema is exposed to direct API roles.')
    db.execute('set local role platecoach_demo_runtime')
    try:
        validate_runtime(db)
        require(not db.execute("select exists(select 1 from pg_namespace where nspname not like 'pg_%' and nspname<>'information_schema' and has_schema_privilege(current_user,oid,'CREATE'))").fetchone()[0],
                'Demo role can create database objects.')
        require(db.execute('select count(*) from platecoach_demo.sessions').fetchone()[0]==0,
                'Demo records visible without a session namespace.')
        for table in ('serving_foods','serving_catalog_releases','food_catalog_sources'):
            require(not db.execute("select has_table_privilege(current_user,%s,'INSERT,UPDATE,DELETE,TRUNCATE,TRIGGER')",('public.'+table,)).fetchone()[0],
                    'Demo role can modify catalogue data.')
        release=db.execute('select id,expected_foods from public.serving_catalog_releases where status=%s',('published',)).fetchall()
        require(release==[(CATALOGUE_RELEASE,13648)] or
                (len(release)==1 and str(release[0][0])==CATALOGUE_RELEASE and release[0][1]==13648),
                'Expected published USDA release is not visible to the demo role.')
        require(db.execute('select count(*) from public.serving_foods where release_id=%s',(CATALOGUE_RELEASE,)).fetchone()[0]==13648,
                'Published USDA visibility is incomplete.')
    finally:db.execute('reset role')


def demo_baseline(db,migrations):
    expected=[(v,n,PINS[n]) for v,n,_ in migrations]
    actual=db.execute('select version,name,sha256 from platecoach_migrations.applied order by version').fetchall()
    pref=preference_migration()
    with_preference=expected+[(pref[0],pref[1],PREFERENCE_SHA)]
    demo=demo_migration();entry=(demo[0],demo[1],DEMO_SHA)
    require(actual in (expected,with_preference,expected+[entry],with_preference+[entry]),
            'Hosted migration history differs; no existing migration will be executed or adopted.')
    require(history(db)==[(r[0],) for r in actual],'Hosted migration ledgers disagree.')
    recorded=db.execute('select target_ref,schema_sha256 from platecoach_migrations.deployment where singleton').fetchone()
    require(recorded and recorded[0]==TARGET,'Committed target identity differs.')
    require(170000<=db.info.server_version<180000,'Reviewed PostgreSQL 17 required.')
    reconcile_fingerprint(db,recorded[1],schema_state(db))
    applied=actual[-1]==entry
    if applied:verify_demo_schema(db)
    else:
        require(db.execute("select to_regclass('platecoach_demo.sessions'),to_regrole('platecoach_demo_runtime')").fetchone()==(None,None),
                'Untracked demo storage or role exists; refusing adoption or reset.')
    return applied


def render_http_failure(response,action):
    """Fixed diagnostics only: never emit response bodies, headers or credentials."""
    status=response.status_code
    hint={401:'API key was not accepted. Use the actual Render API key value, not its name or a Supabase key.',
          403:'Permission denied. The key needs Services Read, environment/secret Write and Deploys Run in the workspace containing platecoach-api.',
          404:'Service not visible. Check that the key belongs to the workspace containing srv-dc6kr2navr4c73bjhg90.',
          429:'Render rate limit reached. Wait before retrying.',
          402:'Render requested billing authorization. Stop; paid services are excluded.'}.get(status,
          'Render returned an unexpected HTTP response. No raw server details are emitted.')
    return f'Render {action} failed; HTTP {status}. '+hint


def configure_render_demo(*,resume_only=False):
    """Owner-run private credential input; only the new demo role and exact free service."""
    import getpass,logging
    from psycopg import sql
    from psycopg.conninfo import make_conninfo
    import requests
    stage='private credential input';committed=False
    pool=None;logger=logging.getLogger('psycopg.pool');prior_logging=logger.disabled
    try:
        require(sys.stdin.isatty(),'Use an interactive terminal; credentials must not be redirected.')
        if resume_only:
            host=getpass.getpass('Existing Supabase database host only (hidden): ').strip().lower()
            require(host==f'db.{TARGET}.supabase.co' or bool(re.fullmatch(r'[a-z0-9.-]+\.pooler\.supabase\.com',host)), 'Expected the existing target direct/session-pooler hostname.')
            password=getpass.getpass('platecoach_demo_runtime EXISTING password (raw; hidden): ')
            require(bool(password),'Existing demo password required. No password will be changed.')
            admin={'host':host,'port':'5432','dbname':'postgres','sslrootcert':os.getenv('PLATECOACH_MIGRATION_CA_FILE') or 'system'}
        else:
            admin=read_migration_connection();migrations=load_migrations(approved_only=True);demo=demo_migration()
        api='https://api.render.com/v1/services/'+RENDER_DEMO_SERVICE
        stage='read-only Render identity and free plan verification'
        token=os.getenv('RENDER_API_KEY')
        for attempt in range(3):
            token=(token or getpass.getpass('Render API key VALUE (hidden; exact free service only): ')).strip()
            if len(token)>1 and token[0]==token[-1] and token[0] in ('"',"'"):token=token[1:-1].strip()
            if token.lower().startswith('bearer '):token=token[7:].strip()
            require(bool(token) and '\r' not in token and '\n' not in token,'A single Render API key value is required.')
            headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'}
            response=requests.get(api,headers=headers,timeout=30,allow_redirects=False)
            if response.status_code==200:break
            message=render_http_failure(response,'service lookup')
            if response.status_code not in (401,403,404) or attempt==2:raise StopDeployment(message)
            print(message)
            print('Retry only the API key privately; database input is retained in memory. No database connection or writes attempted.')
            token=None
        service=response.json()
        require(service.get('id')==RENDER_DEMO_SERVICE and service.get('name')=='platecoach-api'
                and service.get('type')=='web_service' and service.get('branch')=='fresh-main'
                and service.get('repo','').removesuffix('.git')=='https://github.com/noirwave-void/platecoach'
                and service.get('serviceDetails',{}).get('plan')=='free','Render service identity, source or free plan differs.')
        if not resume_only:
            stage='read-only Supabase baseline reconciliation'
            with psycopg.connect(**admin,autocommit=True) as db:
                with db.transaction():
                    db.execute('set transaction read only')
                    applied=demo_baseline(db,migrations)
                password=getpass.getpass('platecoach_demo_runtime '+('existing' if applied else 'new')+' password (hidden): ')
                require(len(password)>=24 and '\x00' not in password,'Demo role password must contain at least 24 characters.')
                if not applied:
                    require(password==getpass.getpass('Repeat new demo password: '),'Passwords differ; no writes performed.')
                    print('Only the pinned isolated synthetic-demo storage migration and its new restricted login will be applied. No original migrations, catalogue changes or existing-password rotation.')
                    confirmation=f'CONNECT DEMO {TARGET} TO RENDER {RENDER_DEMO_SERVICE}'
                    require(input('Type '+confirmation+': ').strip()==confirmation,'Confirmation differs; no writes performed.')
                    stage='atomic isolated demo storage and restricted login configuration'
                    with db.transaction():
                        require(db.execute('select pg_try_advisory_xact_lock(61128002)').fetchone()[0],'Another schema operation is active.')
                        require(not demo_baseline(db,migrations),'Demo state changed; rerun with its existing password.')
                        stage='PostgreSQL17 non-inheriting creator verification access'
                        db.execute("set local createrole_self_grant='set'")
                        stage='pinned isolated demo migration execution'
                        execute_demo_migration(db,demo[2])
                        stage='new demo login configuration'
                        verifier=db.pgconn.encrypt_password(password.encode(),b'platecoach_demo_runtime',b'scram-sha-256').decode()
                        db.execute(sql.SQL('alter role platecoach_demo_runtime login password {}').format(sql.Literal(verifier)))
                        stage='restricted demo role and schema verification'
                        verify_demo_schema(db)
                        db.execute('insert into supabase_migrations.schema_migrations(version,statements,name) values(%s,%s,%s)',(demo[0],[demo[2]],demo[1]))
                        db.execute('insert into platecoach_migrations.applied(version,name,sha256) values(%s,%s,%s)',(demo[0],demo[1],DEMO_SHA))
                        db.execute('update platecoach_migrations.deployment set schema_sha256=%s where singleton',(fingerprint(schema_state(db)),))
                    committed=True
                with db.transaction():
                    db.execute('set transaction read only');require(demo_baseline(db,migrations),'Demo migration tracking failed.')
        role='platecoach_demo_runtime'
        params={k:admin[k] for k in ('host','port','dbname') if k in admin}
        params.update(user=role if admin['host']==f'db.{TARGET}.supabase.co' else role+'.'+TARGET,
                      password=password,sslmode='verify-full',sslrootcert=admin.get('sslrootcert','system'))
        pem=None
        if params['sslrootcert']!='system':
            import ssl
            pem=Path(params['sslrootcert']).read_text(encoding='ascii')
            require(len(pem)<=262144 and 'PRIVATE KEY' not in pem,'Only the public CA certificate bundle may be transferred to Render.')
            ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT).load_verify_locations(cadata=pem)
        runtime=make_conninfo(**params)
        stage='restricted runtime connection and actual USDA catalogue verification'
        from platecoach_api.runtime_db import create_runtime_pool
        from platecoach_api.hosted_demo import load_hosted_foods,validate_runtime
        variable='PLATECOACH_DEMO_DATABASE_URL';previous=os.environ.get(variable)
        logger.disabled=True
        try:
            os.environ[variable]=runtime;pool=create_runtime_pool('demo')
            # Direct connection retains the actual TLS/auth exception, which a
            # background pool retry would otherwise replace with PoolTimeout.
            stage='dedicated runtime TLS/authentication and role verification'
            with psycopg.connect(**params,autocommit=True,connect_timeout=15) as direct:validate_runtime(direct)
            stage='published USDA catalogue verification'
            pool.open();pool.wait(timeout=30)
            foods,total=load_hosted_foods(pool)
            require((total,len(foods))==(13648,13588),'Actual published USDA counts differ.')
        finally:
            if pool is not None:pool.close();pool=None
            if previous is None:os.environ.pop(variable,None)
            else:os.environ[variable]=previous
        stage='secure transfer of the dedicated runtime connection to Render'
        render_runtime=make_conninfo(**dict(params,sslrootcert='system'))
        response=requests.put(api+'/env-vars/PLATECOACH_DEMO_DATABASE_URL',headers=headers,json={'value':render_runtime},timeout=30)
        require(response.status_code==200,render_http_failure(response,'secret update')+' Rerun with the SAME demo password.')
        if pem:
            response=requests.put(api+'/env-vars/PLATECOACH_DEMO_CA_PEM',headers=headers,json={'value':pem},timeout=30)
            require(response.status_code==200,render_http_failure(response,'public CA transfer')+' Reuse the SAME demo password on retry.')
        stage='requesting free Render deployment'
        response=requests.post(api+'/deploys',headers=headers,json={'clearCache':'do_not_clear'},timeout=30)
        require(response.status_code in (200,201),render_http_failure(response,'deploy request')+' Database and secret are configured; resume from Render.')
        print('Verified restricted runtime and published USDA 13648 foods / 13588 complete. '+('Migration ledger not accessed in restricted-only resume.' if resume_only else 'Committed history verified.'))
        print('Exact free Render service configured and deploy requested: https://platecoach-api.onrender.com')
        print('Existing runtime passwords, seven baseline migrations, pending preference migration and published catalogue preserved. No credentials printed or saved locally.')
        return 0
    except KeyboardInterrupt:
        print('Interrupted. Reconcile the tracked demo migration before retrying; keep the entered demo password if committed.');return 130
    except Exception as error:
        print('STOP during '+stage+'.')
        if isinstance(error,StopDeployment):print(str(error))
        elif getattr(error,'sqlstate',None)=='42501':
            print('PostgreSQL permission denied; SQLSTATE=42501. The named SQL stage was denied; this is not a firewall or password diagnosis. Transactional demo changes were not committed unless explicitly reported committed.')
        else:
            from diagnose_supabase_connection import safe_error
            print(json.dumps(safe_error(error),sort_keys=True))
        print('New demo storage/login committed; retry with its SAME entered password.' if committed else 'No existing runtime passwords rotated. No automatic reset or migration replay.')
        return 2
    finally:logger.disabled=prior_logging


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    mode_args=parser.add_mutually_exclusive_group()
    mode_args.add_argument('--resume-render-demo',action='store_true',help='Use only the committed demo role and existing password; no administrative connection, schema changes or credential rotation.')
    mode_args.add_argument('--connect-render-demo',action='store_true',help='Privately configure only isolated demo storage/login and the exact owner-approved free Render service; no baseline replay, import or existing-password rotation.')
    mode_args.add_argument('--setup',action='store_true',help='Explicitly approve schema, compact import, USDA source approval and publication together.')
    mode_args.add_argument('--resume-setup',action='store_true',help='Resume the already-authorized exact setup; requires all seven committed migrations and never executes migration SQL.')
    mode_args.add_argument('--check-only',action='store_true',help='Read-only rollback/state and preflight verification; no migrations or import.')
    mode_args.add_argument('--configure-runtime',action='store_true',help='Interactively authorize runtime-password rotation, verify runtime connections, then start FastAPI. No migrations or ingestion.')
    mode_args.add_argument('--start-runtime',action='store_true',help='Start with existing runtime passwords entered securely; no password changes.')
    mode_args.add_argument('--integrate-preferences',action='store_true',help='Apply authorized pinned migration eight, provision only its login, and run hosted integration with beta disabled.')
    mode_args.add_argument('--resume-hosted-tests',action='store_true',help='Resume authorized hosted integration checks using existing runtime passwords; never rotates passwords.')
    parser.add_argument('--test-hosted',action='store_true',help='Use two existing authorized test accounts entered privately; write marked test records and verify restart.')
    args=parser.parse_args(argv)
    if args.resume_render_demo:return configure_render_demo(resume_only=True)
    if args.connect_render_demo:return configure_render_demo()
    if args.integrate_preferences:return configure_runtime(rotate=False,test_hosted=True,preferences=True)
    if args.configure_runtime or args.start_runtime or args.resume_hosted_tests:
        return configure_runtime(rotate=args.configure_runtime,test_hosted=args.test_hosted or args.resume_hosted_tests)
    require(not args.test_hosted,'Hosted tests require --configure-runtime or --start-runtime.')
    args.setup=args.setup or args.resume_setup
    stage='local checks'
    try:
        migrations=load_migrations(approved_only=args.resume_setup)
        bundle=ROOT/'data/serving/usda-final-v1'
        plan=catalogue_plan(bundle) if args.setup else None
        dsn=os.environ.get('PLATECOACH_MIGRATION_DATABASE_URL')
        require(bool(dsn), 'PLATECOACH_MIGRATION_DATABASE_URL is absent from this process environment.')
        params=connection_parameters(dsn)
        stage='TLS connection'
        with psycopg.connect(**params,autocommit=True) as db:
            stage='read-only preflight'
            with db.transaction():
                db.execute('set transaction read only')
                db.execute("set local statement_timeout='30s'")
                if args.resume_setup:
                    require(history(db)==[(v,) for v,_,_ in migrations],
                            'Resume requires the seven committed migration versions; no migration execution permitted.')
                    catalogue_status(db,plan)
                mode,before,version=preflight(db,migrations,allow_catalogue=args.setup)
                if args.setup:check_setup_state(db,plan)
            print(f'Target {TARGET}; baseline {BASELINE}; PostgreSQL {version}; seven hashes match.')
            if mode=='fresh':
                print('ROLLBACK/EMPTY STATE VERIFIED: no application objects, runtime roles, private namespaces or applied versions remain.',flush=True)
            if args.check_only:
                print('Read-only verification complete. No changes applied.');return 0
            if mode=='already_applied' and not args.setup:
                print('All seven migrations already tracked; schema fingerprint and security checks match. No writes performed.')
                return 0
            if args.resume_setup:
                require(mode=='already_applied','Resume requires an exact committed deployment; no migrations will run.')
            print('Hosted preflight passed. No persistent test users will be created.')
            confirmation=f'{CONFIRMATION} BASELINE {BASELINE}'
            if args.setup:
                release=plan['manifest']['release_id']
                confirmation=f'SETUP {TARGET} BASELINE {BASELINE} IMPORT {release} APPROVE USDA SOURCES AND PUBLISH'
                if not args.resume_setup:
                    print('Approval scope: seven schema migrations if absent; compact USDA import; source rights approval; verified publication.')
                    print(json.dumps({'baseline':BASELINE,'migration_sha256':PINS,'catalogue':plan},sort_keys=True))
            if args.resume_setup:
                print('Resuming existing owner authorization for the pinned baseline/release; migration execution is disabled.')
            else:
                require(sys.stdin.isatty(), 'Interactive confirmation required; redirected/noninteractive input is prohibited.')
                if input(f'Type exactly {confirmation} to continue: ').strip()!=confirmation:
                    print('Cancelled. No changes applied.')
                    return 0
            stage='resume verification (existing schema already committed)' if args.resume_setup else 'atomic deployment (commit outcome must be reconciled if connection is lost)'
            with db.transaction():
                db.execute("set local lock_timeout='10s'")
                db.execute("set local statement_timeout='180s'")
                require(db.execute('select pg_try_advisory_xact_lock(61128002)').fetchone()[0], 'Another schema deployment holds the deployment lock.')
                repeated,now,_=preflight(db,migrations,allow_catalogue=args.setup)
                require(repeated==mode and now==before, 'Hosted state changed since confirmation; no deployment attempted.')
                if args.setup:check_setup_state(db,plan)
                # Validated SQL assumes public with pg_catalog implicitly searched first.
                db.execute('set local search_path=public')
                if mode=='fresh':
                    require(not args.resume_setup,'Resume cannot execute migration SQL.')
                    # SET-only creator memberships are explicit; INHERIT remains
                    # false. Required for role-scoped verification on PG17.
                    db.execute("set local createrole_self_grant='set'")
                    for _,name,sql in migrations:
                        print('Applying '+name,flush=True)
                        db.execute(sql)
                    verify(db)
                    track(db,migrations)
                require(history(db)==[(v,) for v,_,_ in migrations], 'Migration tracking verification failed.')
            stage='post-commit read-only verification'
            with db.transaction():
                db.execute('set transaction read only')
                mode,_,_=preflight(db,migrations,allow_catalogue=args.setup)
                require(mode=='already_applied', 'Post-commit reconciliation failed.')
            print('VERIFIED: seven committed schema migrations, hash ledger and Supabase migration history; no migrations repeated.' if args.resume_setup else
                  'COMMITTED: seven schema migrations, hash ledger and Supabase migration history verified.')
            if args.setup:
                stage='catalogue import/source approval/publication (schema already committed)'
                setup_catalogue(db,bundle,plan)
                return 0
            print('Tables/RLS, runtime permissions, serving FKs and indexes checked. Catalogue remains empty and unpublished.')
            print('No hosted Auth-user/JWT/PostgREST behavior was tested; R-45/release gates are not declared complete.')
        return 0
    except StopDeployment as error:
        print('STOP: '+str(error))
        if stage=='post-commit read-only verification':
            print('The migration transaction already committed. Reconcile tracking and verification before further changes.')
        elif stage.startswith('atomic deployment'):
            print('The deployment transaction was aborted; its migrations and tracking writes were rolled back.')
        elif stage.startswith('catalogue'):
            print('Schema already committed. Import/publication have separate transactions; reconcile the approved release before retrying. No reset attempted.')
        elif stage.startswith('resume verification'):
            print('Existing migrations remain committed. No schema or migration-tracking writes were attempted.')
        return 2
    except KeyboardInterrupt:
        print('Interrupted. Reconcile migration tracking before retrying; commit outcome may be unknown.')
        return 130
    except Exception as error:
        # Never output exception text/traceback/diag/DSN; libpq messages can echo credentials.
        sqlstate=getattr(error,'sqlstate',None)
        safe_state=sqlstate if isinstance(sqlstate,str) and re.fullmatch('[0-9A-Z]{5}',sqlstate) else 'unavailable'
        print(f'STOP during {stage}; SQLSTATE={safe_state}. Raw exception details suppressed.')
        assertion=reviewed_assertion(error)
        if assertion:print('REVIEWED MIGRATION ASSERTION: '+assertion)
        print('If failure occurred during commit or post-commit checks, reconcile tracking before any retry. No automatic repair/reset.')
        return 3


if __name__=='__main__':
    raise SystemExit(main())
