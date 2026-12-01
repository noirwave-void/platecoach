"""Real USDA and actual pairwise learning in a disposable synthetic demo store."""
import numpy as np
import pytest
from fastapi.testclient import TestClient
from platecoach_api.presentation import create_demo_app
from platecoach_ml.pairwise import vector

HEADERS={'X-PlateCoach-Demo':'synthetic-presentation'}


def test_demo_is_opt_in_and_rejects_cross_origin(monkeypatch,tmp_path):
    monkeypatch.delenv('PLATECOACH_DEMO',raising=False)
    with pytest.raises(RuntimeError,match='explicit'):create_demo_app(tmp_path/'demo.db')
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    with TestClient(create_demo_app(tmp_path/'demo.db')) as client:
        assert client.get('/demo/session').status_code==401
        assert client.get('/demo/session',headers={**HEADERS,'Origin':'https://untrusted.example'}).status_code==403


def test_real_catalogue_learning_changes_inference_and_survives_restart(monkeypatch,tmp_path):
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    path=tmp_path/'demo.db'
    body={'local_date':'2026-11-30','personalize':True}
    # Controlled synthetic fixture choices, never ingested as genuine interactions.
    import random
    monkeypatch.setattr(random.SystemRandom,'sample',lambda self,population,k:[population[-1],population[0]])
    with TestClient(create_demo_app(path)) as client:
        def call(method,route,**kwargs):
            response=client.request(method,route,headers=HEADERS,**kwargs)
            assert response.status_code==200,response.text
            return response.json()
        catalog=call('GET','/demo/catalogue')
        assert catalog['total']==13648 and catalog['complete']==13588
        banana=next(f for f in catalog['foods'] if f['sourceFoodId']=='173944')
        assert banana['nutrition']['calories']==89
        session={'profile':{'name':'Synthetic fixture'},'meals':[],'weights':[],'workouts':[],'dietaryPattern':'non_vegetarian'}
        call('PUT','/demo/session',json=session)
        baseline=call('POST','/demo/coach',json=body)
        first=[r['candidate_id'] for r in baseline['recommendations']]
        current=baseline
        for i in range(4):
            if i==3:
                call('POST','/demo/personalization/start',json={'continue_session':True})
                current=call('POST','/demo/coach',json=body)
            choice={'presentation_id':current['presentation']['id'],'outcome':'prefer_a'}
            result=call('POST','/demo/feedback',json=choice)
            assert call('POST','/demo/feedback',json=choice)['duplicate']
            current=call('POST','/demo/coach',json=body)
        assert current['learning']['choices']==4 and current['learning']['converged']
        assert current['learning']['weight_norm']>0 and current['learning']['gradient_max']<1e-7
        ranked=[r['candidate_id'] for r in current['recommendations']]
        assert ranked!=first
        assert current['recommendations'][0]['ranking_mode']=='experimental_pairwise'
        model=client.app.state.store.read('model')['model']
        top=current['recommendations'][0]
        card={'name':top['food']['description'],'nutrients':top['nutrients']}
        assert top['preference_score']==pytest.approx(float(vector(card)@np.array(model['weights'])))
    with TestClient(create_demo_app(path)) as client:
        assert client.get('/demo/session',headers=HEADERS).json()==session
        recovered=client.post('/demo/coach',json=body,headers=HEADERS).json()
        assert recovered['learning']['choices']==4
        assert [r['candidate_id'] for r in recovered['recommendations']]==ranked
        assert client.delete('/demo/model',headers=HEADERS).json()['reset']
        assert client.post('/demo/coach',json=body,headers=HEADERS).json()['learning']['choices']==0


