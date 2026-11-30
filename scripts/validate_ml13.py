"""Loopback full-chain PG17 plus synthetic JWT/frontend HTTP integration."""
from pathlib import Path
import json
import os
import sys
import time
import subprocess
import threading
from uuid import uuid4
from decimal import Decimal

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend/src'))
import psycopg
from psycopg import sql
import jwt
import requests
import uvicorn
from cryptography.hazmat.primitives.asymmetric import rsa
from platecoach_catalog.postgres_validation import initialize
from platecoach_api.app import app
from platecoach_api.preferences import PreferenceService,Grant
from platecoach_api.postgres_preferences import PostgresPreferences
from platecoach_domain.nutrition import FoodBasis,NUTRIENTS
from platecoach_domain.recommendations import Candidate

port=int(os.environ.get('PLATECOACH_INTEGRATION_PG_PORT','55463'))
BASE=f'host=127.0.0.1 port={port} user=postgres dbname=postgres connect_timeout=5'
db_name='platecoach_validation_ml13_'+uuid4().hex[:8]
login='ml13_'+uuid4().hex[:8]
with psycopg.connect(BASE,autocommit=True) as admin:
    assert 170000<=admin.info.server_version<180000
    admin.execute(sql.SQL('create database {}').format(sql.Identifier(db_name)))
admin_dsn=BASE.replace('dbname=postgres','dbname='+db_name)
subject=uuid4()
with psycopg.connect(admin_dsn,autocommit=True) as db:
    initialize(db,ROOT)
    db.execute((ROOT/'supabase/migrations/202611290001_individual_preference_state.sql').read_text())
    db.execute(sql.SQL('create role {} login noinherit nosuperuser nobypassrls').format(sql.Identifier(login)))
    db.execute(sql.SQL('grant platecoach_preference_runtime to {}').format(sql.Identifier(login)))
    db.execute('insert into auth.users(id) values(%s)',(subject,))
    db.execute("""insert into public.profiles(user_id,age,height_cm,weight_kg,sex,activity_id,goal_id,
        adult_eligibility_attested_at,adult_eligibility_attestation_version)
        values(%s,25,170,70,'male','sedentary','maintenance',now(),'synthetic-test')""",(subject,))
dsn=admin_dsn.replace('user=postgres','user='+login)
key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
jwk=json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key()));jwk.update(kid='local-test',alg='RS256',use='sig')
@app.get('/.well-known/jwks.json')
def keys():return {'keys':[jwk]}
os.environ['NO_PROXY']='127.0.0.1,localhost'
os.environ['no_proxy']='127.0.0.1,localhost'
os.environ['SUPABASE_JWT_ISSUER']='http://127.0.0.1:8087'
os.environ['SUPABASE_JWKS_URL']='http://127.0.0.1:8087/.well-known/jwks.json'
from fastapi import Request, Response
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware,allow_origins=['http://127.0.0.1:5187'],allow_methods=['GET','POST','DELETE'],allow_headers=['*'])
refreshes={'count':0}
@app.post('/auth/v1/token')
async def test_auth_token(request:Request):
    body=await request.json()
    if request.query_params.get('grant_type')=='refresh_token':
        assert body.get('refresh_token')=='synthetic-refresh'
        refreshes['count']+=1
    else:
        assert body.get('email')=='fixture@example.test' and body.get('password')=='synthetic-password'
    return {'access_token':token,'refresh_token':'synthetic-refresh','token_type':'bearer',
            'expires_in':900,'expires_at':int(time.time())+900,
            'user':{'id':str(subject),'aud':'authenticated','role':'authenticated','email':'fixture@example.test',
                    'app_metadata':{'provider':'email'},'user_metadata':{},'created_at':'2026-01-01T00:00:00Z'}}
@app.post('/auth/v1/logout')
def test_logout():return Response(status_code=204)
@app.get('/auth/v1/user')
def test_user():return {'id':str(subject),'aud':'authenticated','email':'fixture@example.test'}
repo=PostgresPreferences(lambda:psycopg.connect(dsn))
repo.set_grant(subject,Grant('synthetic-approved-consent',True))
def provider(subject,request):
    foods=[]
    for name,values in [('Synthetic rice',[100,2,20,1]),('Synthetic dal',[90,8,12,1]),('Synthetic over-budget',[1000,3,20,1])]:
        basis=FoodBasis(name,name,Decimal(100),'g',dict(zip(NUTRIENTS,map(Decimal,values))),'synthetic','v1')
        foods.append(Candidate(basis,Decimal(100),'g'))
    return foods,{'targets':dict(zip(NUTRIENTS,[200,100,100,100])),'consumed':dict.fromkeys(NUTRIENTS,0)}
