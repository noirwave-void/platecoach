"""Read-only evidence for PUBLIC-readable views. No platform-name exemptions.

Catalog dependencies do not prove absence of data access through functions,
dynamic SQL, FDWs, RLS helpers or materialized snapshots. Unknown stays blocked.
"""
from collections import deque
import json
import re
from urllib.parse import quote, unquote

SYSTEM_SCHEMAS={'pg_catalog','information_schema','pg_toast'}
PLATFORM_CANDIDATES={'auth','storage','realtime','extensions','vault','graphql','graphql_public',
                     'supabase_functions','supabase_migrations','pgsodium','pgsodium_masks'}
PROTECTED_NAMES={'profiles','user_food','meals','meal_items','user_goal_versions','goal_calculation_inputs',
                 'user_food_preferences','recommendation_impressions','recommendation_candidates',
                 'recommendation_feedback','weight_logs','workout_sessions','workout_exercises','workout_sets'}


def security_invoker(options):
    return any(opt.partition('=')[0]=='security_invoker' and opt.partition('=')[2].lower() in ('true','on','1','yes') for opt in (options or []))


def redact_definition(sql):
    # pg_get_viewdef emits SQL literals; redact *all* literals, not just guessed
    # password patterns. Definitions can contain dblink DSNs, tokens and URLs.
    sql=re.sub(r"\$(?P<tag>[A-Za-z_][A-Za-z_0-9]*|)\$.*?\$(?P=tag)\$", "'<redacted-dollar-literal>'",sql,flags=re.S)
    return re.sub(r"(?i:\bE)'(?:''|\\.|[^'\\])*'|'(?:''|[^'])*'", "'<redacted-literal>'",sql)


def render_evidence(payload, dsn=''):
    """No raw errors/connection parameters; extra masking for known credentials."""
    secrets={dsn} if dsn else set()
    if dsn:
        from psycopg.conninfo import conninfo_to_dict
        try:
            p=conninfo_to_dict(dsn)
            for k in ('password','sslpassword'):
                if p.get(k):secrets.update((p[k],quote(p[k],safe=''),unquote(p[k])))
        except Exception:
            pass  # Never emit the parser exception.
    def clean(value):
        if isinstance(value,str):
            for secret in sorted(secrets,key=len,reverse=True):
                if secret:value=value.replace(secret,'<redacted>')
        elif isinstance(value,list):value=[clean(item) for item in value]
        elif isinstance(value,dict):value={key:clean(item) for key,item in value.items()}
        return value
    return json.dumps(clean(payload),ensure_ascii=True,indent=2,default=str)


def render_report(findings,dsn=''):
    return render_evidence({'public_readable_view_count':len(findings),
                            'deployment_allowed':False if findings else None,'findings':findings},dsn)


def protected_relation(node):
    schema=node['schema']; name=node['name']
    return (schema=='public' and name in PROTECTED_NAMES) or schema=='platecoach_private' or (
        schema not in SYSTEM_SCHEMAS and bool(re.search(r'workout|weight|recovery|fatigue|soreness|sleep',schema+'.'+name,re.I))) or (
        schema=='auth' and name in {'users','identities','sessions','refresh_tokens'}) or schema=='vault'


def classify(nodes, functions, truncated=False):
    protected=[n['schema']+'.'+n['name'] for n in nodes if protected_relation(n)]
    if protected:return {'status':'blocked_protected_dependency','protected_relations':protected}
    if truncated:return {'status':'blocked_incomplete_dependency_evidence','protected_relations':[]}
    if any(n['kind']=='m' for n in nodes):return {'status':'blocked_materialized_snapshot_requires_review','protected_relations':[]}
    if functions:return {'status':'blocked_function_access_not_proven_safe','protected_relations':[]}
    if any(n['kind'] in ('r','p','f') and n['schema'] not in SYSTEM_SCHEMAS for n in nodes):
        return {'status':'blocked_non_system_data_dependency','protected_relations':[]}
    return {'status':'review_required_catalog_only_not_proof_of_safe_exposure','protected_relations':[]}


def acl(db, oid):
    return [dict(zip(('grantee','grantor','privilege','grantable'),r)) for r in db.execute("""
        select case when a.grantee=0 then 'PUBLIC' else pg_get_userbyid(a.grantee) end,
               pg_get_userbyid(a.grantor),a.privilege_type,a.is_grantable
        from pg_class c,lateral aclexplode(coalesce(c.relacl,acldefault('r',c.relowner))) a
        where c.oid=%s order by 1,3""",(oid,)).fetchall()]


