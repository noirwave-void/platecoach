"""Isolated, loopback-only presentation app. Never connects to hosted services."""
from contextlib import contextmanager
from dataclasses import asdict
from datetime import date
from decimal import Decimal
import json
import os
from pathlib import Path
import sqlite3
from threading import RLock, local
from types import SimpleNamespace

from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
from starlette.middleware.gzip import GZipMiddleware
from pydantic import BaseModel, Field
from .preferences import PreferenceService, IndividualState, Grant
from .demo_recipes import build_recipes, normalize_pattern
from platecoach_domain.nutrition import FoodBasis, NUTRIENTS
from platecoach_domain.recommendations import Candidate, prepare_candidates
from platecoach_ml.pairwise import vector  # Warm numerical imports before the first interactive choice.

ROOT=Path(__file__).resolve().parents[3]
SUBJECT='synthetic-presentation-001'
FEATURED=('168878','171477','173944','173424','172421','2259793','2346396','170379','173757','172688','171705','168462')


class DemoStore:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        self.lock=RLock();self.context=local()
        with self.connect() as db:
            db.execute('create table if not exists demo_state (key text primary key, payload text not null)')
    def connect(self):return sqlite3.connect(self.path,timeout=20)
    def read(self,key,default=None):
        active=getattr(self.context,'db',None)
        if active is not None:row=active.execute('select payload from demo_state where key=?',(key,)).fetchone()
        else:
            with self.connect() as db:row=db.execute('select payload from demo_state where key=?',(key,)).fetchone()
        return json.loads(row[0]) if row else default
    def write(self,key,value):
        params=(key,json.dumps(value,allow_nan=False))
        query='insert into demo_state values(?,?) on conflict(key) do update set payload=excluded.payload'
        active=getattr(self.context,'db',None)
        if active is not None:active.execute(query,params)
        else:
            with self.connect() as db:db.execute(query,params)
    @contextmanager
    def transaction(self,subject):
        if subject!=SUBJECT:raise PermissionError('Synthetic demo identity required')
        with self.lock:
            if getattr(self.context,'state',None) is not None:
                yield;return
            with self.connect() as db:
                db.execute('begin immediate');self.context.db=db
                try:
                    self.context.state=IndividualState(**self.read('model',asdict(IndividualState())))
                    yield
                    self.write('model',asdict(self.context.state))
                finally:
                    self.context.state=None;self.context.db=None
    def get(self,subject):
        if subject!=SUBJECT or getattr(self.context,'state',None) is None:raise PermissionError('Demo transaction required')
        return self.context.state
    def reset(self,subject):
        if subject!=SUBJECT:raise PermissionError('Synthetic demo identity required')
        self.context.state=IndividualState()


def load_foods(path=None):
    path=path or ROOT/'data/serving/usda-final-v1/foods.jsonl'
    if not path.is_file():raise RuntimeError('Validated USDA serving snapshot is missing: data/serving/usda-final-v1/foods.jsonl')
    import gzip
    with (gzip.open(path,'rt',encoding='utf-8') if path.suffix=='.gz' else path.open(encoding='utf-8')) as source:
        rows=[json.loads(line) for line in source]
    foods=[]
    for row in rows:
        if any(row['nutrients'][k] is None for k in NUTRIENTS):continue
        foods.append({'id':row['source_key']+':'+row['source_food_id'],'name':row['name'][:70],
            'description':row['name'],'unit':'g','basisAmount':100,
            'nutrition':dict(zip(('calories','protein','carbohydrates','fat'),
                (float(row['nutrients'][k]) for k in NUTRIENTS))),
            'source':'USDA · '+{'usda-fdc-sr-legacy':'SR Legacy','usda-fdc-fndds':'FNDDS','usda-fdc-foundation':'Foundation'}.get(row['source_key'],row['data_type']),'sourceKey':row['source_key'],'sourceFoodId':row['source_food_id'],
            'portions':row['portions'],'category':'usda'})
    return foods,len(rows)


