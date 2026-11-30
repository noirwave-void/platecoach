from decimal import Decimal
from uuid import uuid4
import numpy as np
import pytest
from fastapi.testclient import TestClient
from platecoach_api.app import app,authenticated_identity
from platecoach_api.auth import VerifiedIdentity
from platecoach_api.preferences import PreferenceService,Grant
from platecoach_domain.nutrition import FoodBasis,NUTRIENTS
from platecoach_domain.recommendations import Candidate

@pytest.fixture
def setup():
    user,other=uuid4(),uuid4()
    def candidate(key,values):
        f=FoodBasis(key,key,Decimal(100),'g',dict(zip(NUTRIENTS,map(Decimal,values))),'synthetic','v1')
        return Candidate(f,Decimal(100),'g')
    candidates=[candidate('rice',[100,2,20,1]),candidate('lentils',[90,8,12,1]),candidate('excluded',[1000,5,10,5])]
    def provider(subject,request):
        return candidates,{'targets':dict(zip(NUTRIENTS,[200,100,100,100])),'consumed':dict.fromkeys(NUTRIENTS,0)}
    service=PreferenceService(provider,mode='experimental_beta',grants={str(user):Grant('synthetic-consent',True),str(other):Grant('synthetic-consent-2',True)})
    app.state.preferences=service
    app.dependency_overrides[authenticated_identity]=lambda:VerifiedIdentity(user)
    yield TestClient(app),service,user,other
    app.dependency_overrides.clear()
    del app.state.preferences

BODY={'local_date':'2026-11-29','time_zone':'Asia/Kolkata','occasion':'lunch'}

def test_updates_isolation_modes_reset_and_nutrition(setup):
    client,s,u,other=setup
    before=client.post('/v1/recommendations',json=BODY).json()
    assert {r['candidate_id'] for r in before['recommendations']}=={'rice','lentils'}
    for j in range(5):
        card=client.post('/v1/recommendations',json=BODY).json()['presentation']
        outcome='prefer_a' if card['a']['id']=='rice' else 'prefer_b'
        response=client.post('/v1/preferences/feedback',json={'presentation_id':card['id'],'outcome':outcome})
        assert response.status_code==200
        assert client.post('/v1/preferences/feedback',json={'presentation_id':card['id'],'outcome':outcome}).json()['duplicate']
    ranked=client.post('/v1/recommendations',json=BODY).json()
    assert ranked['recommendations'][0]['candidate_id']=='rice'
    assert ranked['fallback'] is None
    assert s.status(other)['version']==0
    app.dependency_overrides[authenticated_identity]=lambda:VerifiedIdentity(other)
    assert client.post('/v1/preferences/feedback',json={'presentation_id':card['id'],'outcome':'prefer_a'}).status_code==404
    app.dependency_overrides[authenticated_identity]=lambda:VerifiedIdentity(u)
    s.mode='shadow'
    shadow=client.post('/v1/recommendations',json=BODY).json()
    assert shadow['recommendations'][0]['candidate_id']=='lentils'
    assert shadow['shadow_scores']
    s.mode='disabled'
    assert client.post('/v1/recommendations',json=BODY).json()['presentation'] is None
    assert client.delete('/v1/preferences/model').json()['reset']
    assert s.status(u)['version']==0

def test_outcomes_consent_failure_and_evaluation(setup):
    client,s,u,_=setup
    for outcome in ['neither','reject_a','reject_b','no_preference','skipped']:
        card=client.post('/v1/recommendations',json=BODY).json()['presentation']
        assert client.post('/v1/preferences/feedback',json={'presentation_id':card['id'],'outcome':outcome}).status_code==200
    assert s.status(u)['directional_support']==0
    state=s.repository.get(u)
    state.model={'weights':[float('nan')]*68,'directional_support':3}
    assert client.post('/v1/recommendations',json=BODY).json()['fallback']=='inference_unavailable'
    state.model=None
    s.grants[str(u)]=Grant('synthetic-consent',True,'evaluation')
    card=client.post('/v1/recommendations',json=BODY).json()['presentation']
    assert client.post('/v1/preferences/feedback',json={'presentation_id':card['id'],'outcome':'prefer_a'}).status_code==200
    assert state.model is None
    s.grants.clear()
    assert client.post('/v1/recommendations',json=BODY).json()['mode']=='disabled'
    assert client.post('/v1/preferences/feedback',json={'presentation_id':card['id'],'outcome':'prefer_a'}).status_code==403
    assert client.post('/v1/preferences/feedback',json={'presentation_id':card['id'],'outcome':'prefer_a','user_id':str(u)}).status_code==422

def test_stale_reset_and_frozen_evaluation_metrics(setup):
    client,s,u,_=setup
    first=client.post('/v1/recommendations',json=BODY).json()['presentation']
    second=client.post('/v1/recommendations',json=BODY).json()['presentation']
    assert client.post('/v1/preferences/feedback',json={'presentation_id':first['id'],'outcome':'prefer_a'}).status_code==200
    assert client.post('/v1/preferences/feedback',json={'presentation_id':second['id'],'outcome':'prefer_b'}).status_code==409
    state=s.repository.get(u)
    frozen=list(state.model['weights'])
    s.grants[str(u)]=Grant('synthetic-consent',True,'evaluation')
    card=client.post('/v1/recommendations',json=BODY).json()['presentation']
    assert 'probability_a' in card
    assert client.post('/v1/preferences/feedback',json={'presentation_id':card['id'],'outcome':'prefer_b'}).status_code==200
    assert state.model['weights']==frozen
    report=client.get('/v1/preferences/evaluation').json()
    assert report['directional']==1 and 'personal' in report['methods']
    client.delete('/v1/preferences/model')
    assert client.post('/v1/preferences/feedback',json={'presentation_id':card['id'],'outcome':'prefer_b'}).status_code==404

def test_model_update_failure_keeps_explicit_feedback(setup,monkeypatch):
    from platecoach_ml import pairwise
    client,s,u,_=setup
    def failed(events):
        raise ArithmeticError('synthetic solver failure')
    monkeypatch.setattr(pairwise,'fit',failed)
    card=client.post('/v1/recommendations',json=BODY).json()['presentation']
    assert client.post('/v1/preferences/feedback',json={'presentation_id':card['id'],'outcome':'prefer_a'}).status_code==200
    assert s.repository.get(u).events[0]['response']=='prefer_a'
    assert s.repository.get(u).model is None
    assert client.post('/v1/recommendations',json=BODY).json()['fallback']=='insufficient_evidence'

def test_storage_failure_uses_filtered_deterministic_result(setup,monkeypatch):
    import psycopg
    client,s,u,_=setup
    def unavailable(subject):
        raise psycopg.OperationalError('synthetic outage')
    monkeypatch.setattr(s,'grant',unavailable)
    result=client.post('/v1/recommendations',json=BODY).json()
    assert result['fallback']=='preference_storage_unavailable'
    assert {r['candidate_id'] for r in result['recommendations']}=={'rice','lentils'}
