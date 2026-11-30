import gzip
import json
from pathlib import Path
import sqlite3
import tempfile

import pytest

from platecoach_ml.core import (Popularity, RatingBias, ContentPreference, Hybrid,
    authorize, rating_metrics, ranking_metrics, candidates_at, evaluate_queries, audit_slates)
from platecoach_ml.prepare import prepare, digest, split_time, DEFAULT_POLICY, recipe_quality
from platecoach_ml.experiment import run
from platecoach_ml.core import paired_bootstrap, policy_hash

FIXTURE = {'origin':'synthetic_test_fixture'}


def rows():
    return [dict(user='u',item='a',rating=5),dict(user='u',item='b',rating=1),
            dict(user='v',item='a',rating=4)]


def test_real_training_gate_all_entry_points():
    for cls in [Popularity, RatingBias]:
        with pytest.raises(ValueError): cls().fit(rows(),meta={'origin':'external','source_sha256':'x'})
    for origin in ['first_party','unknown']:
        with pytest.raises(ValueError): authorize({'origin':origin})
    with pytest.raises(ValueError):
        ContentPreference().fit(rows(),content={},mode='snapshot_limited',meta={'origin':'external'})
    with pytest.raises(ValueError): authorize({'origin':'external','source_sha256':'x'},
        {'source_sha256':'wrong','rights_status':'approved','protocol_status':'approved'})
    approved=dict(source_sha256='x',rights_status='approved',protocol_status='approved',
                  rights_evidence_id='fixture',protocol_id='fixture',permitted_uses=['training','evaluation'],
                  policy_sha256=policy_hash({'policy':DEFAULT_POLICY}))
    with pytest.raises(ValueError,match='held-out'):
        Popularity().fit([dict(user='u',item='a',rating=5,time='2020-01-01T00:00:00Z')],
            meta=dict(origin='external',source_sha256='x',policy=DEFAULT_POLICY),approval=approved)


def test_baseline_cold_start_and_no_unrated_negatives():
    p=Popularity().fit(rows(),meta=FIXTURE)
    assert p.score('new','a')==2 and p.score('new','b')==0
    bias=RatingBias().fit(rows(),meta=FIXTURE)
    assert bias.score('u','a')>bias.score('u','b')
    assert bias.score('new','unseen')==pytest.approx(10/3)
    content={'a':{'ingredients':['rice']},'b':{'ingredients':['milk']},
             'c':{'ingredients':['rice','future-only']}}
    c=ContentPreference().fit(rows(),content=content,mode='snapshot_limited',meta=FIXTURE)
    assert c.score('u','c')>c.score('u','b')
    assert 'ingredient:future-only' not in c.vocabulary
    assert c.score('new','c')==0
    assert c.score_with_preferences('new','c',['rice']) > c.score_with_preferences('new','b',['rice'])
    assert c.score('new','c')==0  # inference did not fit a new profile
    assert 0 <= Hybrid(bias,c).score('u','c') <= 1
    with pytest.raises(ValueError): ContentPreference().fit(rows(),content=content,mode='strict',meta=FIXTURE)


def test_metric_math_and_empty_cohorts():
    assert paired_bootstrap({'u':1},{'u':0},samples=20)['lower']==1
    assert paired_bootstrap({}, {})['mean'] is None
    with pytest.raises(ValueError): paired_bootstrap({'u':1},{})
    assert rating_metrics([5,1],[4,3])=={'n':2,'mae':1.5,'rmse':pytest.approx((2.5)**.5)}
    assert rating_metrics([],[])['mae'] is None
    assert ranking_metrics(['a','b'],{'a'},{'a','b'})['ndcg']==1
    assert ranking_metrics(['b','a'],{'a'},{'a','b'})['ndcg']==pytest.approx(1/__import__('math').log2(3))
    assert ranking_metrics(['a'],{'a','b'},{'a','b'})['recall']==.5
    assert ranking_metrics([],{'orphan'},[])['recall'] is None
    with pytest.raises(ValueError): ranking_metrics(['a','a'],{'a'},{'a'})
    with pytest.raises(ValueError): rating_metrics([1],[float('nan')])


def test_query_future_items_cohorts_indian_safety():
    rec={i:dict(published='2000-01-01T00:00:00Z',food_valid=True,indian=i=='a') for i in ['a','b']}
    rec['future']=dict(published='2030-01-01T00:00:00Z',food_valid=True)
    assert candidates_at(rec,'2001-01-01T00:00:00Z',seen=['b'])==['a']
    model=Popularity().fit(rows(),meta=FIXTURE)
    result=evaluate_queries(model,[dict(user='new',time='2001-01-01T00:00:00Z',positives=['a'],cohort='new_user')],rec)
    assert result['cohorts']['indian']['recall']==1
    assert result['cohorts']['new_user']['evaluable']==1
    assert result['catalogue_coverage']==1
    assert audit_slates([(['a'],{'excluded_allergens':['milk']})],rec)['violations']==1
    assert audit_slates([(['a'],{'remaining':{'calories':500}})],rec)['violations']==1
    rec['a'].update(basis_verified=True,nutrients={'calories':600})
    assert audit_slates([(['a'],{'remaining':{'calories':500}})],rec)['violations']==1


