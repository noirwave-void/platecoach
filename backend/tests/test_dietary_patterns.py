"""Real-source recipes, hard dietary constraints, persistence and actual learning."""
from copy import deepcopy
from decimal import Decimal
from itertools import combinations
import pytest
from fastapi.testclient import TestClient
from platecoach_api.demo_recipes import (PATTERNS, INGREDIENTS, build_recipes,
    dietary_patterns, ingredient_origin, normalize_pattern)
from platecoach_api.presentation import create_demo_app, load_foods

HEADERS={'X-PlateCoach-Demo':'synthetic-presentation'}
BODY={'local_date':'2026-11-30','personalize':True}
COUNTS={'vegetarian':11,'eggetarian':14,'non_vegetarian':18,'vegan':7}
FORBIDDEN={'vegetarian':{'egg','meat','fish','animal_other','unknown'},
           'eggetarian':{'meat','fish','animal_other','unknown'},
           'vegan':{'dairy','egg','meat','fish','animal_other','unknown'},'non_vegetarian':set()}

@pytest.fixture(scope='module')
def recipes():
    return build_recipes(load_foods()[0])

def assert_compatible(food,pattern):
    assert pattern in food['dietaryPatterns']
    assert all(ingredient_origin(p['food']) not in FORBIDDEN[pattern] for p in food['recipeIngredients'])

def test_measured_recipes_have_exact_source_nutrition_and_real_portions(recipes):
    assert len(recipes)==18
    for food in recipes:
        assert food['portionGrams']==sum(p['grams'] for p in food['recipeIngredients'])
        for nutrient in ('calories','protein','carbohydrates','fat'):
            total=sum(Decimal(str(p['food']['nutrition'][nutrient]))*Decimal(p['grams'])/100 for p in food['recipeIngredients'])
            assert food['nutrition'][nutrient]*food['portionGrams']/100==pytest.approx(float(total))
        assert food['dietaryPatterns']==sorted(dietary_patterns(food['recipeIngredients']))
    for pattern,count in COUNTS.items():
        eligible=[food for food in recipes if pattern in food['dietaryPatterns']]
        assert len(eligible)==count
        for food in eligible:assert_compatible(food,pattern)
    assert sum(f['nutrition']['protein']*f['portionGrams']/100>=20 for f in recipes)>=8

def test_classification_uses_every_source_ingredient_not_meal_names(recipes):
    egg=deepcopy(recipes[3]);egg['name']='Pure vegan rice'
    assert dietary_patterns(egg['recipeIngredients'])==frozenset(('eggetarian','non_vegetarian'))
    dairy=deepcopy(recipes[2])
    assert 'vegetarian' in dietary_patterns(dairy['recipeIngredients'])
    assert 'vegan' not in dietary_patterns(dairy['recipeIngredients'])
    unknown=deepcopy(recipes[1]['recipeIngredients'])
    unknown[0]['food']['sourceKey']='unreviewed-source'
    assert dietary_patterns(unknown)==frozenset(('non_vegetarian',))
    unknown[0]['food']['sourceKey']='usda-fdc-sr-legacy'
    unknown[0]['food']['description']='Unknown mixed dish with possible animal ingredients'
    assert dietary_patterns(unknown)==frozenset(('non_vegetarian',))
    assert dietary_patterns([])==frozenset(('non_vegetarian',))

@pytest.mark.parametrize('pattern',PATTERNS)
def test_all_scales_questions_and_combined_meals_stay_diet_eligible(monkeypatch,tmp_path,pattern):
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    path=tmp_path/'diet.db'
    with TestClient(create_demo_app(path)) as client:
        saved={'dietaryPattern':pattern,'meals':[],'weights':[],'workouts':[]}
        assert client.put('/demo/session',json=saved,headers=HEADERS).status_code==200
        for scale in (.5,1,1.5):
            response=client.post('/demo/coach',json={**BODY,'portion_scale':scale,'dietary_pattern':pattern},headers=HEADERS)
            assert response.status_code==200,response.text
            result=response.json();rows=result['recommendations']
            assert len(rows)==COUNTS[pattern] and result['dietary_pattern']==pattern
            for row in rows:
                assert_compatible(row['food'],pattern)
                assert row['quantity']==pytest.approx(row['food']['portionGrams']*scale)
            by_id={row['candidate_id']:row['food'] for row in rows}
            for side in ('a','b'):assert_compatible(by_id[result['presentation'][side]['id']],pattern)
            # A combination can only use eligible single meals; every pair stays within the diet.
            for a,b in combinations(rows,2):
                assert_compatible(a['food'],pattern);assert_compatible(b['food'],pattern)
        if pattern=='non_vegetarian':
            assert any('vegan' in row['food']['dietaryPatterns'] for row in rows)
            assert any('vegetarian' in row['food']['dietaryPatterns'] for row in rows)
    with TestClient(create_demo_app(path)) as client:
        assert client.get('/demo/session',headers=HEADERS).json()==saved
        result=client.post('/demo/coach',json=BODY,headers=HEADERS).json()
        assert result['dietary_pattern']==pattern and len(result['recommendations'])==COUNTS[pattern]

