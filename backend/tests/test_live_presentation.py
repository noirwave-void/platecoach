"""Explicit owner-authorized live prototype test. No admin credentials or DB writes.

Passwords/tokens exist only in process memory. Optional browser handoff encrypts a
fixture password to a caller-owned ephemeral RSA public key; never writes plaintext.
"""
import base64
import json
import os
from pathlib import Path
import secrets
from uuid import uuid4
import pytest
import requests

@pytest.mark.skipif(os.getenv('PLATECOACH_LIVE_SPRINT')!='1',reason='Explicit live Auth-account creation opt-in required')
def test_live_auth_and_temporary_account_workflows():
    root=Path(__file__).resolve().parents[2]
    auth='https://ublmaovyouwryajqrnwx.supabase.co/auth/v1'
    api='https://platecoach-api.onrender.com'
    public=next(line.partition('=')[2].strip().strip('"\'') for line in (root/'frontend/.env.local').read_text(encoding='utf-8-sig').splitlines() if line.startswith('VITE_SUPABASE_PUBLISHABLE_KEY='))
    if not public.startswith('sb_publishable_'):raise AssertionError('Expected public Auth configuration')
    stage='health';checks=[]
    def call(method,url,*,headers=None,body=None,status=200):
        response=requests.request(method,url,headers=headers,json=body,timeout=(10,90),allow_redirects=False)
        if response.status_code!=status:raise AssertionError(f'HTTP {response.status_code} at {stage}')
        return response.json() if response.content else {}
    def headers(token):return {'X-PlateCoach-Demo':'personal-temporary','Authorization':'Bearer '+token}
    def empty():return {'profile':{'name':'','age':'','sex':'','heightCm':'','weightKg':''},'activityId':'','goalId':'','targets':None,'profileComplete':False,'dietaryPattern':'non_vegetarian','meals':[],'customFoods':[],'weights':[],'workouts':[],'coachFeedback':{}}
    try:
        health=call('GET',api+'/health/live')
        if health.get('account_auth')!='supabase-verified':raise AssertionError('Updated backend is not live')
        fixtures=[]
        for name in ('a','b'):
            stage='fresh signup '+name
            email='pc-sprint-'+uuid4().hex+'@example.com';password=secrets.token_urlsafe(32)
            result=call('POST',auth+'/signup',headers={'apikey':public},body={'email':email,'password':password,'data':{'platecoach_test_fixture':'owner-authorized-stability-sprint'}})
            if not result.get('access_token'):raise AssertionError('Signup needs owner email confirmation; no bypass attempted')
            fixtures.append({'email':email,'password':password,'token':result['access_token'],'refresh':result['refresh_token']})
        a,b=fixtures;checks.append('two fresh Supabase Auth accounts')
        stage='initial isolation'
        for account in fixtures:
            if call('GET',api+'/demo/session',headers=headers(account['token'])) is not None:raise AssertionError('Fresh account contains unexpected records')
        stage='real catalogue'
        catalogue=call('GET',api+'/demo/catalogue',headers=headers(a['token']))
        if (catalogue['total'],catalogue['complete'])!=(13648,13588):raise AssertionError('Catalogue counts differ')
        food=next(f for f in catalogue['foods'] if f['sourceFoodId']=='173944')
        state=empty();state.update(profile={'name':'Stability Test A','age':'28','sex':'female','heightCm':'168','weightKg':'68'},activityId='moderately-active',goalId='maintenance',profileComplete=True)
        stage='dietary recommendations'
        for pattern,expected in [('vegan',7),('vegetarian',11),('eggetarian',14),('non_vegetarian',18)]:
            state['dietaryPattern']=pattern;call('PUT',api+'/demo/session',headers=headers(a['token']),body=state)
            result=call('POST',api+'/demo/coach',headers=headers(a['token']),body={'local_date':'2026-11-30','personalize':True,'dietary_pattern':pattern})
            if len(result['recommendations'])!=expected or result['mode']!='disabled' or result['presentation'] is not None:raise AssertionError('Dietary eligibility or personal collection invariant failed')
        checks.append('all four dietary patterns; genuine-account ML collection disabled')
        stage='meal weight workout and snapshot persistence'
        item={**food,'foodId':food['id'],'quantity':118}
        state.update(targets={'calorieTarget':2215,'proteinG':166,'carbohydrateG':221,'fatG':74},meals=[{'id':'sprint-meal','name':'Breakfast','title':'Stability test banana','localDate':'2026-11-30','createdAt':'2026-11-30T08:00:00','items':[item]}],weights=[{'id':'sprint-weight','date':'2026-11-30','weightKg':68}],workouts=[{'id':'sprint-workout','name':'Stability test workout','date':'2026-11-30','durationMinutes':20,'rpe':4,'exercises':[{'id':'sprint-exercise','name':'Test squat','sets':[{'reps':10,'weightKg':5}]}]}])
        call('PUT',api+'/demo/session',headers=headers(a['token']),body=state)
        if call('GET',api+'/demo/session',headers=headers(a['token']))!=state:raise AssertionError('Snapshot differs')
        if call('GET',api+'/demo/session',headers=headers(b['token'])) is not None:raise AssertionError('Account isolation failed')
        call('GET',api+'/demo/session',headers={**headers(b['token']),'X-PlateCoach-Session':secrets.token_urlsafe(32)})
        stage='nutrition limits'
        result=call('POST',api+'/demo/coach',headers=headers(a['token']),body={'local_date':'2026-11-30','dietary_pattern':'non_vegetarian','portion_scale':.5})
        for row in result['recommendations']:
            for nutrient,target,source in [('calories_kcal','calorieTarget','calories')]:
                if row['nutrients'][nutrient]>state['targets'][target]-1.18*food['nutrition'][source]+.001:raise AssertionError('Recommendation exceeds remaining target')
        checks.append('real food snapshot, weight/workout persistence, portions and remaining targets')
        stage='token refresh'
        refreshed=call('POST',auth+'/token?grant_type=refresh_token',headers={'apikey':public},body={'refresh_token':a['refresh']})
        a['token']=refreshed['access_token'];a['refresh']=refreshed['refresh_token']
        if call('GET',api+'/demo/session',headers=headers(a['token']))!=state:raise AssertionError('Refreshed session lost records')
        stage='returning password login'
        returned=call('POST',auth+'/token?grant_type=password',headers={'apikey':public},body={'email':a['email'],'password':a['password']})
        if call('GET',api+'/demo/session',headers=headers(returned['access_token']))!=state:raise AssertionError('Returning login changed account storage')
        stage='invalid credentials'
        wrong=call('POST',auth+'/token?grant_type=password',headers={'apikey':public},body={'email':a['email'],'password':secrets.token_urlsafe(32)},status=400)
        if wrong.get('error_code')!='invalid_credentials':raise AssertionError('Unexpected invalid-credential contract')
        stage='forged bearer'
        call('GET',api+'/demo/session',headers=headers('forged'),status=401)
        stage='forbidden preference collection'
        call('POST',api+'/demo/feedback',headers=headers(a['token']),body={},status=403)
        checks.append('refresh, returning login, invalid password, forged token, cross-account isolation')
        stage='authorized fixture data cleanup'
        for account in fixtures:call('PUT',api+'/demo/session',headers=headers(account['token']),body=empty())
        checks.append('only the two marked fixture sessions cleared; Auth accounts retained for browser tests')
        key_path=os.getenv('PLATECOACH_TEST_PUBLIC_KEY')
        if key_path:
            from cryptography.hazmat.primitives import hashes,serialization
            from cryptography.hazmat.primitives.asymmetric import padding
            key=serialization.load_pem_public_key(Path(key_path).read_bytes())
            handoff=[{'email':account['email'],'encrypted_password':base64.b64encode(key.encrypt(account['password'].encode(),padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),algorithm=hashes.SHA256(),label=None))).decode()} for account in fixtures]
            (root/'data/presentation/live-test-handoff.json').write_text(json.dumps(handoff),encoding='utf8')
        print(json.dumps({'live_checks':checks,'accounts_created':2,'credentials_logged':False}))
    except Exception:
        raise AssertionError('Live verification failed during '+stage+'; credential/server contents suppressed') from None