def test_split_boundaries_and_recipe_quarantine():
    assert split_time(DEFAULT_POLICY['validation'],DEFAULT_POLICY)=='validation'
    assert split_time(DEFAULT_POLICY['test'],DEFAULT_POLICY)=='test'
    with pytest.raises(ValueError): split_time('2010-01-01',DEFAULT_POLICY)
    r=dict(category='Household Cleaner',published='2000-01-01T00:00:00Z',
           nutrients_reported=dict(Calories=20000,ProteinContent=0,CarbohydrateContent=0,FatContent=0))
    reasons, flags=recipe_quality(r,DEFAULT_POLICY)
    assert 'nonfood_category' in reasons and 'extreme_reported_serving' in reasons
    assert 'missing_serving_count' in flags


def test_preparation_end_to_end_no_future_pruning():
    root=Path(__file__).resolve().parents[2]/'data'
    root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        base=Path(tmp); audit=base/'audit';audit.mkdir()
        (audit/'pseudonym.key').write_bytes(b'f'*32)
        db=sqlite3.connect(audit/'audit.sqlite')
        db.execute('CREATE TABLE events(review_key,recipe,user_key,rating,submitted,modified,available)')
        events=[('e1','1','u',5,'2010-01-01T00:00:00+00:00'),
                ('e2','1','u',1,'2015-01-01T00:00:00+00:00'), # repeated pair
                ('e3','2','u',4,DEFAULT_POLICY['validation']), # existing user/new item
                ('e4','1','new',5,DEFAULT_POLICY['test']),
                ('zero','1','z',0,DEFAULT_POLICY['test']),
                ('orphan','99','z',5,DEFAULT_POLICY['test']),
                ('bad','1','z',5,'1990-01-01T00:00:00+00:00'),
                ('conflict','1','c',1,DEFAULT_POLICY['test']),
                ('conflict','1','c',5,DEFAULT_POLICY['test'])]
        db.executemany('INSERT INTO events VALUES (?,?,?,?,?,?,?)',[(e,i,u,r,t,t,t) for e,i,u,r,t in events])
        db.commit();db.close()
        with gzip.open(audit/'recipe_features.jsonl.gz','wt') as f:
            for i,cat in [('1','Food'),('2','Household Cleaner')]:
                f.write(json.dumps(dict(recipe_id='foodcom:'+i,published='2000-01-01T00:00:00+00:00',category=cat,
                    ingredients=['rice'],ingredient_quantities=['1'],reported_servings=1,
                    nutrients_reported=dict(Calories=100,ProteinContent=1,CarbohydrateContent=20,FatContent=2)))+'\n')
        stats={'archive':{'sha256':'fixture'},'generated_artifacts':{n:{'sha256':digest(audit/n)} for n in ['audit.sqlite','recipe_features.jsonl.gz']}}
        (audit/'statistics.json').write_text(json.dumps(stats))
        m=prepare(audit,base/'prepared')
        repeated=prepare(audit,base/'repeat')
        assert m['artifacts']==repeated['artifacts']
        train=[json.loads(l) for l in (base/'prepared/train.jsonl').read_text().splitlines()]
        val=[json.loads(l) for l in (base/'prepared/validation.jsonl').read_text().splitlines()]
        assert len(train)==1 and val[0]['cohort']=='known_user_unseen_item'
        assert (base/'prepared/validation-snapshot.jsonl').read_text()==''
        assert m['counts']['repeated_user_recipe']==1 and m['counts']['conflicting_event_keys']==1
        assert m['fit_allowed'] is False
        with pytest.raises(ValueError): run(base/'prepared')
        path=base/'prepared/manifest.json'
        fixture_meta=json.loads(path.read_text());fixture_meta['origin']='synthetic_test_fixture'
        path.write_text(json.dumps(fixture_meta))
        strict=run(base/'prepared')
        limited=run(base/'prepared',mode='snapshot_limited')
        assert set(strict['methods'])=={'popularity','rating_bias'}
        assert set(limited['methods'])=={'popularity','rating_bias','content','hybrid'}
        assert strict['methods']['rating_bias']['rating']['n']==1
        with pytest.raises(ValueError,match='locked test'): run(base/'prepared',partition='test')
        path.write_text(json.dumps(fixture_meta))
        (base/'prepared/train.jsonl').write_text('tampered')
        with pytest.raises(ValueError,match='drift'): run(base/'prepared')
        with pytest.raises(ValueError): prepare(audit,base/'prepared')
