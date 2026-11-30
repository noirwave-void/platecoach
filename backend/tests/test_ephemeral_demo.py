import secrets
from fastapi.testclient import TestClient
from platecoach_api.ephemeral_demo import create_ephemeral_demo_app

def test_temporary_sessions_isolated_real_catalogue_and_genuine_learning(monkeypatch):
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    a={'X-PlateCoach-Demo':'synthetic-presentation','X-PlateCoach-Session':secrets.token_urlsafe(32)}
    b={**a,'X-PlateCoach-Session':secrets.token_urlsafe(32)}
    with TestClient(create_ephemeral_demo_app()) as client:
        assert client.get('/health/live').json()['reset_on_restart']
        catalogue=client.get('/demo/catalogue',headers=a).json()
        assert catalogue['total']==13648 and catalogue['complete']==13588
        assert client.put('/demo/session',headers=a,json={'dietaryPattern':'vegan','profile':{'name':'Synthetic'},'meals':[]}).status_code==200
        assert client.get('/demo/session',headers=b).json() is None
        body={'local_date':'2026-11-30','personalize':True,'dietary_pattern':'vegan'}
        for _ in range(3):
            result=client.post('/demo/coach',headers=a,json=body).json()
            assert len(result['recommendations'])==7
            choice={'presentation_id':result['presentation']['id'],'outcome':'prefer_a'}
            assert client.post('/demo/feedback',headers=a,json=choice).status_code==200
            assert client.post('/demo/feedback',headers=a,json=choice).json()['duplicate']
        assert client.post('/demo/coach',headers=a,json=body).json()['learning']['choices']==3
        assert client.post('/demo/coach',headers=b,json={'local_date':'2026-11-30'}).json()['learning']['choices']==0
    with TestClient(create_ephemeral_demo_app()) as restarted:
        assert restarted.get('/demo/session',headers=a).json() is None
