"""Exact PostgreSQL 17 / pg_stat_statements 1.11 monitoring exception.

Reviewed against REL_17_12 contrib SQL and C privilege gate. No version/name-only
allowlist: definitions, catalog ownership, C binding, dependencies, roles,
runtime masking and PostgREST isolation must all pass on every evaluation.
"""
import base64
import json
import os
from pathlib import Path
import re
import urllib.request
import urllib.error

VIEW_NAMES=('pg_stat_statements','pg_stat_statements_info')
PGSS_NAMES='''userid dbid toplevel queryid query plans total_plan_time min_plan_time max_plan_time mean_plan_time stddev_plan_time calls total_exec_time min_exec_time max_exec_time mean_exec_time stddev_exec_time rows shared_blks_hit shared_blks_read shared_blks_dirtied shared_blks_written local_blks_hit local_blks_read local_blks_dirtied local_blks_written temp_blks_read temp_blks_written shared_blk_read_time shared_blk_write_time local_blk_read_time local_blk_write_time temp_blk_read_time temp_blk_write_time wal_records wal_fpi wal_bytes jit_functions jit_generation_time jit_inlining_count jit_inlining_time jit_optimization_count jit_optimization_time jit_emission_count jit_emission_time jit_deform_count jit_deform_time stats_since minmax_stats_since'''.split()
PGSS_TYPES=[('oid' if n in ('userid','dbid') else 'boolean' if n=='toplevel' else 'text' if n=='query'
             else 'numeric' if n=='wal_bytes' else 'timestamp with time zone' if n.endswith('stats_since')
             else 'double precision' if ('time' in n) else 'bigint') for n in PGSS_NAMES]
EXPECTED={
    'pg_stat_statements': {'names':PGSS_NAMES,'types':PGSS_TYPES,'inputs':['boolean'],
                           'argnames':['showtext']+PGSS_NAMES,'modes':['i']+['o']*49,
                           'symbol':'pg_stat_statements_1_11','setof':True},
    'pg_stat_statements_info': {'names':['dealloc','stats_reset'],'types':['bigint','timestamp with time zone'],
                               'inputs':[],'argnames':['dealloc','stats_reset'],'modes':['o','o'],
                               'symbol':'pg_stat_statements_info','setof':False},
}
DENIED_PARENTS={'postgres','supabase_admin','supabase_auth_admin','supabase_storage_admin','service_role','authenticator'}


def reviewed_view_definition(name, definition):
    if name not in EXPECTED:return False
    # Token comparison, not SQL whitespace deletion: identifier boundaries and
    # quoted identifier case remain meaningful. PostgreSQL 17's pretty deparser
    # omits the projection qualifier when the sole FROM item is unambiguous.
    tokens=[]; end=0
    for match in re.finditer(r'"(?:[^"]|"")*"|[A-Za-z_][A-Za-z_0-9]*|[().,;]',definition):
        if definition[end:match.start()].strip():return False
        token=match.group();end=match.end()
        if token.startswith('"'):
            token=token[1:-1]
            if token not in {'extensions',name,*EXPECTED[name]['names']}:return False
        else:token=token.lower()
        tokens.append(token)
    if definition[end:].strip():return False
    if tokens and tokens[-1]==';':tokens.pop()
    cols=EXPECTED[name]['names']
    pos=0
    def take(parts):
        nonlocal pos
        if tokens[pos:pos+len(parts)]!=parts:return False
        pos+=len(parts);return True
    if not take(['select']):return False
    for i,col in enumerate(cols):
        if i and not take([',']):return False
        if tokens[pos:pos+2]==[name,'.']:pos+=2
        if not take([col]):return False
    if not take(['from']):return False
    if tokens[pos:pos+2]==['extensions','.']:pos+=2
    call=['true'] if name=='pg_stat_statements' else []
    if not take([name,'(']+call+[')']):return False
    if tokens[pos:pos+1]==['as']:pos+=1
    if not take([name]):return False
    if pos<len(tokens):
        aliases=['(']
        for i,col in enumerate(cols):
            if i:aliases.append(',')
            aliases.append(col)
        aliases.append(')')
        if not take(aliases):return False
    return pos==len(tokens)


