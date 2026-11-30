"""Explicit browser-origin configuration for deployments using a separate API origin."""
from urllib.parse import urlsplit
from fastapi.middleware.cors import CORSMiddleware


def configure_cors(application,value):
    origins=[]
    for raw in value.split(','):
        origin=raw.strip().rstrip('/')
        if not origin:continue
        parsed=urlsplit(origin)
        local=parsed.hostname in ('localhost','127.0.0.1','::1')
        if (parsed.scheme!='https' and not (local and parsed.scheme=='http')) or not parsed.hostname or parsed.path or parsed.query or parsed.fragment or parsed.username or parsed.password:
            raise ValueError('Frontend origins must be explicit HTTPS origins or loopback HTTP origins.')
        origins.append(origin)
    if origins:
        application.add_middleware(CORSMiddleware,allow_origins=origins,allow_methods=['GET','POST','PUT','DELETE'],allow_headers=['Authorization','Content-Type'],allow_credentials=False)
