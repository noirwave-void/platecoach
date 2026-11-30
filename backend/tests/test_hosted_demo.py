"""Hosted demo HTTP guards without any hosted credentials or network connection."""
import pytest
from fastapi.testclient import TestClient
from platecoach_api.hosted_demo import create_hosted_demo_app,NAMESPACE
from platecoach_api.presentation import load_foods

class UnusedPool:
    def close(self):pass

def test_hosted_demo_requires_opt_in_and_never_falls_back_to_sqlite(monkeypatch):
    monkeypatch.delenv('PLATECOACH_DEMO_HOSTED',raising=False)
    with pytest.raises(RuntimeError,match='explicit opt-in'):create_hosted_demo_app()
    monkeypatch.setenv('PLATECOACH_DEMO_HOSTED','1')
    monkeypatch.setenv('PLATECOACH_DEMO_DATABASE_URL','postgresql://postgres:private-password@wrong.example/db')
    with pytest.raises(RuntimeError) as stopped:create_hosted_demo_app()
    assert 'private-password' not in str(stopped.value) and 'wrong.example' not in str(stopped.value)

def test_http_namespace_required_and_cors_is_exact(monkeypatch):
    monkeypatch.setenv('PLATECOACH_DEMO','1');monkeypatch.setenv('PLATECOACH_DEMO_HOSTED','1')
    monkeypatch.setenv('PLATECOACH_DEMO_ALLOWED_ORIGINS','https://platecoach.example')
    app=create_hosted_demo_app(pool_override=UnusedPool(),catalogue_override=load_foods())
    with TestClient(app) as client:
        assert client.get('/health/live').json()['mode']=='synthetic-hosted-demo'
        assert client.get('/demo/session').status_code==401
        assert client.get('/demo/session',headers={'X-PlateCoach-Session':'guess'}).status_code==401
        headers={'Origin':'https://platecoach.example','Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'X-PlateCoach-Session,X-PlateCoach-Demo,Content-Type'}
        allowed=client.options('/demo/coach',headers=headers)
        assert allowed.status_code==200 and allowed.headers['access-control-allow-origin']=='https://platecoach.example'
        denied=client.options('/demo/coach',headers={**headers,'Origin':'https://untrusted.example'})
        assert denied.status_code==400 and 'access-control-allow-origin' not in denied.headers
        assert NAMESPACE.get() is None
