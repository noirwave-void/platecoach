from datetime import date
from typing import Literal
from uuid import uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, field_validator

from platecoach_api.auth import (
    AuthenticationError,
    VerifiedIdentity,
    extract_bearer_token,
    validate_legacy_with_auth,
    verify_access_token,
)

import os
from contextlib import asynccontextmanager
import psycopg
from psycopg_pool import PoolTimeout

@asynccontextmanager
async def lifespan(application):
    from .runtime_db import VARIABLES,create_runtime_pool
    pools={}
    application.state.runtime_pools=pools
    try:
        for purpose,(variable,_) in VARIABLES.items():
            if os.environ.get(variable):
                pool=create_runtime_pool(purpose);pools[purpose]=pool;pool.open(wait=True,timeout=15)
        if 'preferences' in pools and 'recommendation' in pools:
            from .hosted_preferences import create_preference_service
            application.state.preferences=create_preference_service(pools)
            application.state.hosted_preference_service=True
        yield
    finally:
        if hasattr(application.state,'hosted_preference_service'):
            application.state.preferences=None
            del application.state.hosted_preference_service
        for pool in pools.values():pool.close()

bearer = HTTPBearer(auto_error=False)
app = FastAPI(
    lifespan=lifespan,
    title="PlateCoach API",
    version="0.1.0",
    docs_url="/docs" if os.getenv("APP_ENV", "local") == "local" else None,
    redoc_url=None,
)


from .browser_origins import configure_cors
configure_cors(app,os.getenv("PLATECOACH_FRONTEND_ORIGINS",""))


class RecommendationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    local_date: date
    time_zone: str = Field(min_length=1, max_length=100)
    occasion: Literal["breakfast", "lunch", "dinner", "snack"]
    dietary_preferences: list[str] = Field(default_factory=list, max_length=30)
    portion_preference: Literal["small", "regular", "large"] | None = None

    @field_validator("time_zone")
    @classmethod
    def validate_time_zone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError) as error:
            raise ValueError("time_zone must be a valid IANA identifier") from error
        return value


def authenticated_identity(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> VerifiedIdentity:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Authentication required.", headers={"WWW-Authenticate": "Bearer"})
    try:
        token = extract_bearer_token(f"{credentials.scheme} {credentials.credentials}")
        issuer = os.environ["SUPABASE_JWT_ISSUER"]
        jwks_url = os.environ["SUPABASE_JWKS_URL"]
        legacy_validator = None
        supabase_url = os.environ.get("SUPABASE_URL")
        publishable_key = os.environ.get("SUPABASE_PUBLISHABLE_KEY")
        if supabase_url and publishable_key:
            legacy_validator = lambda value: validate_legacy_with_auth(
                value, supabase_url=supabase_url, publishable_key=publishable_key
            )
        return verify_access_token(
            token, issuer=issuer, jwks_url=jwks_url, legacy_user_validator=legacy_validator
        )
    except (AuthenticationError, KeyError):
        raise HTTPException(
            status_code=401,
            detail="The authenticated session is invalid.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None


@app.exception_handler(RequestValidationError)
async def request_validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": {"code": "invalid_request", "message": "Check the request fields.", "request_id": str(uuid4())}},
    )


@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    status_code = exc.status_code
    code = "unauthenticated" if status_code == 401 else "service_unavailable" if status_code == 503 else "request_failed"
    message = str(exc.detail) if status_code in (401, 503) else "The request could not be completed."
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message, "request_id": str(uuid4())}},
        headers=exc.headers,
    )


@app.post("/v1/recommendations")
def get_recommendations(request: RecommendationRequest, identity: VerifiedIdentity = Depends(authenticated_identity)):
    from .preference_routes import preference_service
    if getattr(app.state,'preferences',None) is not None:
        return preference_service().recommend(identity.subject, request)
    from .persistent_routes import repository_for
    from contextlib import closing
    with closing(repository_for('recommendation',identity)) as repositories:
        return next(repositories).recommendations(request)



@app.get("/health/live")
def live():
    return {"status": "alive"}


from . import preference_routes  # Register authenticated preference contracts.
from . import persistent_routes

@app.exception_handler(psycopg.Error)
async def database_error(request,error):
    return JSONResponse(status_code=409 if error.sqlstate and error.sqlstate.startswith('23') else 503,
        content={'error':{'code':'database_request_failed','message':'Database request could not be completed.'}})

@app.exception_handler(PoolTimeout)
async def pool_error(request,error):
    return JSONResponse(status_code=503,content={'error':{'code':'database_unavailable','message':'Database is unavailable.'}})

@app.exception_handler(ValueError)
async def domain_error(request,error):
    return JSONResponse(status_code=422,content={'error':{'code':'invalid_operation','message':'Food, quantity or required nutrient observations are unavailable.'}})