def create_demo_app(database=None, *, repository=None, catalogue_data=None, hosted_guard=None,personal_context=lambda:False):
    if os.environ.get('PLATECOACH_DEMO')!='1':
        raise RuntimeError('Presentation app requires explicit PLATECOACH_DEMO=1; hosted app is separate.')
    store=repository or DemoStore(database or ROOT/'data/presentation/demo.sqlite3')
    foods,total=catalogue_data if catalogue_data is not None else load_foods()
    by_id={f['id']:f for f in foods}
    featured=build_recipes(foods)
    by_id.update({f['id']:f for f in featured})
    app=FastAPI(title='PlateCoach · synthetic presentation',docs_url=None)
    app.add_middleware(GZipMiddleware,minimum_size=1000,compresslevel=5)
    def local_only(request:Request):
        if hosted_guard is not None:return hosted_guard(request)
        host=request.headers.get('host','').split(':')[0]
        origin=request.headers.get('origin','')
        if host not in ('localhost','127.0.0.1','testserver') or (origin and origin not in ('http://127.0.0.1:5173','http://localhost:5173')):
            raise HTTPException(403,'Local synthetic presentation only')
        if request.headers.get('x-platecoach-demo')!='synthetic-presentation':
            raise HTTPException(401,'Synthetic presentation session required')
    app.state.store=store
    def provider(subject,request):
        session=store.read('session',{});targets=session.get('targets') or {}
        totals=dict.fromkeys(NUTRIENTS,Decimal(0))
        for meal in session.get('meals',[]):
            if meal.get('localDate')!=str(request.local_date):continue
            for item in meal.get('items',[]):
                factor=Decimal(str(item['quantity']))/Decimal(str(item['basisAmount']))
                for key,field in zip(NUTRIENTS,('calories','protein','carbohydrates','fat')):
                    totals[key]+=Decimal(str(item['nutrition'][field]))*factor
        target_fields=('calorieTarget','proteinG','carbohydrateG','fatG')
        target_values={key:targets[field] for key,field in zip(NUTRIENTS,target_fields)} if all(field in targets for field in target_fields) else None
        pattern=normalize_pattern(session.get('dietaryPattern'))
        eligible=[f for f in featured if pattern in f['dietaryPatterns']]
        candidates=[Candidate(FoodBasis(f['id'],f['description'],Decimal(100),'g',
            dict(zip(NUTRIENTS,(Decimal(str(f['nutrition'][k])) for k in ('calories','protein','carbohydrates','fat')))),
            f['sourceKey'],'usda-final-v1'),Decimal(f.get('portionGrams',100))*Decimal(str(1 if getattr(request,'adaptive_portions',False) else getattr(request,'portion_scale',1))),'g',
            dietary_tags=frozenset(f['dietaryPatterns']),allergen_evidence_known=False,ingredient_evidence_known=False,
            portion_scales=tuple(Decimal(i)/20 for i in range(5,31)) if getattr(request,'adaptive_portions',False) else ()) for f in eligible]
        return candidates,{'targets':target_values,'consumed':totals,'required_dietary_tags':[pattern], 'excluded_allergens':session.get('excludedAllergens',[]), 'excluded_ingredients':session.get('excludedIngredients',[])}
    service=PreferenceService(provider,store,mode='experimental_beta',
        grants={SUBJECT:Grant('owner-authorized-synthetic-presentation',True)})
    personal_service=PreferenceService(provider,store,mode='disabled',grants={})
    if hosted_guard is None:
        with store.transaction(SUBJECT):
            if not store.get(SUBJECT).consent_receipt:service.initialize(SUBJECT)

    @app.get('/health/live')
    def health():return {'status':'ok','mode':'synthetic-hosted-demo' if hosted_guard else 'synthetic-local-demo','hosted_connected':bool(hosted_guard)}
    @app.get('/demo/catalogue',dependencies=[Depends(local_only)])
    def catalogue():return JSONResponse({'foods':foods,'total':total,'complete':len(foods),'version':'usda-final-v1'})
    if hosted_guard is None:
        @app.get('/demo/storage',dependencies=[Depends(local_only)])
        def storage():return {'personal_storage':'temporary','sample_storage':'temporary'}
    @app.get('/demo/recipes',dependencies=[Depends(local_only)])
    def recipes():return {'recipes':featured,'version':'measured-assemblies-v2','allergen_safety_verified':False}
    @app.get('/demo/session',dependencies=[Depends(local_only)])
    def session():return store.read('session')
    @app.put('/demo/session',dependencies=[Depends(local_only)])
    async def save_session(request:Request):
        raw=await request.body()
        if len(raw)>2_000_000:raise HTTPException(413,'Presentation session exceeds 2 MB')
        try:
            value=json.loads(raw)
            if not isinstance(value,dict):raise ValueError()
            json.dumps(value,allow_nan=False)
        except (ValueError,TypeError):raise HTTPException(422,'Valid synthetic session JSON required') from None
        try:value['dietaryPattern']=normalize_pattern(value.get('dietaryPattern'))
        except ValueError as exc:raise HTTPException(422,str(exc)) from None
        with store.transaction(SUBJECT):
            old_pattern=normalize_pattern((store.read('session') or {}).get('dietaryPattern'))
            store.write('session',value)
            if old_pattern!=value['dietaryPattern']:
                saved=store.read('personalization')
                current=store.get(SUBJECT).presentations.get(saved.get('current')) if saved else None
                if current and not question_still_eligible(current):
                    # Keep fitted taste history; revoke only this now-ineligible question.
                    saved['current']=None
                    store.write('personalization',saved)
        return {'saved':True,'dietary_pattern':value['dietaryPattern']}
    def progress():
        saved=store.read('personalization')
        if saved is None:
            from uuid import uuid4
            # Adopt only acknowledged responses from the older demo, never invent evidence.
            events=store.get(SUBJECT).events[:3]
            saved={'id':str(uuid4()),'completed':[{'id':e['id'],'outcome':e['response']} for e in events], 'current':None}
        return saved
    def progress_summary(saved):
        outcomes={key:sum(e['outcome']==key for e in saved['completed'])
                  for key in ('prefer_a','prefer_b','neither','no_preference','skipped')}
        return {'id':saved['id'],'completed':len(saved['completed']),'total':3,
                'complete':len(saved['completed'])>=3,'outcomes':outcomes,
                'directional':outcomes['prefer_a']+outcomes['prefer_b']}
    def question_still_eligible(current):
        if not current:return False
        context=current['context']
        for side in ('a','b'):
            card=current[side];base=by_id.get(card['id'])
            if base is None:return False
            request=SimpleNamespace(local_date=date.fromisoformat(context['local_date']),occasion=context['occasion'],
                portion_scale=float(card['quantity'])/base.get('portionGrams',100))
            candidates,nutrition_context=provider(SUBJECT,request)
            eligible={row['candidate_id'] for row in prepare_candidates(candidates,**nutrition_context,occasion=request.occasion)}
            if card['id'] not in eligible:return False
        return True
    class StartSession(BaseModel):
        continue_session:bool=False
    @app.post('/demo/personalization/start',dependencies=[Depends(local_only)])
    def start_personalization(body:StartSession):
        from uuid import uuid4
        with store.transaction(SUBJECT):
            saved=progress()
            if body.continue_session and len(saved['completed'])>=3:
                saved={'id':str(uuid4()),'completed':[],'current':None}
            store.write('personalization',saved)
            return progress_summary(saved)
    class CoachRequest(BaseModel):
        local_date:date
        occasion:str='lunch'
        portion_scale:float=Field(default=1,ge=.25,le=1.5,allow_inf_nan=False)
        adaptive_portions:bool=False
        personalize:bool=False
        dietary_pattern:str|None=None
    @app.post('/demo/coach',dependencies=[Depends(local_only)])
    def coach(body:CoachRequest):
        from datetime import datetime,timezone
        personal=personal_context()
        if personal:body.personalize=False
        request=SimpleNamespace(local_date=body.local_date,occasion=body.occasion,time_zone='UTC',dietary_preferences=[],
                                portion_preference=None,portion_scale=body.portion_scale,adaptive_portions=body.adaptive_portions,collect_preference=body.personalize)
        with store.transaction(SUBJECT):
            if not personal and not store.get(SUBJECT).consent_receipt:service.initialize(SUBJECT)
            pattern=normalize_pattern((store.read('session') or {}).get('dietaryPattern'))
            if body.dietary_pattern is not None and body.dietary_pattern!=pattern:
                raise HTTPException(409,{'code':'diet_changed','message':'Your dietary preference changed. Load current eligible meals.'})
            saved=progress()
            current=store.get(SUBJECT).presentations.get(saved['current'])
            valid=current is not None and current['model_version']==store.get(SUBJECT).version
            if valid:valid=(datetime.now(timezone.utc)-datetime.fromisoformat(current['presented_at'])).total_seconds()<600
            if valid:valid=question_still_eligible(current)
            request.collect_preference=body.personalize and len(saved['completed'])<3 and not valid
            result=(personal_service if personal else service).recommend(SUBJECT,request)
            result['dietary_pattern']=pattern
            if body.personalize and len(saved['completed'])<3:
                if valid:result['presentation']=current
                elif result['presentation']:
                    saved['current']=result['presentation']['id']
                    result['question_replaced']=current is not None
            else:result['presentation']=None
            store.write('personalization',saved)
            state=store.get(SUBJECT);model=state.model or {};weights=model.get('weights')
            result['session']=progress_summary(saved)
            result['learning']={'version':state.version,'choices':model.get('directional_support',0),
                'converged':model.get('converged'),'weight_norm':sum(w*w for w in (weights or []))**.5,
                'gradient_max':model.get('gradient_max'),'synthetic_only':not personal,'collection_enabled':not personal}
            result['learning']['response_history']=[{'index':i+1,'outcome':e['response'],
                'prediction_a':e.get('probability_a'),'ranking_version':e.get('applied_version')}
                for i,e in enumerate(state.events)]
            if weights:
                import numpy as np
                for row in result['recommendations']:
                    f=by_id[row['candidate_id']]
                    card={'name':f['description'],'nutrients':row['nutrients']}
                    row['preference_score']=float(vector(card)@np.array(weights))
            if result.get('presentation'):
                result['learning']['current_prediction_a']=result['presentation'].get('probability_a')
            result['learning']['score_history']=[{'index':i+1,'score':float(e['model_score'])}
                for i,e in enumerate(state.events) if e.get('model_score') is not None]
            for row in result['recommendations']:
                row['food']={**by_id[row['candidate_id']],'portionScale':float(row['quantity'])/by_id[row['candidate_id']]['portionGrams']}
            return result
    class Feedback(BaseModel):
        presentation_id:str
        outcome:str=Field(pattern='^(prefer_a|prefer_b|neither|no_preference|skipped)$')
    @app.post('/demo/feedback',dependencies=[Depends(local_only)])
    def feedback(body:Feedback):
        with store.transaction(SUBJECT):
            saved=progress()
            previous=next((e for e in saved['completed'] if e['id']==body.presentation_id),None)
            if previous:
                if previous['outcome']!=body.outcome:
                    raise HTTPException(409,{'code':'answered','message':'This question already has a recorded answer. Load the current question.'})
                return {'duplicate':True,'version':store.get(SUBJECT).version,'session':progress_summary(saved)}
            if saved['current']!=body.presentation_id or len(saved['completed'])>=3:
                raise HTTPException(409,{'code':'stale','message':'Your dietary preference or question context changed. Load the current question.'})
            if not question_still_eligible(store.get(SUBJECT).presentations.get(body.presentation_id)):
                raise HTTPException(409,{'code':'context_changed','message':'Your food log or dietary pattern changed. Load a suitable replacement; no answer was recorded.'})
            try:result=service.feedback(SUBJECT,body.presentation_id,body.outcome)
            except (KeyError,ValueError):
                raise HTTPException(409,{'code':'expired','message':'This question expired. Load a replacement; no answer was recorded.'}) from None
            if body.outcome in ('prefer_a','prefer_b'):
                presentation=store.get(SUBJECT).presentations[body.presentation_id]
                try:
                    from platecoach_ml.pairwise import vector
                    import numpy as np
                    current=store.get(SUBJECT).model or {}
                    w=np.asarray(current.get('weights') or [],dtype=float)
                    if w.shape==(68,):
                        difference=vector(presentation['a'])-vector(presentation['b'])
                        result['model_score']=float(difference@w)
                except (ValueError,KeyError,TypeError):
                    pass
            saved['completed'].append({'id':body.presentation_id,'outcome':body.outcome});saved['current']=None
            store.write('personalization',saved)
            return {**result,'session':progress_summary(saved)}
    @app.delete('/demo/model',dependencies=[Depends(local_only)])
    def reset():
        with store.transaction(SUBJECT):
            service.reset(SUBJECT);service.initialize(SUBJECT);store.write('personalization',None)
        return {'reset':True}
    return app
