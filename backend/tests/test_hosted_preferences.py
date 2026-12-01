from contextlib import contextmanager
from types import SimpleNamespace
from uuid import uuid4
import pytest
from platecoach_api import hosted_preferences as hosted

class Pool:
    def __init__(self,safe=True):self.safe=safe
    @contextmanager
    def connection(self):yield self
    @contextmanager
    def transaction(self):yield self
    def execute(self,query):return SimpleNamespace(fetchone=lambda:(True,True) if self.safe else (False,False))

def test_hosted_composition_reuses_candidate_repository_and_defaults_disabled(monkeypatch):
    monkeypatch.delenv('PLATECOACH_PREFERENCE_MODE',raising=False)
    subject=uuid4();captured=[]
    @contextmanager
    def transaction(connection,identity):
        captured.append(identity.subject)
        yield connection
    monkeypatch.setattr(hosted,'recommendation_transaction',transaction)
    class Repository:
        def __init__(self,connection,owner):assert owner==subject
        def preference_inputs(self,request):return ['fixture'],{'targets':None},{}
    monkeypatch.setattr(hosted,'Repository',Repository)
    pools={'preferences':Pool(),'recommendation':Pool()}
    service=hosted.create_preference_service(pools)
    assert service.mode=='disabled'
    candidates,context=service.provider(subject,object())
    assert context=={'targets':None}
    assert len(candidates)==18
    assert any('vegan' in c.dietary_tags for c in candidates)
    assert all(c.food.source_version=='usda-final-v1' for c in candidates)
    assert captured==[subject]
    assert service.repository.connection_factory.__self__ is pools['preferences']

def test_missing_rls_blocks_hosted_composition():
    with pytest.raises(ValueError):hosted.create_preference_service({'preferences':Pool(False)})

def test_explicit_cors_preserves_bearer_boundary():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from platecoach_api.browser_origins import configure_cors
    app=FastAPI()
    configure_cors(app,'https://platecoach.example')
    @app.get('/probe')
    def probe():return {'ok':True}
    with TestClient(app) as client:
        headers={'Origin':'https://platecoach.example','Access-Control-Request-Method':'GET','Access-Control-Request-Headers':'authorization'}
        response=client.options('/probe',headers=headers)
        assert response.headers['access-control-allow-origin']=='https://platecoach.example'
        assert 'access-control-allow-credentials' not in response.headers
        response=client.get('/probe',headers={'Origin':'https://untrusted.example'})
        assert 'access-control-allow-origin' not in response.headers
    with pytest.raises(ValueError):configure_cors(FastAPI(),'*')
