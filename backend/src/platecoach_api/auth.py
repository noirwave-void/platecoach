"""Verified identity primitives. Raw JWT claims never become trusted identity without verification."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable
from uuid import UUID

ALLOWED_ASYMMETRIC_ALGORITHMS = ("ES256", "RS256", "EdDSA")


class AuthenticationError(Exception):
    """Raised when a bearer token is absent, invalid, expired, or out of scope."""


@dataclass(frozen=True)
class VerifiedIdentity:
    subject: UUID
    role: str = "authenticated"
    audience: str = "authenticated"


def extract_bearer_token(authorization: str | None) -> str:
    if not authorization:
        raise AuthenticationError("A bearer token is required.")
    scheme, separator, value = authorization.partition(" ")
    token = value.strip()
    if not separator or scheme.lower() != "bearer" or not token or " " in token:
        raise AuthenticationError("A valid bearer token is required.")
    return token


def identity_from_verified_claims(claims: dict[str, Any]) -> VerifiedIdentity:
    """Validate application claims only after a cryptographic/Auth-server verifier ran."""
    if claims.get("aud") != "authenticated" or claims.get("role") != "authenticated":
        raise AuthenticationError("The token is not an authenticated user session.")
    try:
        subject = UUID(str(claims["sub"]))
    except (KeyError, ValueError, TypeError, AttributeError) as error:
        raise AuthenticationError("The token subject is invalid.") from error
    return VerifiedIdentity(subject=subject)


def verify_access_token(
    token: str,
    *,
    issuer: str,
    jwks_url: str,
    legacy_user_validator: Callable[[str], dict[str, Any]] | None = None,
) -> VerifiedIdentity:
    """Verify asymmetric Supabase JWTs via JWKS; delegate legacy HS tokens to Auth /user."""
    try:
        import jwt
        from jwt import PyJWKClient
        header = jwt.get_unverified_header(token)
    except Exception as error:
        raise AuthenticationError("The access token is malformed.") from error

    algorithm = header.get("alg")
    if algorithm in {"HS256", "HS384", "HS512"}:
        if legacy_user_validator is None:
            raise AuthenticationError("Legacy shared-secret tokens require Auth user validation.")
        try:
            claims = legacy_user_validator(token)
        except Exception as error:
            raise AuthenticationError("The Auth service rejected the access token.") from error
        return identity_from_verified_claims(claims)

    if algorithm not in ALLOWED_ASYMMETRIC_ALGORITHMS:
        raise AuthenticationError("The token signing algorithm is not allowed.")
    try:
        key = PyJWKClient(jwks_url, cache_keys=True).get_signing_key_from_jwt(token).key
        claims = jwt.decode(
            token,
            key,
            algorithms=list(ALLOWED_ASYMMETRIC_ALGORITHMS),
            issuer=issuer,
            audience="authenticated",
            options={"require": ["exp", "iss", "aud", "sub", "role"]},
            leeway=0,
        )
    except Exception as error:
        raise AuthenticationError("The access token could not be verified.") from error
    return identity_from_verified_claims(claims)
def validate_legacy_with_auth(token: str, *, supabase_url: str, publishable_key: str) -> dict[str, Any]:
    """Use Auth /user for legacy shared-secret tokens; never distribute that secret to FastAPI."""
    import requests

    try:
        response = requests.get(
            supabase_url.rstrip("/") + "/auth/v1/user",
            headers={"Authorization": "Bearer " + token, "apikey": publishable_key},
            timeout=(3.05, 5),
            allow_redirects=False,
        )
        if response.status_code != 200:
            raise AuthenticationError("The Auth service rejected the access token.")
        user = response.json()
        return {"sub": user.get("id"), "aud": user.get("aud"), "role": user.get("role")}
    except AuthenticationError:
        raise
    except Exception as error:
        raise AuthenticationError("The Auth service could not validate the access token.") from error