def validate_definition(e):
    """Pure evidence validation; returns fixed blocker labels only."""
    fail=[]; name=e.get('name'); spec=EXPECTED.get(name)
    if not spec:return ['unreviewed_view_name']
    checks={
        'identity':e.get('schema')=='extensions' and e.get('kind')=='v',
        'ownership':e.get('owner')=='postgres' and e.get('extension_owner')=='postgres',
        'extension':e.get('extension')=='pg_stat_statements' and e.get('version')=='1.11' and e.get('member') is True,
        'extension_schema':e.get('extension_schema')=='extensions',
        'postgres_version':170000<=e.get('server_version_num',0)<180000,
        'view_options':not e.get('reloptions'),
        'view_definition':reviewed_view_definition(name,e.get('definition','')),
        'dependencies':e.get('relation_dependency_count')==0 and e.get('function_count')==1,
        'columns':e.get('columns')==list(zip(spec['names'],spec['types'])),
        'function':e.get('function')=={
            'schema':'extensions','name':name,'owner':'postgres','extension':'pg_stat_statements',
            'version':'1.11','member':True,'language':'c','security_definer':False,
            'binary':'$libdir/pg_stat_statements','symbol':spec['symbol'],'strict':True,
            'volatility':'v','parallel':'s','setof':spec['setof'],'return_type':'record',
            'inputs':spec['inputs'],'all_types':spec['inputs']+spec['types'],
            'argnames':spec['argnames'],'modes':spec['modes'],'defaults':0,'config':None},
    }
    for key,ok in checks.items():
        if not ok:fail.append('pgss_'+key+'_mismatch')
    return fail


def inspect_definition(db,name):
    row=db.execute("""select c.oid,n.nspname,c.relname,c.relkind,pg_get_userbyid(c.relowner),c.reloptions,
       e.extname,e.extversion,pg_get_userbyid(e.extowner),en.nspname,
       pg_get_viewdef(c.oid,true),current_setting('server_version_num')::integer
       from pg_class c join pg_namespace n on n.oid=c.relnamespace
       left join pg_depend d on d.classid='pg_class'::regclass and d.objid=c.oid and d.deptype='e'
       left join pg_extension e on e.oid=d.refobjid left join pg_namespace en on en.oid=e.extnamespace
       where n.nspname='extensions' and c.relname=%s and c.relkind in ('v','m')""",(name,)).fetchone()
    if not row:return {'name':name}
    e=dict(zip(('oid','schema','name','kind','owner','reloptions','extension','version','extension_owner',
                'extension_schema','definition','server_version_num'),row));e['member']=e['extension'] is not None
    e['columns']=db.execute("select attname,format_type(atttypid,atttypmod) from pg_attribute where attrelid=%s and attnum>0 and not attisdropped order by attnum",(e['oid'],)).fetchall()
    e['relation_dependency_count']=db.execute("""select count(distinct d.refobjid) from pg_rewrite r join pg_depend d
        on d.classid='pg_rewrite'::regclass and d.objid=r.oid where r.ev_class=%s
        and d.refclassid='pg_class'::regclass and d.refobjid<>%s""",(e['oid'],e['oid'])).fetchone()[0]
    functions=db.execute("""select distinct p.oid,n.nspname,p.proname,pg_get_userbyid(p.proowner),
        ex.extname,ex.extversion,l.lanname,p.prosecdef,p.probin,p.prosrc,p.proisstrict,p.provolatile,p.proparallel,p.proretset,
        format_type(p.prorettype,null),array(select format_type(t,null) from unnest(p.proargtypes::oid[]) t),
        array(select format_type(t,null) from unnest(p.proallargtypes) t),p.proargnames,p.proargmodes::text[],p.pronargdefaults,p.proconfig
        from pg_rewrite r join pg_depend d on d.classid='pg_rewrite'::regclass and d.objid=r.oid
        join pg_proc p on d.refclassid='pg_proc'::regclass and p.oid=d.refobjid
        join pg_namespace n on n.oid=p.pronamespace join pg_language l on l.oid=p.prolang
        left join pg_depend ed on ed.classid='pg_proc'::regclass and ed.objid=p.oid and ed.deptype='e'
        left join pg_extension ex on ex.oid=ed.refobjid where r.ev_class=%s""",(e['oid'],)).fetchall()
    e['function_count']=len(functions)
    if len(functions)==1:
        f=dict(zip(('oid','schema','name','owner','extension','version','language','security_definer','binary','symbol',
                    'strict','volatility','parallel','setof','return_type','inputs','all_types','argnames','modes','defaults','config'),functions[0]))
        oid=f.pop('oid');f['member']=f['extension'] is not None;e['function']=f
        # Even an exact signature cannot acquire hidden catalog data dependencies.
        extra=db.execute("select count(*) from pg_depend where classid='pg_proc'::regclass and objid=%s and refclassid in ('pg_class'::regclass,'pg_proc'::regclass)",(oid,)).fetchone()[0]
        if extra:e['function_count']=-1
    return e


