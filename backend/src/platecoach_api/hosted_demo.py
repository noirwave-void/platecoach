"""Supabase-backed, capability-isolated synthetic demo for the free Render runtime.

Reuses the presentation routes and individual learner. No SQLite, real Auth-user
creation, migration credentials, cross-session learning or Food.com weights.
"""
from contextlib import contextmanager,asynccontextmanager
from contextvars import ContextVar
from dataclasses import asdict
from copy import deepcopy
import hashlib
import json
import os
import re
from threading import local

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware

from .preferences import IndividualState
from .runtime_db import create_runtime_pool
from .presentation import SUBJECT, create_demo_app
from platecoach_domain.nutrition import NUTRIENTS

PROJECT='ublmaovyouwryajqrnwx'
NAMESPACE=ContextVar('platecoach_demo_namespace',default=None)
TOKEN=re.compile(r'^[A-Za-z0-9_-]{43}$')

class DemoNamespaceMiddleware(BaseHTTPMiddleware):
    async def dispatch(self,request,call_next):
        if request.url.path=='/health/live':return await call_next(request)
        value=request.headers.get('x-platecoach-session','')
        if not TOKEN.fullmatch(value):return JSONResponse({'detail':'An isolated demonstration session is required.'},status_code=401)
        marker=NAMESPACE.set(hashlib.sha256(value.encode('ascii')).hexdigest())
        try:return await call_next(request)
        finally:NAMESPACE.reset(marker)

class PostgresDemoStore:
    """One atomic, locked JSON state per opaque session. Durable across restarts."""
    def __init__(self,pool):self.pool=pool;self.context=local()
    def namespace(self):
        value=NAMESPACE.get()
        if not value or not re.fullmatch('[a-f0-9]{64}',value):raise PermissionError('Missing isolated demo context')
        return value
    @contextmanager
    def transaction(self,subject):
        if subject!=SUBJECT:raise PermissionError('Synthetic identity required')
        if getattr(self.context,'state',None) is not None:
            yield;return
        namespace=self.namespace()
        with self.pool.connection() as db,db.transaction():
            db.execute("select set_config('platecoach.demo_session',%s,true)",(namespace,))
            db.execute('select pg_advisory_xact_lock(hashtextextended(%s,0))',(namespace,))
            row=db.execute('select payload from platecoach_demo.sessions where session_hash=%s and expires_at>now() for update',(namespace,)).fetchone()
            blob=deepcopy(row[0]) if row else {}
            original=deepcopy(blob)
            self.context.blob=blob
            self.context.state=IndividualState(**blob.get('model',asdict(IndividualState())))
            try:
                yield
                blob['model']=asdict(self.context.state)
                if blob!=original:
                    if len(json.dumps(blob,allow_nan=False).encode())>4_000_000:raise ValueError('Demo session storage limit reached; reset the synthetic session.')
                    db.execute('''insert into platecoach_demo.sessions(session_hash,payload)
                      values(%s,%s) on conflict(session_hash) do update set payload=excluded.payload,
                      updated_at=now(),expires_at=now()+interval '7 days' ''',(namespace,Jsonb(blob)))
            finally:self.context.blob=None;self.context.state=None
    def read(self,key,default=None):
        if getattr(self.context,'state',None) is None:
            with self.transaction(SUBJECT):return self.read(key,default)
        return deepcopy(self.context.blob.get(key,default))
    def write(self,key,value):
        if getattr(self.context,'state',None) is None:
            with self.transaction(SUBJECT):return self.write(key,value)
        self.context.blob[key]=deepcopy(value)
    def get(self,subject):
        if subject!=SUBJECT or getattr(self.context,'state',None) is None:raise PermissionError('Demo transaction required')
        return self.context.state
    def reset(self,subject):
        self.get(subject);self.context.state=IndividualState()

