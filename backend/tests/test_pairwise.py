import copy
import numpy as np
import pytest
from platecoach_ml.pairwise import *

def cards():
    result=[]
    for j in range(10):
        c={'id':str(j),'name':'apple' if j%2 else 'rice','nutrients':{'calories_kcal':100+j,'protein_g':2,'carbohydrate_g':20,'fat_g':1},
           'food_valid':True,'basis_verified':True,'description_reviewed':True,'ingredients':None,'allergens':None}
        c['version']=checksum(c)
        result.append(c)
    return result

def session(tmp_path):
    p=tmp_path/'session.json'
    create(p,cards(),{'owner_approved':True,'privacy_consent_approved':True,'approval_reference':'synthetic fixture','retention_days':7,'local_storage_reviewed':True},
           {'adult_18_or_over':True,'voluntary_consent':True},{'remaining':{'calories_kcal':200}})
    return json.loads(p.read_text())

def test_gate_and_unknown_eligibility(tmp_path):
    with pytest.raises(ValueError):create(tmp_path/'x',cards(),{}, {},{})
    assert not eligible(cards()[0],{'excluded_allergens':['milk']})

def test_logistic_symmetry_and_non_directional_labels():
    foods=cards()
    event={'phase':'support','a':foods[0],'b':foods[1],'response':'prefer_a'}
    model=fit([event]*10)
    assert model['gradient_max']<1e-7
    d=vector(foods[0])-vector(foods[1])
    w=np.array(model['weights'])
    assert expit(d@w)>.5
    assert expit(d@w)+expit(-d@w)==pytest.approx(1)
    assert fit([dict(event,response='skipped')])['directional_support']==0
    assert fit([dict(event,response='neither')])['directional_support']==0
    assert fit([dict(event,response='no_preference')])['directional_support']==0

def test_complete_workflow_freeze_and_recovery(tmp_path):
    s=session(tmp_path)
    pairs=[frozenset((p['a']['id'],p['b']['id'])) for p in s['schedule']]
    assert len(set(pairs))==40
    for j in range(40):
        card=present(s)
        assert card==present(s)
        respond(s,OUTCOMES[j%5])
        if j==19:
            frozen=fit(s['events'])
    original=copy.deepcopy(s['model'])
    report=evaluate(s)
    assert set(report['response_counts'])==set(OUTCOMES)
    assert s['model']==original
    assert sum(report['response_counts'].values())==20
    s['events'][0]['response']='skipped'
    with pytest.raises(ValueError):evaluate(s)

def test_no_query_fit():
    c=cards()
    e={'phase':'support','a':c[0],'b':c[1],'response':'prefer_b'}
    evaluation=dict(e,phase='evaluation',response='prefer_a')
    assert fit([e])==fit([e,evaluation])