def role_evidence(db, oid, owner):
    roles=[r[0] for r in db.execute("""select rolname from pg_roles where rolname in
        ('anon','authenticated','service_role',%s) or rolname like 'platecoach_%%' order by rolname""",(owner,)).fetchall()]
    result=[]
    for role in roles:
        effective=db.execute("""select has_table_privilege(%s,c.oid,'SELECT'),has_schema_privilege(%s,c.relnamespace,'USAGE'),
          exists(select 1 from pg_attribute a where a.attrelid=c.oid and a.attnum>0 and not a.attisdropped
                 and has_column_privilege(%s,c.oid,a.attnum,'SELECT')) from pg_class c where c.oid=%s""",(role,role,role,oid)).fetchone()
        parents=db.execute("""with recursive edges as (
          select m.member,m.roleid,array[m.member,m.roleid] path from pg_auth_members m
            where m.member=(select oid from pg_roles where rolname=%s)
          union all select m.member,m.roleid,e.path||m.roleid from edges e
            join pg_auth_members m on m.member=e.roleid where not m.roleid=any(e.path)
          ) select distinct r.rolname,pg_has_role(%s,r.oid,'USAGE') from edges e
          join pg_roles r on r.oid=e.roleid order by 1""",(role,role)).fetchall()
        result.append({'role':role,'effective_select':effective[0],'schema_usage':effective[1],
                       'any_column_select':effective[2],
                       'reachable_memberships':[{'role':r[0],'inherited_privileges_active':r[1]} for r in parents]})
    # Grants to PUBLIC affect new roles even when PlateCoach roles do not exist.
    return {'existing_roles':result,'future_roles_inherit_PUBLIC_privileges':True}


def relation(db, oid, root_owner=None):
    row=db.execute("""select c.oid,n.nspname,c.relname,c.relkind,pg_get_userbyid(c.relowner),
        c.relrowsecurity,c.relforcerowsecurity,c.reloptions,r.rolsuper,r.rolbypassrls,
        e.extname,e.extversion,pg_get_userbyid(e.extowner)
        from pg_class c join pg_namespace n on n.oid=c.relnamespace join pg_roles r on r.oid=c.relowner
        left join pg_depend d on d.classid='pg_class'::regclass and d.objid=c.oid and d.deptype='e'
        left join pg_extension e on e.oid=d.refobjid where c.oid=%s""",(oid,)).fetchone()
    node=dict(zip(('oid','schema','name','kind','owner','rls_enabled','force_rls','reloptions',
                   'owner_superuser','owner_bypassrls','extension','extension_version','extension_owner'),row))
    node['security_invoker']=security_invoker(node['reloptions'])
    node['platform_schema_candidate']=node['schema'] in PLATFORM_CANDIDATES
    node['platform_managed_proven']=False  # Schema/owner alone cannot establish vendor provenance.
    node['extension_membership_proven']=node['extension'] is not None
    node['direct_acl']=acl(db,oid)
    node['schema_acl']=[dict(zip(('grantee','privilege'),r)) for r in db.execute("""
      select case when a.grantee=0 then 'PUBLIC' else pg_get_userbyid(a.grantee) end,a.privilege_type
      from pg_namespace n,lateral aclexplode(coalesce(n.nspacl,acldefault('n',n.nspowner))) a
      where n.oid=(select relnamespace from pg_class where oid=%s) order by 1,2""",(oid,)).fetchall()]
    node['effective_role_permissions']=role_evidence(db,oid,node['owner'])
    if root_owner:
        context=db.execute("""select has_table_privilege(%s,c.oid,'SELECT'),pg_has_role(%s,c.relowner,'USAGE'),
            r.rolsuper,r.rolbypassrls from pg_class c join pg_roles r on r.rolname=%s where c.oid=%s""",
            (root_owner,root_owner,root_owner,oid)).fetchone()
        node['root_view_owner_context']={'role':root_owner,'effective_select':context[0],
            'inherits_relation_ownership':context[1],
            'could_bypass_base_rls':bool(context[2] or context[3] or (context[1] and not node['force_rls'])),
            'note':'Potential owner context; nested security-invoker/owner transitions must be considered per hop.'}
    node['column_acl']=[dict(zip(('column','grantee','privilege'),r)) for r in db.execute("""
      select attname,case when x.grantee=0 then 'PUBLIC' else pg_get_userbyid(x.grantee) end,x.privilege_type
      from pg_attribute a,lateral aclexplode(a.attacl) x where a.attrelid=%s and a.attnum>0
      and not a.attisdropped order by 1,2,3""",(oid,)).fetchall()]
    if node['kind'] in ('v','m'):
        node['definition_literals_redacted']=redact_definition(db.execute('select pg_get_viewdef(%s,true)',(oid,)).fetchone()[0])
        node['execution_context']='invoker privileges' if node['security_invoker'] else 'view-owner privileges (base-table RLS may be bypassed by owner)'
    return node


