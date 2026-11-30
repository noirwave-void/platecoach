"""Owner-authorized isolated temporary presentation. No hosted database access."""
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import lru_cache
import os
import re
import hashlib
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
        personal=request.headers.get('x-platecoach-demo')=='personal-temporary'
        if personal:
            try:identity=await run_in_threadpool(self.verifier,extract_bearer_token(request.headers.get('authorization')))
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
        try:return await call_next(request)
        finally:NAMESPACE.reset(marker);PERSONAL.reset(mode)

class IsolatedTemporaryStore:
    def __init__(self):
        self.directory=TemporaryDirectory(prefix='platecoach-demo-')
        self.store=lru_cache(maxsize=256)(lambda namespace:DemoStore(Path(self.directory.name)/(namespace+'.sqlite3')))
    def __getattr__(self,name):
        namespace=NAMESPACE.get()
        if not namespace or not re.fullmatch('[a-f0-9]{64}',namespace):raise PermissionError('Isolated session required')
        return getattr(self.store(namespace),name)

def create_ephemeral_demo_app(*,identity_verifier=None):
    store=IsolatedTemporaryStore()
    def guard(request):
        if request.headers.get('x-platecoach-demo') not in ('synthetic-presentation','personal-temporary') or not NAMESPACE.get():
            raise HTTPException(401,'Isolated synthetic demo session required.')
    app=create_demo_app(repository=store,catalogue_data=load_foods(Path(__file__).parent/'assets/usda-serving.jsonl.gz'),hosted_guard=guard,personal_context=PERSONAL.get)
    app.state.temporary_store=store
    # Replace the shared presentation health handler with the actual storage mode.
    for route in app.routes:
        if getattr(route,'path',None)=='/health/live':app.routes.remove(route);break
    @app.get('/health/live')
    def health():return {'status':'ok','mode':'synthetic-temporary-demo','hosted_connected':False,'storage':'temporary','reset_on_restart':True,'account_auth':'supabase-verified','personal_ml_collection':False}
    app.add_middleware(TemporaryNamespaceMiddleware,verifier=identity_verifier or verified_account)
    origins=[s.strip() for s in os.getenv('PLATECOACH_DEMO_ALLOWED_ORIGINS','https://platecoach-43c2.vercel.app').split(',') if s.strip()]
    if any(not re.fullmatch(r'https://[a-zA-Z0-9.-]+',s) for s in origins):raise RuntimeError('Explicit HTTPS frontend origins required')
    app.add_middleware(CORSMiddleware,allow_origins=origins,allow_methods=['GET','POST','PUT','DELETE'],allow_headers=['Content-Type','X-PlateCoach-Demo','X-PlateCoach-Session','Authorization'],allow_credentials=False)
    return app