@pytest.mark.parametrize('outcomes', [('skipped','neither','no_preference'),('prefer_a','prefer_b','skipped')])
def test_three_questions_are_finite_and_neutral_responses_are_not_learning(monkeypatch,tmp_path,outcomes):
    monkeypatch.setenv('PLATECOACH_DEMO','1');path=tmp_path/'demo.db'
    body={'local_date':'2026-11-30','personalize':True}
    with TestClient(create_demo_app(path)) as client:
        for i,outcome in enumerate(outcomes):
            question=client.post('/demo/coach',json=body,headers=HEADERS).json()['presentation']
            # Repeated refresh and a second view must show the same exposure.
            assert client.post('/demo/coach',json=body,headers=HEADERS).json()['presentation']['id']==question['id']
            payload={'presentation_id':question['id'],'outcome':outcome}
            answer=client.post('/demo/feedback',json=payload,headers=HEADERS).json()
            assert answer['session']['completed']==i+1
            retry=client.post('/demo/feedback',json=payload,headers=HEADERS).json()
            assert retry['duplicate'] and retry['session']['completed']==i+1
        done=client.post('/demo/coach',json=body,headers=HEADERS).json()
        assert done['session']['complete'] and done['presentation'] is None
        assert done['session']['directional']==sum(o in ('prefer_a','prefer_b') for o in outcomes)
        assert done['learning']['choices']==done['session']['directional']
        assert done['fallback']=='insufficient_evidence'
        assert done['session']['outcomes']['skipped']==1
    with TestClient(create_demo_app(path)) as client:
        done=client.post('/demo/coach',json=body,headers=HEADERS).json()
        assert done['session']['complete']
        client.post('/demo/personalization/start',json={'continue_session':True},headers=HEADERS)
        continued=client.post('/demo/coach',json=body,headers=HEADERS).json()
        assert continued['session']['completed']==0 and continued['presentation']
        assert continued['learning']['choices']==done['learning']['choices']


def test_conflicting_retry_does_not_change_recorded_answer_and_rec_mode_does_not_collect(monkeypatch,tmp_path):
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    with TestClient(create_demo_app(tmp_path/'demo.db')) as client:
        recommendations=client.post('/demo/coach',json={'local_date':'2026-11-30'},headers=HEADERS).json()
        assert recommendations['presentation'] is None
        body={'local_date':'2026-11-30','personalize':True}
        question=client.post('/demo/coach',json=body,headers=HEADERS).json()['presentation']
        choice={'presentation_id':question['id'],'outcome':'prefer_a'}
        assert client.post('/demo/feedback',json=choice,headers=HEADERS).status_code==200
        choice['outcome']='prefer_b'
        response=client.post('/demo/feedback',json=choice,headers=HEADERS)
        assert response.status_code==409 and response.json()['detail']['code']=='answered'
        assert client.app.state.store.read('model')['model']['directional_support']==1
        assert len(client.app.state.store.read('personalization')['completed'])==1



def test_feedback_storage_failure_rolls_back_and_retry_applies_once(monkeypatch,tmp_path):
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    app=create_demo_app(tmp_path/'demo.db')
    with TestClient(app,raise_server_exceptions=False) as client:
        body={'local_date':'2026-11-30','personalize':True}
        question=client.post('/demo/coach',json=body,headers=HEADERS).json()['presentation']
        original=app.state.store.write
        def fail_progress(key,value):
            if key=='personalization':raise RuntimeError('synthetic storage failure')
            return original(key,value)
        monkeypatch.setattr(app.state.store,'write',fail_progress)
        choice={'presentation_id':question['id'],'outcome':'prefer_a'}
        assert client.post('/demo/feedback',json=choice,headers=HEADERS).status_code==500
        assert app.state.store.read('model')['version']==0
        assert app.state.store.read('personalization')['completed']==[]
        monkeypatch.setattr(app.state.store,'write',original)
        recovered=client.post('/demo/coach',json=body,headers=HEADERS).json()
        assert recovered['presentation']['id']==question['id']
        answer=client.post('/demo/feedback',json=choice,headers=HEADERS).json()
        assert answer['session']['completed']==1
        assert client.post('/demo/feedback',json=choice,headers=HEADERS).json()['duplicate']
        assert app.state.store.read('model')['model']['directional_support']==1


