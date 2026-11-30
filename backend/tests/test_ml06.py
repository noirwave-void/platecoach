import importlib.util
from pathlib import Path
import json

import pytest

from platecoach_ml.alternatives import normalized,group_split,tokens,fold,transfer,audit_candidate,calibration_queries
from platecoach_ml.content_regression import ContentRidge,MeanPreference
from platecoach_ml.core import Popularity,RatingBias,ContentPreference,Hybrid,policy_hash


def test_resumable_downloader_preserves_verified_and_corrupt_files(tmp_path):
    spec=importlib.util.spec_from_file_location('acquire',Path(__file__).resolve().parents[2]/'scripts/acquire_ml06.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    p=tmp_path/'keep.csv';p.write_bytes(b'abc')
    listing={'data':[{'attributes':{'kind':'file','size':3,'extra':{'hashes':{'sha256':mod.digest(p)}}},'links':{'download':'https://example.test/file'}}]}
    (tmp_path/'x_listing.json').write_text(json.dumps(listing))
    mod.fetch('keep.csv','https://example.test/file',tmp_path)
    p.write_bytes(b'changed')
    with pytest.raises(ValueError,match='preserved'):mod.fetch('keep.csv','https://example.test/file',tmp_path)
    assert p.read_bytes()==b'changed'


def test_allowlists_scales_zero_and_no_manufactured_time():
    raw=dict(ProlificID='private',FoodID='food',Taste='0',Food='Apple',SubCategory='Fruits',
             BMI='secret',EatingDisorder='secret',Age='secret',Healthiness='99')
    row,reason=normalized('restrain',raw,b'x'*32)
    assert reason is None and row['rating']==0 and row['time'] is None
    assert not {'BMI','EatingDisorder','Age','Healthiness'}&row.keys()
    assert row['user']!='private' and row['item']!='food'
    assert row==normalized('restrain',raw,b'x'*32)[0]
    raw['Taste']='101';assert normalized('restrain',raw,b'x'*32)[0] is None
    raw['Taste']='NaN';assert normalized('restrain',raw,b'x'*32)[0] is None
    assert normalized('japanese',dict(sub_ID='u',img='i',res_L='8'),b'x'*32)[0]['rating']==8


def test_group_splits_are_disjoint_and_ignore_ratings():
    foods=[next(f'f{i}' for i in range(10000) if fold(f'f{i}')==p) for p in ['train','validation','test']]
    rows=[{'user':f'u{u}','item':i,'rating':1} for u in range(100) for i in foods]
    parts={}
    for row in rows:
        p=group_split(row,row['item']);parts.setdefault(p,[]).append(row)
        assert p==group_split({**row,'rating':100},row['item'])
    train_u={r['user'] for r in parts['train']};train_i={r['item'] for r in parts['train']}
    for p in ['validation_user','test_user','validation_both','test_both']:
        assert not train_u&{r['user'] for r in parts[p]}
    for p in ['validation_food','test_food','validation_both','test_both']:
        assert not train_i&{r['item'] for r in parts[p]}
    assert fold('same food')==fold('same food')


def test_shared_representation_does_not_promote_identity_or_nutrition():
    features={'a':{'name':'Apple','name_tokens':tokens('Apple')},'b':{'name':'unknown','name_tokens':tokens('unknown')}}
    counts,evidence=transfer(features,['Apple'])
    assert counts['confirmed_identity_mappings']==0
    assert counts['ambiguous_identity_candidates']==1 and counts['unmapped_identity']==1
    assert counts['shared_name_token_representation']==1


def test_raw_100_point_models_and_future_group_fit_block():
    meta={'origin':'synthetic_test_fixture','rating_scale':[0,100],
          'policy':{'split_kind':'participant_food_group','positive_threshold':75}}
    rows=[dict(user='u',item='a',rating=100),dict(user='u',item='b',rating=0),dict(user='v',item='a',rating=90)]
    content={'a':dict(name_tokens=['apple'],category='fruit'),
             'b':dict(name_tokens=['cake'],category='bakery'),
             'c':dict(name_tokens=['apple','futuretoken'],category='fruit')}
    pop=Popularity().fit(rows,meta=meta);assert pop.score('new','a')==2
    bias=RatingBias().fit(rows,meta=meta);assert bias.score('new','new')>5
    cosine=ContentPreference().fit(rows,content=content,mode='cross_sectional',meta=meta)
    assert 'name:futuretoken' not in cosine.vocabulary
    assert cosine.score_with_named_preferences('new','c',['apple'])>cosine.score_with_named_preferences('new','b',['apple'])
    mean=MeanPreference().fit(rows,content=content,meta=meta)
    category=MeanPreference(by_category=True).fit(rows,content=content,meta=meta)
    assert mean.score('new','c')==pytest.approx(190/3)
    assert category.score('new','c')>category.score('new','b')
    assert 0<=Hybrid(bias,cosine).score('u','c')<=1
    ridge=ContentRidge().fit(rows,content=content,meta=meta)
    assert ridge.score('new','c')>ridge.score('new','b')
    original=dict(ridge.weights)
    assert ridge.score_with_feedback('c',[dict(item='a',rating=100)])>=ridge.score('new','c')
    assert ridge.weights==original
    with pytest.raises(ValueError,match='leaked'):ridge.score_with_feedback('a',[dict(item='a',rating=100)])
    real={**meta,'origin':'external','source_sha256':'fixture'}
    approval=dict(source_sha256='fixture',rights_status='approved',protocol_status='approved',
                  rights_evidence_id='fixture',protocol_id='fixture',permitted_uses=['training','evaluation'],
                  policy_sha256=policy_hash(real),approved_modes=['cross_sectional'])
    with pytest.raises(ValueError,match='held-out group'):
        ridge.fit([{**rows[0],'partition':'test_food'}],content=content,meta=real,approval=approval)
    with pytest.raises(ValueError,match='approvals'):
        ridge.fit([{**rows[0],'partition':'train'}],content=content,meta=real)


def test_candidate_adapter_deduplication_and_reproducibility(tmp_path):
    import csv
    fields=['ProlificID','FoodID','Taste','Food','SubCategory']
    with (tmp_path/'restrain_primary.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        writer.writerows([dict(ProlificID='u',FoodID='a',Taste='0',Food='Apple',SubCategory='Fruits')]*2+
                         [dict(ProlificID='u',FoodID='b',Taste='100',Food='Cake',SubCategory='Bakery')])
    a=audit_candidate(tmp_path,'restrain',b'x'*32);b=audit_candidate(tmp_path,'restrain',b'x'*32)
    assert a==b and a[0]['counts']['accepted_pairs']==2
    assert a[0]['counts']['exact_duplicate_excess']==1


def test_calibration_support_uses_observed_disjoint_items_not_ratings():
    rows=[dict(user='u',event=f'e{i}',item=f'f{i}',rating=i,partition='test_user') for i in range(8)]
    a,excluded=calibration_queries(rows)
    b,_=calibration_queries([{**r,'rating':100-r['rating']} for r in rows])
    assert excluded==0 and len(a[0]['support'])==3 and len(a[0]['queries'])==5
    assert {r['item'] for r in a[0]['support']}=={r['item'] for r in b[0]['support']}
    assert not {r['item'] for r in a[0]['support']}&{r['item'] for r in a[0]['queries']}
    assert calibration_queries(rows[:4])[1]==1
