"""Independent catalog checks shared by consolidated preflight and deployment."""


def definitions(platform_schemas):
    checks=[
        ('database',"select current_database()='postgres'",(), 'Unexpected connected database.'),
        ('postgres_version',"select current_setting('server_version_num')::int between 150000 and 189999",(), 'Unreviewed PostgreSQL version.'),
        ('tls_active','select ssl from pg_stat_ssl where pid=pg_backend_pid()',(), 'TLS is not active.'),
        ('project_setting',"select coalesce(nullif(current_setting('supabase.project_ref',true),''),'ublmaovyouwryajqrnwx')='ublmaovyouwryajqrnwx'",(), 'Server target reference mismatch.'),
        ('auth_dependencies',"select to_regclass('auth.users') is not null and to_regprocedure('auth.uid()') is not null",(), 'Auth dependencies absent.'),
        ('auth_uid_type',"select prorettype='uuid'::regtype from pg_proc where oid=to_regprocedure('auth.uid()')",(), 'auth.uid return type differs.'),
        ('api_roles',"select count(*)=3 from pg_roles where rolname in ('anon','authenticated','service_role')",(), 'Required API roles missing.'),
        ('migration_role',"select rolcreaterole or rolsuper from pg_roles where rolname=current_user",(), 'Migration role cannot create reviewed runtime roles.'),
        ('role_catalog_visibility',"select has_table_privilege(current_user,'pg_catalog.pg_authid','SELECT')",(), 'Validated migration role-catalog visibility unavailable.'),
        ('pgcrypto',"select exists(select 1 from pg_available_extensions where name='pgcrypto')",(), 'pgcrypto unavailable.'),
        ('no_auth_data','select not exists(select 1 from auth.users limit 1)',(), 'Existing Auth data requires review.'),
        ('known_schemas',"select not exists(select 1 from pg_namespace where nspname not like 'pg_%%' and not(nspname=any(%s)))",(sorted(platform_schemas|{'platecoach_private','platecoach_migrations'}),), 'Unknown schema detected.'),
        ('public_create',"""select not exists(select 1 from pg_namespace n,
          lateral aclexplode(coalesce(n.nspacl,acldefault('n',n.nspowner))) a
          where n.nspname not like 'pg_%' and n.nspname<>'information_schema' and a.grantee=0 and a.privilege_type='CREATE')""",(), 'PUBLIC CREATE is unsafe.'),
        ('public_definer',"""select not exists(select 1 from pg_proc p join pg_namespace n on n.oid=p.pronamespace,
          lateral aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a
          where n.nspname not in ('pg_catalog','information_schema','pg_toast') and p.prosecdef
            and not(n.nspname='auth' and p.proname='uid') and a.grantee=0 and a.privilege_type='EXECUTE')""",(), 'PUBLIC privileged function access requires review.'),
    ]
    return checks


def run(db,platform_schemas):
    results=[]
    for name,query,params,message in definitions(platform_schemas):
        try:
            with db.transaction():
                row=db.execute(query,params or None).fetchone()
                results.append({'check':name,'passed':bool(row and row[0]),'failure':None if row and row[0] else message})
        except Exception as error:
            state=getattr(error,'sqlstate',None)
            results.append({'check':name,'passed':False,'failure':'Read-only check unavailable; no bypass.',
                            'sqlstate':state if isinstance(state,str) and len(state)==5 and state.isalnum() else None})
    for relation in ('storage.objects','storage.buckets'):
        try:
            with db.transaction():
                exists=db.execute('select to_regclass(%s)',(relation,)).fetchone()[0]
                empty=not exists or not db.execute(f'select exists(select 1 from {relation} limit 1)').fetchone()[0]
                results.append({'check':relation+'_empty','passed':empty,'failure':None if empty else 'Existing storage data.'})
        except Exception:
            results.append({'check':relation+'_empty','passed':False,'failure':'Storage preflight unavailable.'})
    return results
