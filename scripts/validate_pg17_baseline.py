"""Disposable loopback PostgreSQL 17 validation; never reads a hosted DSN.

Portable binaries are checksum-pinned. Auth fixtures are simulated, not Supabase
Auth. This runner never reads or imports the real serving catalogue.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend/src'))
import psycopg
from platecoach_catalog.postgres_validation import initialize, validate_target
from platecoach_catalog import pgss_guard

BASE = ROOT / 'data/pg17-validation'
BIN = BASE / 'runtime/pgsql/bin'
CLUSTER = BASE / 'cluster'
DSN = 'host=127.0.0.1 port=55443 user=postgres dbname=platecoach_validation_pg17 connect_timeout=5'
ZIP_SHA = '520c8c6f19abb3b31fa83ec5e486e2f769eedd7593d94e60a7cda8a5bfb4df91'


def run(args, **kwargs):
    subprocess.run([str(a) for a in args], cwd=ROOT, check=True, **kwargs)


def bootstrap():
    archive = ROOT / 'data/native-pg/postgresql-17.12-2-windows-x64-binaries.zip'
    with archive.open('rb') as stream:
        assert hashlib.file_digest(stream, 'sha256').hexdigest() == ZIP_SHA
    BASE.mkdir(exist_ok=True)
    if not BIN.exists():
        with zipfile.ZipFile(archive) as zipped:
            for member in zipped.infolist():
                if member.filename.startswith(('pgsql/bin/', 'pgsql/lib/', 'pgsql/share/')):
                    target = (BASE / 'runtime' / member.filename).resolve()
                    assert target.is_relative_to((BASE / 'runtime').resolve())
                    zipped.extract(member, BASE / 'runtime')
    if not CLUSTER.exists():
        run([BIN / 'initdb.exe', '-D', CLUSTER, '-U', 'postgres', '-A', 'trust',
             '--encoding=UTF8', '--locale=C', '--no-sync'])
    run([BIN / 'pg_ctl.exe', '-D', CLUSTER, '-l', BASE / (CLUSTER.name+'-server.log'), '-o',
         '-p '+('55444' if CLUSTER.name.endswith('nonsuper') else '55443')+' -h 127.0.0.1 -c shared_preload_libraries=pg_stat_statements -c compute_query_id=on', '-w', 'start'])
    admin_dsn = DSN.replace('platecoach_validation_pg17', 'postgres')
    with psycopg.connect(admin_dsn, autocommit=True) as db:
        if not db.execute("select 1 from pg_database where datname='platecoach_validation_pg17'").fetchone():
            db.execute('create database platecoach_validation_pg17')
        if not db.execute("select 1 from pg_database where datname='platecoach_validation_pg17_inspect'").fetchone():
            db.execute('create database platecoach_validation_pg17_inspect')
    with psycopg.connect(DSN.replace('platecoach_validation_pg17', 'platecoach_validation_pg17_inspect'), autocommit=True) as db:
        db.execute('create schema if not exists extensions')
        db.execute("create extension if not exists pg_stat_statements with schema extensions version '1.11'")
        evidence = {name: pgss_guard.inspect_definition(db, name) for name in pgss_guard.VIEW_NAMES}
        (BASE / 'official-definitions.json').write_text(json.dumps(evidence, indent=2, default=str))
        print(json.dumps({name: {'definition': e['definition'], 'blockers': pgss_guard.validate_definition(e)}
                          for name, e in evidence.items()}, indent=2))


def validate(*, non_superuser=False):
    # Every execution applies the chain to a fresh database; previous evidence
    # and failed-run databases are preserved rather than reset or overwritten.
    database='platecoach_validation_pg17_'+datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')
    dsn=DSN.replace('platecoach_validation_pg17',database)
    with psycopg.connect(DSN.replace('platecoach_validation_pg17','postgres'),autocommit=True) as admin:
        admin.execute(psycopg.sql.SQL('create database {}').format(psycopg.sql.Identifier(database)))
        migrator='validation_migrator_'+database.rsplit('_',1)[1] if non_superuser else None
        if migrator:
            existing=admin.execute("""select distinct member.rolname from pg_auth_members m
              join pg_roles member on member.oid=m.member join pg_roles parent on parent.oid=m.roleid
              where parent.rolname='platecoach_nutrition_writer' and member.rolname like 'validation_migrator_%'
                and member.rolcreaterole order by 1""").fetchall()
            if existing:migrator=existing[0][0]
            else:admin.execute(psycopg.sql.SQL('create role {} nologin createrole').format(psycopg.sql.Identifier(migrator)))
            admin.execute(psycopg.sql.SQL('alter database {} owner to {}').format(psycopg.sql.Identifier(database),psycopg.sql.Identifier(migrator)))
    with psycopg.connect(dsn, autocommit=True) as db:
        validate_target(db.info.get_parameters())
        assert 170000 <= db.info.server_version < 180000
        initialize(db, ROOT, monitoring_fixture=True,migration_role=migrator)
        print('PG17_SEVEN_MIGRATIONS_APPLIED_WITH_REAL_PGSS', flush=True)
        # Exercise the real post-deployment schema/permission verifier before
        # synthetic tests add rows. There is no local PostgREST service: only
        # that HTTP boundary is a labeled contract fixture, never hosted proof.
        import deploy_supabase_schema as deploy
        deploy.load_migrations()
        with patch.object(pgss_guard,'postgrest_isolation',return_value={
            'isolated':True,'reason':'local_contract_fixture_NOT_hosted_PostgREST_evidence'}):
            with db.transaction():
                db.execute('set transaction read only')
                deploy.verify(db)
        print('SHARED_POST_DEPLOYMENT_SQL_VERIFIER_PASSED; PostgREST HTTP boundary mocked locally',flush=True)
    env = {**os.environ, 'PLATECOACH_VALIDATION_DSN': dsn}
    run([sys.executable, '-m', 'pytest', '-p', 'no:cacheprovider', 'backend/tests', '-q'], env=env)
    for fixture in ('supabase/tests/secure_foundation_ownership.sql', 'backend/security/recommender_role_audit.sql'):
        run([BIN / 'psql.exe', '-X', '-v', 'ON_ERROR_STOP=1', '-d', dsn, '-f', fixture])
    run([BIN / 'psql.exe', '-X', '-v', 'ON_ERROR_STOP=1', '-d', dsn, '-c',
         'set role platecoach_recommendation_reader', '-f', 'backend/security/recommender_denied_queries.sql'])
    with psycopg.connect(dsn, autocommit=True) as db:
        evidence = {
            'server_version': db.execute('select version()').fetchone()[0],
            'database': database,
            'migration_role':migrator or 'postgres (superuser)',
            'auth': 'simulated Supabase-compatible fixtures; no hosted Auth verification',
            'real_catalogue_imported': False,
            'shared_post_deployment_sql_verifier': 'passed; HTTP PostgREST boundary mocked, no hosted evidence',
            'completed': ['seven ordered migrations','full backend pytest suite','two-user SQL security fixture',
                          'standalone role audit','denied workout/weight queries','actual monitoring masking'],
            'definitions': {n: pgss_guard.validate_definition(pgss_guard.inspect_definition(db, n)) for n in pgss_guard.VIEW_NAMES},
            'roles': pgss_guard.inspect_roles(db),
            'runtime': [pgss_guard.runtime_masking(db, r['name']) for r in pgss_guard.inspect_roles(db)],
            'migration_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT / 'supabase/migrations').glob('*.sql'))},
        }
        assert all(not v for v in evidence['definitions'].values())
        assert all(not r['blockers'] for r in evidence['roles'])
        assert all(r['masked'] for r in evidence['runtime'])
        (BASE / (database+'-results.json')).write_text(json.dumps(evidence, indent=2, default=str))
        print(json.dumps(evidence, indent=2, default=str))


def reproduce_role_error():
    source=(ROOT/'supabase/migrations/202611270001_secure_database_foundation.sql').read_text()
    block='do $roles$'+source.split('do $roles$',1)[1].split('$roles$;',1)[0]+'$roles$;'
    block=block.replace('platecoach_nutrition_writer','validation_nutrition_probe').replace(
        'platecoach_recommendation_reader','validation_recommender_probe')
    with psycopg.connect(DSN,autocommit=True) as db:
        validate_target(db.info.get_parameters())
        with db.transaction(force_rollback=True):
            db.execute('create role validation_migrator_probe nologin createrole')
            db.execute('set local role validation_migrator_probe')
            try:
                with db.transaction():db.execute(block)
            except psycopg.errors.RaiseException as error:
                print('REPRODUCED',error.sqlstate,error.diag.message_primary)
                return
            raise AssertionError('Expected the original foundation role audit to fail')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['bootstrap','bootstrap-nonsuper', 'validate','validate-nonsuper', 'stop','stop-nonsuper','reproduce-role-error'])
    args = parser.parse_args()
    if args.action.endswith('-nonsuper'):
        # Separate role namespace is required: roles are cluster-wide. Reuse the
        # already installed binaries, preserving previous clusters/evidence.
        CLUSTER=BASE/'cluster-nonsuper'
        DSN=DSN.replace('55443','55444')
    if args.action in ('bootstrap','bootstrap-nonsuper'):
        bootstrap()
    elif args.action == 'validate':
        validate()
    elif args.action == 'validate-nonsuper':
        validate(non_superuser=True)
    elif args.action == 'reproduce-role-error':
        reproduce_role_error()
    else:
        run([BIN / 'pg_ctl.exe', '-D', CLUSTER, '-m', 'fast', '-w', 'stop'])