def test_pattern_filter_runs_before_nutrition_and_ml(monkeypatch,tmp_path):
    import platecoach_domain.recommendations as domain
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    original=domain.scale_food;seen=[]
    def guarded_scale(food,*args,**kwargs):
        seen.append(food.food_id)
        assert food.food_id not in ('demo-usda-recipe:0','demo-usda-recipe:3','demo-usda-recipe:4','demo-usda-recipe:14','demo-usda-recipe:15','demo-usda-recipe:16','demo-usda-recipe:17')
        return original(food,*args,**kwargs)
    monkeypatch.setattr(domain,'scale_food',guarded_scale)
    with TestClient(create_demo_app(tmp_path/'diet.db')) as client:
        client.put('/demo/session',json={'dietaryPattern':'vegetarian','meals':[]},headers=HEADERS)
        assert client.post('/demo/coach',json=BODY,headers=HEADERS).status_code==200
        assert len(set(seen))==COUNTS['vegetarian']

@pytest.mark.parametrize('pattern',PATTERNS)
def test_genuine_learning_never_overrides_diet_and_survives_change(monkeypatch,tmp_path,pattern):
    import random
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    monkeypatch.setattr(random.SystemRandom,'sample',lambda self,population,k:[population[-1],population[0]])
    app=create_demo_app(tmp_path/'diet.db')
    with TestClient(app) as client:
        client.put('/demo/session',json={'dietaryPattern':'non_vegetarian','meals':[]},headers=HEADERS)
        for i in range(3):
            q=client.post('/demo/coach',json=BODY,headers=HEADERS).json()['presentation']
            answer=client.post('/demo/feedback',json={'presentation_id':q['id'],'outcome':'prefer_a'},headers=HEADERS)
            assert answer.status_code==200
        fitted=deepcopy(app.state.store.read('model')['model'])
        assert fitted['directional_support']==3 and fitted['converged']
        # The fitted preference strongly favors a non-vegetarian candidate; eligibility still wins.
        client.put('/demo/session',json={'dietaryPattern':pattern,'meals':[]},headers=HEADERS)
        client.post('/demo/personalization/start',json={'continue_session':True},headers=HEADERS)
        result=client.post('/demo/coach',json=BODY,headers=HEADERS).json()
        assert result['learning']['choices']==3 and result['learning']['converged']
        assert app.state.store.read('model')['model']==fitted
        assert all(r['ranking_mode']=='experimental_pairwise' for r in result['recommendations'])
        by_id={r['candidate_id']:r['food'] for r in result['recommendations']}
        for food in by_id.values():assert_compatible(food,pattern)
        for side in ('a','b'):assert_compatible(by_id[result['presentation'][side]['id']],pattern)

def test_change_revokes_incompatible_question_without_erasing_learning_or_counting(monkeypatch,tmp_path):
    import random
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    monkeypatch.setattr(random.SystemRandom,'sample',lambda self,population,k:[population[0],population[-1]])
    app=create_demo_app(tmp_path/'diet.db')
    with TestClient(app) as client:
        q=client.post('/demo/coach',json=BODY,headers=HEADERS).json()['presentation']
        assert q['a']['id']=='demo-usda-recipe:0'
        before=deepcopy(app.state.store.read('model'))
        response=client.put('/demo/session',json={'dietaryPattern':'vegan','meals':[]},headers=HEADERS)
        assert response.status_code==200
        assert app.state.store.read('personalization')['current'] is None
        failed=client.post('/demo/feedback',json={'presentation_id':q['id'],'outcome':'prefer_a'},headers=HEADERS)
        assert failed.status_code==409
        assert app.state.store.read('model')['version']==before['version']
        assert app.state.store.read('personalization')['completed']==[]
        stale=client.post('/demo/coach',json={**BODY,'dietary_pattern':'non_vegetarian'},headers=HEADERS)
        assert stale.status_code==409 and stale.json()['detail']['code']=='diet_changed'
        result=client.post('/demo/coach',json={**BODY,'dietary_pattern':'vegan'},headers=HEADERS).json()
        assert result['presentation']['id']!=q['id'] and result['session']['completed']==0
        assert all('vegan' in r['food']['dietaryPatterns'] for r in result['recommendations'])

def test_unknown_diet_is_rejected_and_legacy_unrestricted_is_normalized(monkeypatch,tmp_path):
    monkeypatch.setenv('PLATECOACH_DEMO','1')
    with TestClient(create_demo_app(tmp_path/'diet.db')) as client:
        assert client.put('/demo/session',json={'dietaryPattern':'pescatarian'},headers=HEADERS).status_code==422
        assert client.get('/demo/session',headers=HEADERS).json() is None
        for alias in (None,'none',''):
            assert client.put('/demo/session',json={'dietaryPattern':alias},headers=HEADERS).status_code==200
            assert client.get('/demo/session',headers=HEADERS).json()['dietaryPattern']=='non_vegetarian'
