"""User-run read-only view preflight. No deployment/role/view modifications."""
import os
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend/src'))
from platecoach_catalog.view_audit import collect_public_view_findings, render_report
from deploy_supabase_schema import load_migrations, connection_parameters, StopDeployment
import psycopg


def main():
    try:
        load_migrations()  # Exact original seven files and native-validation hashes.
        dsn=os.environ.get('PLATECOACH_MIGRATION_DATABASE_URL')
        if not dsn:raise StopDeployment('Migration URL is absent from the process environment.')
        params=connection_parameters(dsn)  # Existing target + verified TLS guards, no network probes.
        with psycopg.connect(**params,autocommit=True) as db:
            with db.transaction():
                db.execute('set transaction read only')
                db.execute("set local statement_timeout='30s'")
                db.execute("set local search_path=pg_catalog")
                if db.execute('select current_database()').fetchone()[0]!='postgres':
                    raise StopDeployment('Connected database differs from the authorized target.')
                findings=collect_public_view_findings(db)
        print(render_report(findings,dsn))
        print('Read-only view inspection complete. No migrations or exception applied.')
        if not findings:print('No view matched this predicate; this does not certify the other deployment checks.')
        return 2 if findings else 0
    except StopDeployment as error:
        print('STOP: '+str(error));return 2
    except KeyboardInterrupt:
        print('Read-only inspection interrupted.');return 130
    except Exception as error:
        state=getattr(error,'sqlstate',None)
        safe=state if isinstance(state,str) and re.fullmatch('[A-Z0-9]{5}',state) else 'unavailable'
        print('STOP: read-only inspection failed; SQLSTATE='+safe+'. Raw exception suppressed; evidence is incomplete.')
        return 3


if __name__=='__main__':raise SystemExit(main())
