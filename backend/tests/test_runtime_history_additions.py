import importlib
from pathlib import Path
import pytest

def test_pinned_subsequent_history_is_accepted_but_unknown_and_tampered_are_denied(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2]/'scripts'))
    deploy=importlib.import_module('deploy_supabase_schema')
    migrations=deploy.load_migrations(approved_only=True)
    base=[(v,n,deploy.PINS[n]) for v,n,_ in migrations]
    demo=deploy.demo_migration()
    personal=('202612010001','202612010001_personal_meal_client_identity.sql',
              '8d9009e8403778d9774d504c44d9adbde26186f1c0dd8d20b997af0386d43c1f')
    actual=base+[(demo[0],demo[1],deploy.DEMO_SHA),personal]
    class Result:
        def __init__(self,rows):self.rows=rows
        def fetchall(self):return self.rows
        def fetchone(self):return self.rows[0]
    class DB:
        def execute(self,q):
            return Result(actual if 'from platecoach_migrations.applied' in q else [(deploy.TARGET,'fixture')])
    monkeypatch.setattr(deploy,'history',lambda db:[(r[0],) for r in actual])
    monkeypatch.setattr(deploy,'schema_state',lambda db:{})
    monkeypatch.setattr(deploy,'reconcile_fingerprint',lambda *args:None)
    assert deploy.committed_runtime_baseline(DB(),migrations,preferences=True) is False
    actual.append(('209901010001','unknown.sql','0'*64))
    with pytest.raises(deploy.StopDeployment):deploy.committed_runtime_baseline(DB(),migrations,preferences=True)
    actual.pop();actual[-1]=(*personal[:2],'0'*64)
    with pytest.raises(deploy.StopDeployment):deploy.committed_runtime_baseline(DB(),migrations,preferences=True)
