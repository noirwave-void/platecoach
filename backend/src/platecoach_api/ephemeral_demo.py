"""Owner-authorized isolated temporary presentation. No hosted database access."""
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import lru_cache
import os
import re
import hashlib
from contextlib import asynccontextmanager
from contextvars import ContextVar
from fastapi import HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.concurrency import run_in_threadpool
from starlette.middleware.cors import CORSMiddleware
from .presentation import DemoStore,create_demo_app,load_foods
from .hosted_demo import NAMESPACE,TOKEN
from .auth import verify_access_token,extract_bearer_token,validate_legacy_with_auth

PERSONAL=ContextVar('platecoach_temporary_personal',default=False)
PERSONAL_ID=ContextVar('platecoach_verified_personal_identity',default=None)
PERSONAL_TOKEN=ContextVar('platecoach_verified_personal_token',default=None)
AUTH_URL='https://ublmaovyouwryajqrnwx.supabase.co'

def verified_account(token):
    # Reuse the existing verifier. No migration/service-role credentials or client identity.
    key=os.getenv('PLATECOACH_SUPABASE_PUBLISHABLE_KEY','')
    return verify_access_token(token,issuer=AUTH_URL+'/auth/v1',jwks_url=AUTH_URL+'/auth/v1/.well-known/jwks.json',
        legacy_user_validator=(lambda value:validate_legacy_with_auth(value,supabase_url=AUTH_URL,publishable_key=key)) if key.startswith('sb_publishable_') else None)

class TemporaryNamespaceMiddleware(BaseHTTPMiddleware):
    def __init__(self,app,verifier):super().__init__(app);self.verifier=verifier
    async def dispatch(self,request,call_next):
        if request.url.path=='/health/live':return await call_next(request)
        personal=request.headers.get('x-platecoach-demo')=='personal-temporary' or request.url.path.startswith('/v1/')
        if personal:
            try:
                token=extract_bearer_token(request.headers.get('authorization'))
                identity=await run_in_threadpool(self.verifier,token)
            except Exception:return JSONResponse({'detail':'Your account session could not be verified. Sign in again.'},status_code=401)
            namespace='account:'+str(identity.subject)
            if request.url.path in ('/demo/feedback','/demo/personalization/start','/demo/model'):
                return JSONResponse({'detail':'Experimental preference collection is disabled for personal accounts.'},status_code=403)
        else:
            value=request.headers.get('x-platecoach-session','')
            if request.headers.get('authorization') or not TOKEN.fullmatch(value):
                return JSONResponse({'detail':'An isolated demonstration session is required.'},status_code=401)
            namespace='demo:'+value
        marker=NAMESPACE.set(hashlib.sha256(namespace.encode('ascii')).hexdigest());mode=PERSONAL.set(personal)
        identity_marker=PERSONAL_ID.set(identity if personal else None)
        token_marker=PERSONAL_TOKEN.set(token if personal else None)
        try:return await call_next(request)
        finally:NAMESPACE.reset(marker);PERSONAL.reset(mode);PERSONAL_ID.reset(identity_marker);PERSONAL_TOKEN.reset(token_marker)

class IsolatedTemporaryStore:
    def __init__(self,personal_store=None):
        self.directory=TemporaryDirectory(prefix='platecoach-demo-')
        self.store=lru_cache(maxsize=256)(lambda namespace:DemoStore(Path(self.directory.name)/(namespace+'.sqlite3')))
        self.personal_store=personal_store
    def __getattr__(self,name):
        if PERSONAL.get() and self.personal_store is not None:
            if PERSONAL_ID.get() is None:raise PermissionError('Verified account required')
            return getattr(self.personal_store,name)
        namespace=NAMESPACE.get()
        if not namespace or not re.fullmatch('[a-f0-9]{64}',namespace):raise PermissionError('Isolated session required')
        return getattr(self.store(namespace),name)

def create_ephemeral_demo_app(*,identity_verifier=None):
    personal_store=None
    if os.getenv('PLATECOACH_NUTRITION_DATABASE_URL'):
        from .personal_storage import PersonalSessionStore
        from .runtime_db import create_runtime_pool
        pool=create_runtime_pool('nutrition')
        pool.open(wait=True,timeout=20)
        personal_store=PersonalSessionStore(pool,PERSONAL_ID.get,PERSONAL_TOKEN.get)
    store=IsolatedTemporaryStore(personal_store)
    def guard(request):
        if request.headers.get('x-platecoach-demo') not in ('synthetic-presentation','personal-temporary') or not NAMESPACE.get():
            raise HTTPException(401,'Isolated synthetic demo session required.')
    app=create_demo_app(repository=store,catalogue_data=load_foods(Path(__file__).parent/'assets/usda-serving.jsonl.gz'),hosted_guard=guard,personal_context=PERSONAL.get)
    app.state.temporary_store=store
    # Reuse the authenticated production routes and their existing restricted pools.
    from .app import app as persistent_app,lifespan as persistent_lifespan
    from . import persistent_routes,preference_routes
    os.environ.setdefault('SUPABASE_URL',AUTH_URL)
    os.environ.setdefault('SUPABASE_JWT_ISSUER',AUTH_URL+'/auth/v1')
    os.environ.setdefault('SUPABASE_JWKS_URL',AUTH_URL+'/auth/v1/.well-known/jwks.json')
    if os.getenv('PLATECOACH_SUPABASE_PUBLISHABLE_KEY'):
        os.environ.setdefault('SUPABASE_PUBLISHABLE_KEY',os.environ['PLATECOACH_SUPABASE_PUBLISHABLE_KEY'])
    app.router.routes.extend(route for route in persistent_app.routes if getattr(route,'path','').startswith('/v1/'))
    @asynccontextmanager
    async def connected_lifespan(application):
        async with persistent_lifespan(persistent_app):
            try:yield
            finally:
                if personal_store is not None:pool.close()
    app.router.lifespan_context=connected_lifespan
    @app.get('/demo/storage')
    def storage():
        return {'personal_storage':'postgres' if personal_store and PERSONAL.get() else 'temporary',
                'sample_storage':'temporary'}
    # Replace the shared presentation health handler with the actual storage mode.
    for route in app.routes:
        if getattr(route,'path',None)=='/health/live':app.routes.remove(route);break
    @app.get('/health/live')
    def health():return {'status':'ok','mode':'synthetic-temporary-demo','hosted_connected':personal_store is not None,'storage':'temporary','personal_storage':'postgres' if personal_store else 'temporary','reset_on_restart':True,'account_auth':'supabase-verified','personal_ml_collection':False}
    app.add_middleware(TemporaryNamespaceMiddleware,verifier=identity_verifier or verified_account)
    origins=[s.strip() for s in os.getenv('PLATECOACH_DEMO_ALLOWED_ORIGINS','https://platecoach.vercel.app').split(',') if s.strip()]
    if any(not re.fullmatch(r'https://[a-zA-Z0-9.-]+',s) for s in origins):raise RuntimeError('Explicit HTTPS frontend origins required')
    app.add_middleware(CORSMiddleware,allow_origins=origins,allow_methods=['GET','POST','PUT','DELETE'],allow_headers=['Content-Type','X-PlateCoach-Demo','X-PlateCoach-Session','Authorization'],allow_credentials=False)
    return app