def role_blockers(role):
    flags=role['flags'];parents=role['parents']
    if any(flags):return ['privileged_role_attributes']
    if any(p.startswith('pg_') or p in DENIED_PARENTS for p in parents):return ['unauthorized_monitoring_or_admin_membership']
    # API roles should not gain even an unknown intermediate escalation path.
    if role['name'] in ('anon','authenticated') and parents:return ['unexpected_api_role_membership']
    if role.get('reset_execute'):return ['monitoring_reset_execute_granted']
    if role.get('can_create_in_extensions'):return ['extension_schema_create_privilege']
    return []


def inspect_roles(db):
    result=[]
    roles=db.execute("""select rolname,rolsuper,rolbypassrls,rolcreaterole,rolcreatedb,rolreplication from pg_roles
      where rolname in ('anon','authenticated') or rolname like 'platecoach_%%' order by rolname""").fetchall()
    for name,*flags in roles:
        parents=db.execute("""with recursive edges as (
          select roleid,array[member,roleid] path from pg_auth_members where member=(select oid from pg_roles where rolname=%s)
          union all select m.roleid,e.path||m.roleid from edges e join pg_auth_members m on m.member=e.roleid
          where not m.roleid=any(e.path)) select distinct r.rolname from edges e join pg_roles r on r.oid=e.roleid order by 1""",(name,)).fetchall()
        reset=db.execute("select has_function_privilege(%s,'extensions.pg_stat_statements_reset(oid,oid,bigint,boolean)','EXECUTE')",(name,)).fetchone()[0]
        create=db.execute("select has_schema_privilege(%s,'extensions','CREATE')",(name,)).fetchone()[0]
        r={'name':name,'flags':flags,'parents':[p[0] for p in parents],'reset_execute':reset,
           'can_create_in_extensions':create}
        r['blockers']=role_blockers(r);result.append(r)
    return result


def runtime_masking(db,role):
    # Constants only; never interpolate a discovered role or view into SQL.
    from psycopg import sql
    with db.transaction():
        db.execute(sql.SQL('set local role {}').format(sql.Identifier(role)))
        try:
            with db.transaction():
                row=db.execute("""select count(*),count(*) filter(where queryid is not null or
                    (query is not null and query <> '<insufficient privilege>')),
                    count(*) filter(where userid=(select oid from pg_roles where rolname=session_user))
                    from extensions.pg_stat_statements where userid <> (select oid from pg_roles where rolname=current_user)""").fetchone()
                info_rows=db.execute('select count(*) from extensions.pg_stat_statements_info').fetchone()[0]
            result={'role':role,'other_role_entries_checked':row[0], 'masked':row[0]>0 and row[1]==0 and row[2]>0 and info_rows==1,
                    'migration_role_entries_checked':row[2], 'info_rows_checked':info_rows,
                    'unexpected_unmasked_entries':row[1]}
        except Exception as error:
            if getattr(error,'sqlstate',None)!='42501':raise
            result={'role':role,'masked':True,'monitoring_access_denied':True}
        finally:
            db.execute('reset role')
    return result


def api_key(root):
    key=next((os.environ[k] for k in ('SUPABASE_PUBLISHABLE_KEY','VITE_SUPABASE_PUBLISHABLE_KEY','SUPABASE_ANON_KEY','VITE_SUPABASE_ANON_KEY') if os.environ.get(k)),None)
    if not key:
        p=root/'frontend/.env.local'
        if p.is_file():
            for line in p.read_text().splitlines():
                if line.startswith(('VITE_SUPABASE_PUBLISHABLE_KEY=','VITE_SUPABASE_ANON_KEY=')):
                    key=line.split('=',1)[1].strip().strip('\"\'');break
    if key and key.startswith('sb_publishable_'):return key
    if key and key.startswith('eyJ'):
        try:
            middle=key.split('.')[1];payload=json.loads(base64.urlsafe_b64decode(middle+'='*(-len(middle)%4)))
            if payload.get('role')=='anon':return key
        except Exception:pass
    return None  # Never send service-role or unknown keys.