def test_expired_question_is_recoverable_without_fabricated_completion(monkeypatch,tmp_path):
    from platecoach_api.presentation import SUBJECT
    monkeypatch.setenv('PLATECOACH_DEMO','1');path=tmp_path/'demo.db'
    app=create_demo_app(path)
    with TestClient(app) as client:
        body={'local_date':'2026-11-30','personalize':True}
        question=client.post('/demo/coach',json=body,headers=HEADERS).json()['presentation']
        with app.state.store.transaction(SUBJECT):
            app.state.store.get(SUBJECT).presentations[question['id']]['presented_at']='2020-01-01T00:00:00+00:00'
        response=client.post('/demo/feedback',headers=HEADERS,json={'presentation_id':question['id'],'outcome':'prefer_a'})
        assert response.status_code==409 and response.json()['detail']['code']=='expired'
    with TestClient(create_demo_app(path)) as client:
        recovered=client.post('/demo/coach',json=body,headers=HEADERS).json()
        assert recovered['presentation']['id']!=question['id']
        assert recovered['session']['completed']==0 and recovered['learning']['choices']==0
        half=client.post('/demo/coach',headers=HEADERS,json={**body,'personalize':False,'portion_scale':.5}).json()
        full=client.post('/demo/coach',headers=HEADERS,json={**body,'personalize':False}).json()
        a={r['candidate_id']:r['nutrients'] for r in half['recommendations']}
        for row in full['recommendations']:
            assert float(a[row['candidate_id']]['calories_kcal'])==pytest.approx(float(row['nutrients']['calories_kcal'])/2)
            assert row['quantity']==pytest.approx(row['food']['portionGrams'])



def test_changed_diet_replaces_ineligible_question_without_counting_an_answer(monkeypatch,tmp_path):
    import random
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    monkeypatch.setattr(random.SystemRandom,'sample',lambda self,population,k:[population[0],population[-1]])
    app=create_demo_app(tmp_path/'demo.db')
    with TestClient(app) as client:
        body={'local_date':'2026-11-30','personalize':True}
        question=client.post('/demo/coach',json=body,headers=HEADERS).json()['presentation']
        assert 'Chicken' in question['a']['name']
        client.put('/demo/session',json={'dietaryPattern':'vegetarian','meals':[]},headers=HEADERS)
        response=client.post('/demo/feedback',headers=HEADERS,json={'presentation_id':question['id'],'outcome':'prefer_a'})
        assert response.status_code==409 and response.json()['detail']['code']=='stale'
        current=client.post('/demo/coach',json=body,headers=HEADERS).json()
        assert current['session']['completed']==0 and current['learning']['choices']==0
        assert current['presentation']['id']!=question['id']
        assert all('chicken' not in current['presentation'][side]['name'].lower() for side in ('a','b'))
        assert all('chicken' not in row['display_name'].lower() for row in current['recommendations'])


@pytest.mark.parametrize('pattern,count',[('vegan',7),('vegetarian',11),('eggetarian',14),('non_vegetarian',18)])
def test_real_meals_with_conflicting_macros_and_adaptive_portions(monkeypatch,tmp_path,pattern,count):
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    with TestClient(create_demo_app(tmp_path/'adaptive.db')) as client:
        state={'dietaryPattern':pattern,'targets':{'calorieTarget':1100,'proteinG':115,'carbohydrateG':5,'fatG':68},'meals':[]}
        assert client.put('/demo/session',json=state,headers=HEADERS).status_code==200
        body={'local_date':'2026-12-01','personalize':True,'adaptive_portions':True}
        result=client.post('/demo/coach',json=body,headers=HEADERS).json()
        assert len(result['recommendations'])==count and result['presentation']
        for row in result['recommendations']:
            assert pattern in row['food']['dietaryPatterns']
            assert .25<=row['food']['portionScale']<=1.5
            assert row['nutrients']['calories_kcal']<=1100
            assert row['quantity']==pytest.approx(row['food']['portionGrams']*row['food']['portionScale'])
            assert row['nutrients']['protein_g']==pytest.approx(row['quantity']/100*row['food']['nutrition']['protein'])
        for side in ('a','b'):
            card=result['presentation'][side]
            row=next(r for r in result['recommendations'] if r['candidate_id']==card['id'])
            assert float(card['quantity'])==pytest.approx(row['quantity'])
        # Both independently adapted question portions remain valid on submission.
        answer=client.post('/demo/feedback',json={'presentation_id':result['presentation']['id'],'outcome':'prefer_a'},headers=HEADERS)
        assert answer.status_code==200,answer.text
        state['targets'].update(calorieTarget=0)
        client.put('/demo/session',json=state,headers=HEADERS)
        exhausted=client.post('/demo/coach',json=body,headers=HEADERS).json()
        assert exhausted['recommendations']==[] and exhausted['presentation'] is None
        state['targets']['calorieTarget']=1100;state['excludedAllergens']=['soy']
        client.put('/demo/session',json=state,headers=HEADERS)
        assert not client.post('/demo/coach',json=body,headers=HEADERS).json()['recommendations']
