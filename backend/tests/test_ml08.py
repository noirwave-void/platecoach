import copy
import pytest

from platecoach_ml.revised_content import Representation,Regression,cholesky,cg,calibrated,fit_residual_bias

META={'origin':'synthetic_test_fixture','rating_scale':[0,100],'policy':{'split_kind':'participant_food_group'}}


def fixture():
    features={'a':{'name':'red apple','category':'fruit'},'b':{'name':'cake','category':'bakery'},
              'c':{'name':'green apple','category':'fruit'},'held':{'name':'future unique','category':'novel'}}
    rows=[dict(user='u',item='a',event='a',rating=90,partition='train'),
          dict(user='u',item='b',event='b',rating=10,partition='train'),
          dict(user='v',item='c',event='c',rating=80,partition='train')]
    return rows,features


def test_train_only_idf_vocabulary_and_char_coverage():
    rows,f=fixture();rep=Representation('word_char_category').fit({'a','b','c'},f)
    assert 'future' not in rep.idf['word'] and 'novel' not in rep.categories
    assert rep.vector({'name':'apples','category':None})
    assert not rep.vector({'name':'','category':None})
    assert Representation.load(rep.export()).vector(f['a'])==rep.vector(f['a'])


def test_spd_solver_agreement():
    a=[[4.,1.],[1.,3.]];b=[1.,2.]
    exact,_=cholesky(a,b);iterative,status=cg(a,b)
    assert status['converged'] and exact==pytest.approx(iterative,abs=1e-9)
    assert exact==pytest.approx([1/11,7/11])


def test_converged_ridge_free_intercept_roundtrip_and_elastic():
    rows,f=fixture()
    ridge=Regression('word_category',.01).fit(rows,f,META,None)
    iterative=Regression('word_category',.01).fit(rows,f,META,None,solver='cg')
    assert ridge.info['converged'] and ridge.info['kkt_max']<1e-7
    assert ridge.predict(f['a'])==pytest.approx(iterative.predict(f['a']),abs=1e-6)
    assert ridge.predict(f['a'])>ridge.predict(f['b'])
    assert Regression.load(ridge.export()).predict(f['a'])==ridge.predict(f['a'])
    assert ridge.predict({'name':'','category':None})==ridge.mean
    elastic=Regression('word_category',.01,'elastic',.2).fit(rows,f,META,None)
    assert elastic.info['converged'] and elastic.info['kkt_max']<=1e-6
    with pytest.raises(ValueError):Regression('word',.01).fit(rows,f,{**META,'origin':'external'},None)


def test_personalization_is_inference_only_and_does_not_use_query_labels():
    rows,f=fixture();rep=Representation('word_char').fit({'a','b','c'},f)
    base=lambda r:50.
    query={**rows[2],'user':'u'};support=rows[:2];old=copy.deepcopy(support)
    for method in ['offset','similarity']:
        x=calibrated(base,query,support,f,rep,method,5.)
        assert x==calibrated(base,{**query,'rating':-999},support,f,rep,method,5.)
        assert 0<=x<=100 and support==old
        assert calibrated(base,query,[],f,rep,method,5.)==50
        with pytest.raises(ValueError):calibrated(base,query,[query],f,rep,method,5.)
    bias=fit_residual_bias(rows,[50,50,50],META,None)
    assert bias['converged']


def test_food_aggregation_preserves_individual_rating_loss_and_gradient():
    rows,f=fixture();rows += [dict(user='other',item='a',event='other',rating=0,partition='train')]
    model=Regression('word',.01).fit(rows,f,META,None)
    loss=0.;gradient={t:.01*v for t,v in model.coef.items()};intercept_gradient=0.
    for r in rows:
        x=model.rep.vector(f[r['item']]);error=model.raw(x)-r['rating']
        loss+=.5*error*error/len(rows);intercept_gradient+=error/len(rows)
        for t,v in x.items():gradient[t]+=error*v/len(rows)
    loss+=.005*sum(v*v for v in model.coef.values())
    assert model.info['objective']==pytest.approx(loss,abs=1e-9)
    assert abs(intercept_gradient)<1e-7 and max(map(abs,gradient.values()))<1e-7
