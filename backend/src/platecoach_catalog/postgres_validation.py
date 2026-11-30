"""Opt-in native PostgreSQL validation; never connects without explicit local DSN.

Use an empty disposable database on an existing native PostgreSQL 15+ server.
Auth stubs exercise SQL contracts only, not the actual Supabase Auth service.
"""
import argparse
import os
from pathlib import Path

MIGRATIONS = (
    '202611050001_phase2_schema.sql',
    '202611220001_food_catalog.sql',
    '202611270001_secure_database_foundation.sql',
    '202611270002_recommendation_events_and_preferences.sql',
    '202611280001_compact_serving_catalog.sql',
    '202611280002_serving_history_references.sql',
    '202611280003_runtime_permissions.sql',
)


def validate_target(parameters):
    if parameters.get('host') not in ('127.0.0.1', '::1', 'localhost'):
        raise ValueError('validation requires an explicit loopback host')
    if parameters.get('hostaddr') and parameters['hostaddr'] not in ('127.0.0.1', '::1'):
        raise ValueError('non-local hostaddr prohibited')
    if parameters.get('service'):
        raise ValueError('connection service indirection prohibited')
    if not parameters.get('dbname', '').startswith('platecoach_validation_'):
        raise ValueError('database name must begin platecoach_validation_')


def initialize(connection, root, *, monitoring_fixture=False, migration_role=None):
    """Atomic full-chain apply, only to an empty database; no reset/drop behavior."""
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute("select count(*) from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname not like 'pg_%' and n.nspname<>'information_schema' and c.relkind in ('r','p','v','m','f')")
        if cursor.fetchone()[0]:
            raise ValueError('validation database must be empty; existing objects preserved')
        cursor.execute("""do $$ begin
            if not exists(select 1 from pg_roles where rolname='anon') then create role anon nologin; end if;
            if not exists(select 1 from pg_roles where rolname='authenticated') then create role authenticated nologin; end if;
            if not exists(select 1 from pg_roles where rolname='service_role') then create role service_role nologin; end if;
            end $$;
            create schema auth;
            create table auth.users(id uuid primary key,email text,aud text,role text,
                encrypted_password text,email_confirmed_at timestamptz,
                created_at timestamptz,updated_at timestamptz);
            create function auth.uid() returns uuid language sql stable security invoker as
            $$ select (nullif(current_setting('request.jwt.claims',true),'')::jsonb->>'sub')::uuid $$;
        """)
        # Explicit return cast matches Supabase auth.uid's UUID interface.
        cursor.execute("""create or replace function auth.uid() returns uuid language sql stable security invoker as
            $$ select (nullif(current_setting('request.jwt.claims',true),'')::jsonb->>'sub')::uuid $$;
            grant usage on schema auth to public;
            grant execute on function auth.uid() to public;""")
        if monitoring_fixture:
            if not 170000 <= connection.info.server_version < 180000:
                raise ValueError('monitoring baseline fixture requires PostgreSQL 17')
            cursor.execute("""create schema extensions;
                create extension pg_stat_statements with schema extensions version '1.11';
                grant usage on schema extensions to public;
                alter role service_role bypassrls;
                do $$ begin
                  if not exists(select 1 from pg_roles where rolname='authenticator') then
                    create role authenticator nologin noinherit;
                  end if;
                end $$;
                grant anon,authenticated,service_role to authenticator;""")
        if migration_role:
            from psycopg import sql
            cursor.execute(sql.SQL('grant usage on schema auth to {}').format(sql.Identifier(migration_role)))
            cursor.execute(sql.SQL('grant references on auth.users to {}').format(sql.Identifier(migration_role)))
            cursor.execute(sql.SQL('grant select on pg_catalog.pg_authid to {}').format(sql.Identifier(migration_role)))
            cursor.execute(sql.SQL('grant create on schema public to {}').format(sql.Identifier(migration_role)))
            cursor.execute(sql.SQL('set local role {}').format(sql.Identifier(migration_role)))
            cursor.execute("set local createrole_self_grant='set'")
        for name in MIGRATIONS:
            cursor.execute((root/'supabase/migrations'/name).read_text(encoding='utf-8-sig'))
        if migration_role:
            cursor.execute('reset role')


def main():
    import psycopg
    from psycopg.conninfo import conninfo_to_dict
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply-to-empty-disposable', action='store_true', required=True)
    args=parser.parse_args()
    dsn=os.environ.get('PLATECOACH_VALIDATION_DSN')
    if not dsn:
        raise ValueError('set PLATECOACH_VALIDATION_DSN locally; credentials are never printed')
    validate_target(conninfo_to_dict(dsn))
    with psycopg.connect(dsn, autocommit=True) as connection:
        # Check effective target too, including libpq environment defaults.
        validate_target(connection.info.get_parameters())
        initialize(connection, Path(__file__).resolve().parents[3])
    print('Ordered local migration chain applied. Run opt-in PostgreSQL tests next.')


if __name__=='__main__':
    main()