def validate_runtime(db):
    role=db.execute('''select current_user,r.rolsuper,r.rolbypassrls,r.rolcreaterole,r.rolcreatedb,r.rolreplication,r.rolinherit,
      exists(select 1 from pg_auth_members where member=r.oid)
      from pg_roles r where rolname=current_user''').fetchone()
    if not role or role[0]!='platecoach_demo_runtime' or any(role[1:]):
        raise RuntimeError('Dedicated restricted demo runtime role required.')
    if db.execute("select relrowsecurity,relforcerowsecurity from pg_class where oid=to_regclass('platecoach_demo.sessions')").fetchone()!=(True,True):
        raise RuntimeError('Committed demo storage with forced RLS is required; no automatic creation or repair.')
    if db.execute("select has_schema_privilege(current_user,'platecoach_private','USAGE')").fetchone()[0]:
        raise RuntimeError('Demo runtime must not access genuine preference storage.')
    for name in ('profiles','meals','meal_items','weight_logs','workout_sessions'):
        if db.execute("select has_table_privilege(current_user,%s,'SELECT,INSERT,UPDATE,DELETE')",('public.'+name,)).fetchone()[0]:
            raise RuntimeError('Demo runtime must not access genuine application records.')

def load_hosted_foods(pool):
    with pool.connection() as db:
        validate_runtime(db)
        releases=db.execute("select id,expected_foods from public.serving_catalog_releases where status='published'").fetchall()
        if len(releases)!=1:raise RuntimeError('Exactly one rights-approved published catalogue is required.')
        release,expected=releases[0]
        with db.cursor(row_factory=dict_row) as cur:
            cur.execute('''select source_key,source_food_id,name,calories_kcal,protein_g,carbohydrate_g,fat_g,portions
                from public.serving_foods where release_id=%s order by source_key,source_food_id''',(release,))
            rows=cur.fetchall()
    if len(rows)!=expected:raise RuntimeError('Published catalogue row count does not match its release.')
    foods=[]
    for row in rows:
        if any(row[k] is None for k in NUTRIENTS):continue
        foods.append({'id':row['source_key']+':'+row['source_food_id'],'name':row['name'][:70],'description':row['name'],
          'unit':'g','basisAmount':100,'nutrition':dict(zip(('calories','protein','carbohydrates','fat'),(float(row[k]) for k in NUTRIENTS))),
          'source':'USDA · '+{'usda-fdc-sr-legacy':'SR Legacy','usda-fdc-fndds':'FNDDS','usda-fdc-foundation':'Foundation'}.get(row['source_key'],'USDA'),
          'sourceKey':row['source_key'],'sourceFoodId':row['source_food_id'],'portions':row['portions'],'category':'usda',
          'releaseId':str(release)})
    return foods,len(rows)

def create_hosted_demo_app(*,pool_override=None,catalogue_override=None):
    if os.environ.get('PLATECOACH_DEMO_HOSTED')!='1':raise RuntimeError('Hosted synthetic demo requires explicit opt-in.')
    pool=pool_override
    try:
        if pool is None:
            pool=create_runtime_pool('demo')
            pool.open()
            pool.wait(timeout=30)
        catalogue=catalogue_override if catalogue_override is not None else load_hosted_foods(pool)
        def guard(request):
            if request.headers.get('x-platecoach-demo')!='synthetic-presentation' or not NAMESPACE.get():
                raise HTTPException(401,'An isolated synthetic demonstration session is required.')
        app=create_demo_app(repository=PostgresDemoStore(pool),catalogue_data=catalogue,hosted_guard=guard)
    except Exception:
        if pool is not None and pool_override is None:pool.close()
        raise RuntimeError('Hosted demo startup failed. Verify the dedicated Supabase demo role, schema and published catalogue; credential/server details suppressed.') from None
    @app.exception_handler(psycopg.Error)
    async def storage_unavailable(request,exc):
        return JSONResponse({'detail':'Demonstration storage is temporarily unavailable. Retry without changing your answer.'},status_code=503)
    app.add_middleware(DemoNamespaceMiddleware)
    origins=[v.strip() for v in os.environ.get('PLATECOACH_DEMO_ALLOWED_ORIGINS','').split(',') if v.strip()]
    if any(not re.fullmatch(r'https://[a-zA-Z0-9.-]+',origin) for origin in origins):raise RuntimeError('Explicit HTTPS frontend origins required.')
    app.add_middleware(CORSMiddleware,allow_origins=origins,allow_methods=['GET','POST','PUT','DELETE'],
        allow_headers=['Content-Type','X-PlateCoach-Demo','X-PlateCoach-Session'],allow_credentials=False)
    previous_lifespan=app.router.lifespan_context
    @asynccontextmanager
    async def lifespan(application):
        async with previous_lifespan(application):
            try:yield
            finally:pool.close()
    app.router.lifespan_context=lifespan
    return app
