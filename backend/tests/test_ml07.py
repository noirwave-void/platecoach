import json
import math

import pytest

from platecoach_ml.core import RatingBias
from platecoach_ml.content_regression import ContentRidge,MeanPreference
from platecoach_ml.train_restrain import (read_validation_only,metrics,errors,interval,comparison,
    predict,artifact,content_for,validate_layout)


def test_locked_test_rows_are_not_decoded(tmp_path):
    p=tmp_path/'rows.jsonl'
    valid=dict(user='u',item='i',event='e',rating=0,time=None,partition='train')
    # Deliberately invalid JSON proves the test payload is not decoded.
    p.write_text(json.dumps(valid)+'\n'+ '{"partition":"test_food", "rating": THIS_MUST_NOT_BE_READ}\n')
    rows,n=read_validation_only(p)
    assert rows==[valid] and n==1
    p.write_text(json.dumps({**valid,'BMI':22}))
    with pytest.raises(ValueError,match='unexpected'):read_validation_only(p)


def test_macro_metrics_and_paired_cluster_uncertainty():
    rows=[dict(user='u',item='a',event='1',rating=10),dict(user='u',item='b',event='2',rating=10),
          dict(user='v',item='c',event='3',rating=10)]
    rs=errors(rows,[10,10,0]);m=metrics(rs)
    assert m['mae']==5 and m['micro_mae']==pytest.approx(10/3)
    ci=interval({'u':1.,'v':1.},{'u':'same','v':'same'},samples=50)
    assert ci['clusters']==1 and ci['lower']==ci['upper']==1
    c=comparison(errors(rows,[0,0,0]),errors(rows,[1,1,1]),{'u':'b1','v':'b2'},{'a':'fa','b':'fb','c':'fc'},50)
    assert c['mae_gain']==1 and c['exposure_block']['lower']==1
    assert c==comparison(errors(rows,[0,0,0]),errors(rows,[1,1,1]),{'u':'b1','v':'b2'},{'a':'fa','b':'fb','c':'fc'},50)
    with pytest.raises(ValueError):comparison(rs,rs[:1],{}, {},10)


def test_saved_models_match_runtime_predictions_and_unknown_inputs():
    meta=dict(origin='synthetic_test_fixture',rating_scale=[0,100],policy={'split_kind':'participant_food_group'})
    rows=[dict(user='u',item='a',rating=100),dict(user='u',item='b',rating=0)]
    full={'a':dict(name_tokens=['apple'],category='fruit'),'b':dict(name_tokens=['cake'],category='bakery')}
    names=content_for(full,'name_only')
    model=ContentRidge().fit(rows,content=names,meta=meta)
    saved=json.loads(json.dumps(artifact(model,'content','name_only')))
    assert predict(saved,full['a'])==pytest.approx(model.score('u','a'))
    assert predict(saved,dict(name_tokens=['unknown'],category='fruit'))==model.mean
    assert not any(t.startswith('category:') for t in model.vocabulary)
    mean=MeanPreference(True).fit(rows,content=full,meta=meta)
    bias=RatingBias().fit(rows,meta=meta)
    for m,kind in [(mean,'mean'),(bias,'bias')]:
        saved=artifact(m,kind)
        assert predict(saved,full['a'],'u','a')==pytest.approx(m.score('u','a'))
        assert math.isfinite(predict(saved,{},'unknown','unknown'))