def collect_public_view_findings(db):
    # This is exactly the failing deployment predicate, now returning evidence.
    roots=db.execute("""select c.oid from pg_class c join pg_namespace n on n.oid=c.relnamespace,
      lateral aclexplode(coalesce(c.relacl,acldefault('r',c.relowner))) a
      where n.nspname not in ('pg_catalog','information_schema','pg_toast') and c.relkind in ('v','m')
        and a.grantee=0 and a.privilege_type='SELECT' order by n.nspname,c.relname""").fetchall()
    findings=[]
    for (root,) in roots:
        todo=deque([(root,[root])]); nodes={}; edges=[]; functions={}; truncated=False
        while todo:
            oid,path=todo.popleft()
            if oid in nodes:continue
            if len(nodes)>=250 or len(path)>32:truncated=True;continue
            node=relation(db,oid,nodes[root]['owner'] if root in nodes else None);nodes[oid]=node
            if node['kind'] not in ('v','m'):continue
            dependencies=db.execute("""select distinct d.refobjid from pg_rewrite rw join pg_depend d
              on d.classid='pg_rewrite'::regclass and d.objid=rw.oid
              where rw.ev_class=%s and d.refclassid='pg_class'::regclass and d.refobjid<>%s""",(oid,oid)).fetchall()
            for (target,) in dependencies:
                edges.append({'from_oid':oid,'to_oid':target,'path_oids':path+[target]})
                if target not in path:todo.append((target,path+[target]))
            for row in db.execute("""select distinct p.oid,n.nspname,p.proname,pg_get_function_identity_arguments(p.oid),
                p.prosecdef,l.lanname,p.provolatile,e.extname,pg_get_userbyid(p.proowner) from pg_rewrite rw join pg_depend d
                on d.classid='pg_rewrite'::regclass and d.objid=rw.oid
                join pg_proc p on d.refclassid='pg_proc'::regclass and p.oid=d.refobjid
                join pg_namespace n on n.oid=p.pronamespace join pg_language l on l.oid=p.prolang
                left join pg_depend ed on ed.classid='pg_proc'::regclass and ed.objid=p.oid and ed.deptype='e'
                left join pg_extension e on e.oid=ed.refobjid where rw.ev_class=%s""",(oid,)).fetchall():
                f=dict(zip(('oid','schema','name','arguments','security_definer','language','volatility','extension','owner'),row))
                f['body_and_dynamic_sql_access']='not_proven_safe_by_catalog_dependencies'
                f['referenced_by_view_oid']=oid
                functions[f['oid']]=f
                # SQL-standard function bodies can carry catalog dependencies.
                # String bodies/dynamic SQL often do not; missing edges are not
                # treated as proof of safety and function classification blocks.
                for (target,) in db.execute("""select distinct refobjid from pg_depend
                    where classid='pg_proc'::regclass and objid=%s and refclassid='pg_class'::regclass""",(f['oid'],)).fetchall():
                    edges.append({'from_oid':oid,'to_oid':target,'path_oids':path+[target],
                                  'via_function':f['schema']+'.'+f['name']})
                    if target not in path:todo.append((target,path+[target]))
        root_node=nodes[root]
        for edge in edges:
            edge['path_names']=[nodes[i]['schema']+'.'+nodes[i]['name'] if i in nodes else 'unresolved_dependency' for i in edge['path_oids']]
        findings.append({'view':root_node,'relation_dependencies':list(nodes.values()),
                         'dependency_edges':edges,'function_dependencies':list(functions.values()),
                         'dependency_scan_truncated':truncated,
                         'classification':classify(list(nodes.values()),list(functions.values()),truncated),
                         'exception_applied':False,
                         'limits':['Never executed the view or its functions.',
                                   'Extension membership is catalog evidence; platform schema/owner is only a candidate signal.',
                                   'System statistics may expose query text or other sensitive metadata.',
                                   'Function bodies, dynamic SQL, FDWs, policies and materialized contents need separate review.']})
    return findings