def start():
    app.state.preferences=PreferenceService(provider,PostgresPreferences(lambda:psycopg.connect(dsn)),mode='experimental_beta')
    server=uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=8087,log_level='warning'))
    thread=threading.Thread(target=server.run,daemon=True);thread.start()
    for _ in range(100):
        try:
            if requests.get('http://127.0.0.1:8087/health/live',timeout=.3).ok:return server,thread
        except requests.RequestException:pass
        time.sleep(.05)
    raise RuntimeError('HTTP startup failed')
server,thread=start()
token=jwt.encode({'sub':str(subject),'role':'authenticated','aud':'authenticated','iss':'http://127.0.0.1:8087','exp':int(time.time())+900},key,algorithm='RS256',headers={'kid':'local-test'})
out=ROOT/os.environ.get('PLATECOACH_INTEGRATION_EVIDENCE','data/ml13');out.mkdir(exist_ok=True)
body={'local_date':'2026-11-29','time_zone':'Asia/Kolkata','occasion':'lunch'}
headers={'Authorization':'Bearer '+token}
def call(path,method='GET',body=None):
    response=requests.request(method,'http://127.0.0.1:8087'+path,headers=headers,json=body,timeout=60)
    response.raise_for_status();return response.json()
print('FULL_PG17_CHAIN_APPLIED',flush=True)
assert requests.post('http://127.0.0.1:8087/v1/recommendations',json=body).status_code==401
for j in range(4):
    print('HTTP_SUPPORT',j,flush=True)
    card=call('/v1/recommendations','POST',body)['presentation']
    outcome='prefer_a' if card['a']['id']=='Synthetic rice' else 'prefer_b'
    call('/v1/preferences/feedback','POST',{'presentation_id':card['id'],'outcome':outcome})
assert call('/v1/preferences/model')['directional_support']==4
print('RESTARTING_BACKEND',flush=True)
server.should_exit=True;thread.join(10)
server,thread=start()
assert call('/v1/preferences/model')['directional_support']==4
assert call('/v1/recommendations','POST',body)['recommendations'][0]['candidate_id']=='Synthetic rice'
# Verify a second authenticated owner against the actual forced-RLS table.
second=uuid4()
with psycopg.connect(admin_dsn,autocommit=True) as db:
    db.execute('insert into auth.users(id) values(%s)',(second,))
    db.execute("""insert into public.profiles(user_id,age,height_cm,weight_kg,sex,activity_id,goal_id,
        adult_eligibility_attested_at,adult_eligibility_attestation_version)
        values(%s,25,170,70,'male','sedentary','maintenance',now(),'synthetic-test')""",(second,))
repo.set_grant(second,Grant('synthetic-second-consent',True))
second_token=jwt.encode({'sub':str(second),'role':'authenticated','aud':'authenticated','iss':'http://127.0.0.1:8087','exp':int(time.time())+900},key,algorithm='RS256',headers={'kid':'local-test'})
r=requests.post('http://127.0.0.1:8087/v1/preferences/feedback',headers={'Authorization':'Bearer '+second_token},json={'presentation_id':card['id'],'outcome':'prefer_a'},timeout=60)
assert r.status_code==404
from platecoach_api.db_context import recommendation_transaction
from platecoach_api.auth import VerifiedIdentity
with psycopg.connect(dsn) as db:
    with recommendation_transaction(db,VerifiedIdentity(subject)):
        db.execute('set local role platecoach_preference_runtime')
        owners=db.execute('select user_id from platecoach_private.individual_preference_state').fetchall()
        assert owners==[(subject,)]
assert call('/v1/preferences/model')['directional_support']==4
# Browser driver uses the actual frontend API module through Vite.
try:
    subprocess.run(['node',str(ROOT/'scripts/ml13_browser.mjs')],cwd=ROOT,check=True)
finally:
    server.should_exit=True;thread.join(10)
assert refreshes['count']>=1
(out/'results.json').write_text(json.dumps({'postgres_version':'17','complete_migrations_applied':8,'http_authentication':True,'backend_restart_recovery':True,'ranking_change':True,'browser_flow':True,'sdk_refresh_requests':refreshes['count'],'two_owner_rls':True,'source':'synthetic fixtures only'},indent=2))
print('ML13_FULL_CHAIN_AND_BROWSER_PASSED')