def postgrest_isolation(db,root,target):
    configs=db.execute("""select setting from pg_db_role_setting s,lateral unnest(s.setconfig) setting
      where s.setdatabase in (0,(select oid from pg_database where datname=current_database()))
      and s.setrole in (0,(select oid from pg_roles where rolname='authenticator'))
      and setting like 'pgrst.db_schemas=%%'""").fetchall()
    if any('extensions' in [x.strip().strip('"') for x in v[0].split('=',1)[1].split(',')] for v in configs):
        return {'isolated':False,'reason':'extensions_in_database_postgrest_schema_setting'}
    key=api_key(root)
    if not key:return {'isolated':False,'reason':'publishable_key_unavailable_for_readonly_profile_probe'}
    if db.execute("select to_regclass('extensions.__platecoach_schema_probe__')").fetchone()[0]:
        return {'isolated':False,'reason':'unexpected_profile_probe_object'}
    headers={'apikey':key,'Accept-Profile':'extensions'}
    if key.startswith('eyJ'):headers['Authorization']='Bearer '+key
    request=urllib.request.Request(f'https://{target}.supabase.co/rest/v1/__platecoach_schema_probe__?select=*&limit=0',
        headers=headers)
    # No redirects: do not forward API keys to any other destination.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):return None
    opener=urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(request,timeout=10):return {'isolated':False,'reason':'extensions_profile_accepted'}
    except urllib.error.HTTPError as e:
        body=e.read(16384)
        try:code=json.loads(body).get('code')
        except Exception:code=None
        return {'isolated':e.code==406 and code=='PGRST106',
                'reason':'extensions_profile_rejected' if e.code==406 and code=='PGRST106' else 'profile_probe_inconclusive',
                'http_status':e.code}
    except Exception:return {'isolated':False,'reason':'profile_probe_unavailable'}


def evaluate(db,root,target):
    """Read-only; no monitored SQL values leave the server (counts only)."""
    report={'blockers':[],'definitions':{},'roles':[],'runtime':[],'accepted_view_oids':[]}
    # Independent savepoints allow collection of all failures in one execution.
    def attempt(label,fn):
        try:
            with db.transaction():return fn()
        except Exception:
            report['blockers'].append(label+'_unavailable');return None
    evidence={}
    for name in VIEW_NAMES:
        e=attempt(name+'_definition',lambda n=name:inspect_definition(db,n))
        if e is not None:
            failures=validate_definition(e);report['definitions'][name]={'matches':not failures,'blockers':failures}
            report['blockers'].extend(name+':'+f for f in failures);evidence[name]=e
    roles=attempt('role_privileges',lambda:inspect_roles(db))
    if roles is not None:
        report['roles']=roles
        if not {'anon','authenticated'}.issubset({r['name'] for r in roles}):report['blockers'].append('api_roles_missing')
        report['blockers'].extend(r['name']+':'+b for r in roles for b in r['blockers'])
    # Do not execute a view until its exact definition/C binding was validated.
    if len(evidence)==2 and all(report['definitions'][n]['matches'] for n in VIEW_NAMES) and roles is not None:
        attempt('readonly_monitoring_baseline',lambda:db.execute('select 1').fetchone())
        for r in roles:
            if r['blockers']:continue
            try:
                masking=runtime_masking(db,r['name'])
            except Exception:
                report['blockers'].append(r['name']+'_masking_unavailable');masking=None
            if masking:
                report['runtime'].append(masking)
                if not masking['masked']:report['blockers'].append(r['name']+':masking_not_proven')
    exposure=attempt('postgrest_profile',lambda:postgrest_isolation(db,root,target))
    report['postgrest']=exposure
    if exposure and not exposure['isolated']:report['blockers'].append('postgrest:'+exposure['reason'])
    if not report['blockers'] and len(evidence)==2:
        report['accepted_view_oids']=[evidence[n]['oid'] for n in VIEW_NAMES]
    report['aggregate_exposure']='PUBLIC can still see workload counts/timing/resource statistics, database/role OIDs and its own query text; no application row access is authorized.'
    return report