@pytest.mark.skipif(os.getenv('PLATECOACH_LIVE_SPRINT')!='1',reason='Explicit live synthetic-session opt-in required')
def test_live_synthetic_learning_idempotency_and_cors():
    api='https://platecoach-api.onrender.com'
    headers={'X-PlateCoach-Demo':'synthetic-presentation','X-PlateCoach-Session':secrets.token_urlsafe(32)}
    other={**headers,'X-PlateCoach-Session':secrets.token_urlsafe(32)}
    def call(method,path,body=None,scope=headers):
        response=requests.request(method,api+path,headers=scope,json=body,timeout=(10,90))
        if response.status_code!=200:raise AssertionError(f'Live synthetic endpoint returned HTTP {response.status_code}')
        return response.json()
    for origin in ('https://platecoach.vercel.app',):
        response=requests.options(api+'/demo/session',headers={'Origin':origin,'Access-Control-Request-Method':'PUT','Access-Control-Request-Headers':'authorization,content-type,x-platecoach-demo'},timeout=30)
        if response.status_code!=200 or response.headers.get('access-control-allow-origin')!=origin:raise AssertionError('Live canonical CORS failed')
    alias=requests.get('https://platecoach-43c2.vercel.app/?journey=welcome',allow_redirects=False,timeout=30)
    if alias.status_code not in (307,308) or not alias.headers.get('location','').startswith('https://platecoach.vercel.app/'):raise AssertionError('Vercel alias does not redirect to the verified canonical project')
    denied=requests.options(api+'/demo/session',headers={'Origin':'https://untrusted.example','Access-Control-Request-Method':'PUT'},timeout=30)
    if denied.status_code!=400 or 'access-control-allow-origin' in denied.headers:raise AssertionError('Unexpected cross-origin access')
    call('PUT','/demo/session',{'profile':{'name':'Synthetic stability API fixture'},'dietaryPattern':'vegan','meals':[]})
    body={'local_date':'2026-11-30','personalize':True,'dietary_pattern':'vegan'}
    before=call('POST','/demo/coach',body)
    initial=[r['candidate_id'] for r in before['recommendations']]
    for index in range(3):
        result=call('POST','/demo/coach',body)
        pair=result['presentation']
        if not pair:raise AssertionError('Eligible question missing')
        a=initial.index(pair['a'].get('candidate_id',pair['a'].get('id')));b=initial.index(pair['b'].get('candidate_id',pair['b'].get('id')))
        answer={'presentation_id':pair['id'],'outcome':'prefer_a' if a>b else 'prefer_b'}
        ack=call('POST','/demo/feedback',answer)
        duplicate=call('POST','/demo/feedback',answer)
        if ack['session']['completed']!=index+1 or not duplicate['duplicate'] or duplicate['session']['completed']!=index+1:raise AssertionError('Duplicate feedback changed progress')
    after=call('POST','/demo/coach',body)
    if after['learning']['choices']!=3 or not after['learning']['converged'] or after['learning']['weight_norm']<=0:raise AssertionError('Actual model fitting failed')
    changed=initial!=[r['candidate_id'] for r in after['recommendations']]
    if not changed:raise AssertionError('Chosen preference evidence did not change ranking')
    if call('POST','/demo/coach',{'local_date':'2026-11-30'},scope=other)['learning']['choices']!=0:raise AssertionError('Synthetic models crossed session boundary')
    call('DELETE','/demo/model')
    if call('POST','/demo/coach',body)['learning']['choices']!=0:raise AssertionError('Synthetic model cleanup failed')
    call('PUT','/demo/session',{'dietaryPattern':'non_vegetarian','meals':[],'profile':{},'profileComplete':False})
    print(json.dumps({'live_synthetic':{'choices':3,'duplicates_ignored':3,'ranking_changed':changed,'cross_session_isolation':True,'model_reset':True,'canonical_cors_and_alias_redirect':True,'unknown_origin_denied':True}}))


