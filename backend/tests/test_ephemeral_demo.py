import secrets
from fastapi.testclient import TestClient
from platecoach_api.ephemeral_demo import create_ephemeral_demo_app
from platecoach_api.auth import VerifiedIdentity,AuthenticationError
from uuid import UUID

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

def test_verified_accounts_are_disjoint_from_demo_and_each_other_and_disable_collection(monkeypatch):
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    subjects={'a':UUID('00000000-0000-0000-0000-000000000001'),'b':UUID('00000000-0000-0000-0000-000000000002')}
    def verify(token):
        if token not in subjects:raise AuthenticationError('Rejected')
        return VerifiedIdentity(subjects[token])
    a={'X-PlateCoach-Demo':'personal-temporary','Authorization':'Bearer a'}
    b={**a,'Authorization':'Bearer b'}
    demo={'X-PlateCoach-Demo':'synthetic-presentation','X-PlateCoach-Session':secrets.token_urlsafe(32)}
    app=create_ephemeral_demo_app(identity_verifier=verify)
    with TestClient(app) as client:
        assert client.put('/demo/session',headers=demo,json={'profile':{'name':'Sample Alex'},'dietaryPattern':'vegan'}).status_code==200
        for headers in (a,b):assert client.get('/demo/session',headers=headers).json() is None
        state={'profile':{'name':'Authorized test A'},'profileComplete':True,'dietaryPattern':'vegetarian','meals':[],'workouts':[],'targets':None}
        assert client.put('/demo/session',headers=a,json=state).status_code==200
        assert client.get('/demo/session',headers=a).json()==state
        assert client.get('/demo/session',headers=b).json() is None
        # Even copying a demo capability cannot override the verified account identity.
        assert client.get('/demo/session',headers={**b,'X-PlateCoach-Session':demo['X-PlateCoach-Session']}).json() is None
        assert client.get('/demo/session',headers=demo).json()['profile']['name']=='Sample Alex'
        assert client.get('/demo/session',headers={**a,'Authorization':'Bearer forged'}).status_code==401
        assert client.get('/demo/session',headers={'X-PlateCoach-Demo':'personal-temporary',**{k:v for k,v in demo.items() if k!='X-PlateCoach-Demo'}}).status_code==401
        assert client.get('/demo/session',headers={**demo,'Authorization':'Bearer a'}).status_code==401
        for pattern,expected in [('vegan',7),('vegetarian',11),('eggetarian',14),('non_vegetarian',18)]:
            state['dietaryPattern']=pattern;client.put('/demo/session',headers=a,json=state)
            result=client.post('/demo/coach',headers=a,json={'local_date':'2026-11-30','personalize':True,'dietary_pattern':pattern}).json()
            assert len(result['recommendations'])==expected
            assert result['mode']=='disabled' and result['presentation'] is None
            assert result['learning']['choices']==0 and not result['learning']['collection_enabled']
        for path in ('feedback','personalization/start'):
            assert client.post('/demo/'+path,headers=a,json={}).status_code==403
        assert client.delete('/demo/model',headers=a).status_code==403
        # A new HTTP connection/session restores only this identity's records.
    with TestClient(app) as returned:assert returned.get('/demo/session',headers=a).json()==state
    with TestClient(create_ephemeral_demo_app(identity_verifier=verify)) as restarted:
        assert restarted.get('/demo/session',headers=a).json() is None

def test_cors_allows_bearer_only_from_deployed_frontend(monkeypatch):
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    monkeypatch.setenv('PLATECOACH_DEMO_ALLOWED_ORIGINS','https://platecoach.vercel.app,https://platecoach-43c2.vercel.app')
    with TestClient(create_ephemeral_demo_app()) as client:
        headers={'Origin':'https://platecoach-43c2.vercel.app','Access-Control-Request-Method':'PUT','Access-Control-Request-Headers':'authorization,x-platecoach-demo,content-type'}
        response=client.options('/demo/session',headers=headers)
        assert response.status_code==200 and response.headers['access-control-allow-origin']==headers['Origin']
        canonical=client.options('/demo/session',headers={**headers,'Origin':'https://platecoach.vercel.app'})
        assert canonical.status_code==200 and canonical.headers['access-control-allow-origin']=='https://platecoach.vercel.app'
        assert client.options('/demo/session',headers={**headers,'Origin':'https://untrusted.example'}).status_code==400
