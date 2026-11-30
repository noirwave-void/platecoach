import copy
import json
from pathlib import Path
import numpy as np
import pytest
from platecoach_ml.foodcom_models import (Ratings,Bias,ExplicitMF,Content,metric,prior_history,
                                         frozen_history,support_panel,calibrate,topk)
from platecoach_ml.train_foodcom_ml08b import gate,load_rows,duration


def fixture():
    return Ratings(np.array([0,0,1,1]),np.array([0,1,0,1]),np.array([5.,1.,4.,2.]),'train')


def test_source_disposition_is_narrow_and_test_reader_refuses(tmp_path):
    p=json.loads(Path('docs/03-engineering-feasibility/ML08B_PROTOCOL.json').read_text())
    meta={'origin':'external','source_sha256':p['source_sha256'],
          'policy':{'validation':p['validation_start'],'test':p['test_start']}}
    gate(p,meta)
    for key,value in [('commercial_rights','approved'),('test_access',True),('source_sha256','other')]:
        bad={**p,key:value}
        with pytest.raises(ValueError):gate(bad,meta)
    with pytest.raises(ValueError):gate(p,{**meta,'origin':'first_party'})
    # Reject before attempting to open any test file, even one with malformed labels.
    with pytest.raises(ValueError):load_rows(tmp_path/'test.jsonl',{}, {},p)
    f=tmp_path/'train.jsonl'
    f.write_text(json.dumps({'time':p['validation_start'],'rating':5,'user':'u','item':'i'}))
    with pytest.raises(ValueError):load_rows(f,{'i':0},{},p)


def test_explicit_models_use_training_only_and_unknown_ids_fall_back():
    rows=fixture();cfg={'penalty':10.,'iterations':50,'max_change':1e-6}
    b=Bias().fit(rows,3,3,cfg)
    config={'factors':2,'epochs':2,'batch':2,'learning_rate':.01,'regularization':.05,'initializer_sd':.05}
    model=ExplicitMF().fit(rows,b,config)
    assert model.predict(np.array([2]),np.array([2]))==pytest.approx([b.mean])
    assert np.all(model.u[2]==0) and np.all(model.i[2]==0)
    assert len(model.history)==2 and all(np.isfinite(x['observed_objective']) for x in model.history)
    with pytest.raises(ValueError):Bias().fit(Ratings(rows.user,rows.item,rows.rating,'validation'),3,3,cfg)
    assert len(rows.rating)==4  # no generated missing-cell training rows


def test_history_is_prior_only_and_future_labels_do_not_change_it():
    rows=fixture();x=prior_history(rows,2,2)
    changed=Ratings(rows.user,rows.item,np.array([5.,1.,4.,5.]),'train')
    assert np.array_equal(x,prior_history(changed,2,2))
    assert x[0]==pytest.approx([3,3,0,0])
    assert x[1,2]==pytest.approx(np.log(2))


def test_personal_support_is_chronological_and_query_labels_are_unused():
    val=Ratings(np.zeros(8,dtype=int),np.arange(8),np.array([5.,1.,4.,2.,3.,5.,4.,1.]),'validation')
    times=[f'2020-01-0{i+1}' for i in range(8)];events=list('abcdefgh')
    panels=support_panel(val,times,events,np.ones(8,dtype=bool),5)
    support,query=panels[0];pred=np.full(8,3.)
    altered=val.rating.copy();altered[query]=999
    assert np.array_equal(calibrate(pred,val.rating,support,query,3),calibrate(pred,altered,support,query,3))
    assert not set(support)&set(query) and list(query)==[5,6,7]
    assert np.array_equal(calibrate(pred,val.rating,support,query,0),pred[query])
    with pytest.raises(ValueError):calibrate(pred,val.rating,support,support,3)


def test_content_idf_and_scaling_are_training_only():
    rows=fixture();b=Bias().fit(rows,3,3,{'penalty':10.,'iterations':50,'max_change':1e-6})
    texts=['name:apple|ingredient:apple','name:cake|ingredient:flour','name:future|ingredient:unknown']
    nums=np.array([[1.,2.],[3.,4.],[9999.,np.nan]],dtype='float32')
    cfg={'hash_dimensions':32,'ridge_alpha':1.,'tolerance':1e-5,'max_iter':100,'svd_components':1,'svd_iterations':5}
    model=Content().fit(rows,texts,nums,b,cfg)
    assert model.numeric_mean==pytest.approx([2.,3.])
    assert model.known_fractions[2]==0 and model.known_fractions[0]==1
    assert model.info['training_unique_foods']==2
    assert np.all(np.isfinite(model.population))


def test_metrics_and_full_catalogue_ties_are_deterministic():
    score=np.array([2.,2.,4.,4.,1.]);eligible=np.array([1,1,0,1,1],dtype=bool)
    assert list(topk(score,eligible,3))==[3,0,1]
    m=metric(np.array([1.,5.]),np.array([2.,4.]),np.array([0,1]))
    assert m['mae']==1 and m['rmse']==1 and m['participant_macro_mae']==1
    assert duration('PT1H30M')==90 and np.isnan(duration('NA'))


def test_external_content_contract_ignores_prohibited_fields_and_has_fallback():
    from platecoach_ml.diagnose_foodcom_ml08b import encode_recipe,content_predict
    r={'name':'apple','ingredients':['apple'],'category':'fruit','nutrients_reported':{'Calories':30}}
    a,n=encode_recipe(r)
    changed={**r,'review':'query label 5','ReviewCount':999,'weight':100,'AuthorName':'person'}
    b,m=encode_recipe(changed)
    assert a==b and np.array_equal(n,m,equal_nan=True)
    rows=fixture();bias=Bias().fit(rows,3,3,{'penalty':10.,'iterations':50,'max_change':1e-6})
    recipes=[r,{'name':'cake','ingredients':['flour']},{}];enc=[encode_recipe(x) for x in recipes]
    model=Content().fit(rows,['|'.join(ts) for ts,v in enc],np.array([v for ts,v in enc]),bias,
        {'hash_dimensions':32,'ridge_alpha':1.,'tolerance':1e-5,'max_iter':100,'svd_components':1,'svd_iterations':5})
    fallback=4.631234567891
    pred=content_predict(model.saveable(),recipes,fallback)
    assert pred[:2]==pytest.approx(model.population[:2],abs=1e-5)
    assert pred[2]==fallback