@pytest.mark.skipif(os.getenv('PLATECOACH_LIVE_SPRINT')!='1',reason='Explicit live synthetic-session opt-in required')
def test_live_flexible_macro_constraints():
    api='https://platecoach-api.onrender.com'
    headers={'X-PlateCoach-Demo':'synthetic-presentation','X-PlateCoach-Session':secrets.token_urlsafe(32)}
    def call(method,path,body=None):
        response=requests.request(method,api+path,headers=headers,json=body,timeout=(10,90))
        assert response.status_code==200,f'Live constraint check HTTP {response.status_code}'
        return response.json()
    body={'local_date':'2026-12-01','adaptive_portions':True,'personalize':True}
    state={'dietaryPattern':'vegan','meals':[],'targets':{'calorieTarget':1100,'proteinG':115,'carbohydrateG':5,'fatG':68}}
    report={}
    for pattern,count in [('vegan',7),('vegetarian',11),('eggetarian',14),('non_vegetarian',18)]:
        state['dietaryPattern']=pattern;call('PUT','/demo/session',state)
        result=call('POST','/demo/coach',body)
        assert len(result['recommendations'])==count
        for row in result['recommendations']:
            assert pattern in row['food']['dietaryPatterns']
            assert row['nutrients']['calories_kcal']<=1100 and .25<=row['food']['portionScale']<=1.5
            assert abs(row['quantity']*row['food']['nutrition']['protein']/100-row['nutrients']['protein_g'])<1e-7
        report[pattern]=count
    state['targets'].update(proteinG=0,carbohydrateG=0,fatG=0);call('PUT','/demo/session',state)
    assert call('POST','/demo/coach',body)['recommendations']
    # Real USDA observations make consumed macros exceed zero targets.
    ingredient=call('GET','/demo/recipes')['recipes'][0]['recipeIngredients'][0]['food']
    state['meals']=[{'localDate':'2026-12-01','items':[{'quantity':100,'basisAmount':100,'nutrition':ingredient['nutrition']}]}]
    call('PUT','/demo/session',state)
    exceeded=call('POST','/demo/coach',body)
    assert exceeded['recommendations']
    for row in exceeded['recommendations']:
        for nutrient,source in [('protein_g','protein'),('carbohydrate_g','carbohydrates'),('fat_g','fat')]:
            assert row['macro_deviations'][nutrient]==pytest.approx(row['nutrients'][nutrient]+ingredient['nutrition'][source])
    state['targets']['calorieTarget']=0;call('PUT','/demo/session',state)
    exhausted=call('POST','/demo/coach',body)
    assert not exhausted['recommendations'] and not exhausted['presentation']
    state['targets']['calorieTarget']=1100;state['excludedAllergens']=['soy'];call('PUT','/demo/session',state)
    assert not call('POST','/demo/coach',body)['recommendations']
    call('DELETE','/demo/model');call('PUT','/demo/session',{'dietaryPattern':'vegan','meals':[]})
    print(json.dumps({'live_flexible_macros':report,'zero_macros_return_meals':True,'projected_exceeded_targets_verified':True,'zero_calories_stop':True,'unknown_allergen_denied':True}))
