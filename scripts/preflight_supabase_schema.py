"""Consolidated user-run read-only hosted preflight. Never executes migrations."""
import os
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend/src'))
import psycopg
import deploy_supabase_schema as deploy
from platecoach_catalog.deployment_checks import run as catalog_checks
from platecoach_catalog.view_audit import render_evidence


def collect(db,migrations):
    report={'read_only':True,'migration_execution':False,'checks':[],'blockers':[]}
    def attempt(name,fn):
        try:
            with db.transaction():
                value=fn()
            report['checks'].append({'check':name,'passed':True})
            return value
        except deploy.StopDeployment as error:
            report['checks'].append({'check':name,'passed':False,'failure':str(error)})
        except Exception:
            report['checks'].append({'check':name,'passed':False,'failure':'Read-only evidence unavailable; raw error suppressed.'})
        report['blockers'].append(name);return None
    results=catalog_checks(db,deploy.PLATFORM_SCHEMAS)
    report['checks'].extend(results)
    report['blockers'].extend(r['check'] for r in results if not r['passed'])
    monitoring=attempt('monitoring_exception_conditions',lambda:deploy.monitoring_checks(db))
    report['monitoring']=monitoring
    if monitoring:
        report['blockers'].extend(monitoring['blockers'])
        report['blockers'].extend('unreviewed_view:'+v for v in monitoring['other_view_blockers'])
    state=attempt('application_schema_catalog',lambda:deploy.schema_state(db))
    applied=attempt('supabase_migration_tracking_schema',lambda:deploy.history(db))
    ledger=attempt('ledger_visibility',lambda:db.execute("select to_regclass('platecoach_migrations.applied')").fetchone()[0])
    if state is not None:
        report['schema_counts']={key:len(value) for key,value in state.items()}
        if not ledger:
            for key in ('relations','functions','roles','constraints'):
                ok=not state[key];report['checks'].append({'check':'fresh_'+key,'passed':ok})
                if not ok:report['blockers'].append('untracked_'+key)
            if applied:report['blockers'].append('untracked_hosted_migration_versions')
            untracked=attempt('untracked_application_namespaces',lambda:db.execute("select exists(select 1 from pg_namespace where nspname in ('platecoach_private','platecoach_migrations'))").fetchone()[0])
            if untracked:report['blockers'].append('untracked_application_namespace')
            report['applied_versions']=[r[0] for r in (applied or [])]
        else:
            expected=[(v,n,deploy.PINS[n]) for v,n,_ in migrations]
            def ledger_check():
                deploy.require(db.execute('select version,name,sha256 from platecoach_migrations.applied order by version').fetchall()==expected,'Hash ledger differs from reviewed chain.')
                deploy.require(applied==[(v,) for v,_,_ in migrations],'Supabase history differs from reviewed chain.')
                stored=db.execute('select schema_sha256 from platecoach_migrations.deployment where singleton').fetchone()
                deploy.reconcile_fingerprint(db,stored[0] if stored else None,state)
            attempt('tracked_hashes_history_fingerprint',ledger_check)
            attempt('post_migration_security',lambda:deploy.verify(db))
    report['migration_compatibility']={
        'baseline':deploy.BASELINE,
        'foundation_sha256':deploy.PINS['202611270001_secure_database_foundation.sql'],
        'finding':'Locally corrected unapplied foundation retains denial of application views and checks the exact monitoring exception in SQL; all seven file hashes verified before connection.'}
    report['blockers']=sorted(set(report['blockers']))
    report['ready_for_schema_deployment']=not report['blockers']
    return report


def main():
    try:
        migrations=deploy.load_migrations()
        dsn=os.environ.get('PLATECOACH_MIGRATION_DATABASE_URL')
        deploy.require(bool(dsn),'Process migration variable is absent.')
        params=deploy.connection_parameters(dsn)
        with psycopg.connect(**params,autocommit=True) as db:
            with db.transaction():
                db.execute('set transaction read only')
                db.execute("set local statement_timeout='30s'")
                report=collect(db,migrations)
        print(render_evidence(report,dsn))
        return 0 if report['ready_for_schema_deployment'] else 2
    except deploy.StopDeployment as error:
        print('STOP: '+str(error));return 2
    except KeyboardInterrupt:
        print('Read-only preflight interrupted.');return 130
    except Exception:
        print('STOP: preflight unavailable; raw connection/server errors suppressed. No migrations executed.');return 3


if __name__=='__main__':raise SystemExit(main())
