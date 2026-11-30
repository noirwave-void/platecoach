"""Owner-authorized isolated temporary presentation. No hosted database access."""
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import lru_cache
import os
import re
from fastapi import HTTPException
from starlette.middleware.cors import CORSMiddleware
from .presentation import DemoStore,create_demo_app,load_foods
from .hosted_demo import NAMESPACE,DemoNamespaceMiddleware

class IsolatedTemporaryStore:
    def __init__(self):
        self.directory=TemporaryDirectory(prefix='platecoach-demo-')
        self.store=lru_cache(maxsize=256)(lambda namespace:DemoStore(Path(self.directory.name)/(namespace+'.sqlite3')))
    def __getattr__(self,name):
        namespace=NAMESPACE.get()
        if not namespace or not re.fullmatch('[a-f0-9]{64}',namespace):raise PermissionError('Isolated session required')
        return getattr(self.store(namespace),name)

def create_ephemeral_demo_app():
    store=IsolatedTemporaryStore()
    def guard(request):
        if request.headers.get('x-platecoach-demo')!='synthetic-presentation' or not NAMESPACE.get():
            raise HTTPException(401,'Isolated synthetic demo session required.')
    app=create_demo_app(repository=store,catalogue_data=load_foods(Path(__file__).parent/'assets/usda-serving.jsonl.gz'),hosted_guard=guard)
    app.state.temporary_store=store
    # Replace the shared presentation health handler with the actual storage mode.
    for route in app.routes:
        if getattr(route,'path',None)=='/health/live':app.routes.remove(route);break
    @app.get('/health/live')
    def health():return {'status':'ok','mode':'synthetic-temporary-demo','hosted_connected':False,'storage':'temporary','reset_on_restart':True}
    app.add_middleware(DemoNamespaceMiddleware)
    origins=[s.strip() for s in os.getenv('PLATECOACH_DEMO_ALLOWED_ORIGINS','https://platecoach-43c2.vercel.app').split(',') if s.strip()]
    if any(not re.fullmatch(r'https://[a-zA-Z0-9.-]+',s) for s in origins):raise RuntimeError('Explicit HTTPS frontend origins required')
    app.add_middleware(CORSMiddleware,allow_origins=origins,allow_methods=['GET','POST','PUT','DELETE'],allow_headers=['Content-Type','X-PlateCoach-Demo','X-PlateCoach-Session'],allow_credentials=False)
    return app
