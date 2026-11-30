from datetime import datetime, timezone
from uuid import UUID

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from platecoach_api import auth
from platecoach_api.app import app, authenticated_identity

ISSUER = "https://local.example/auth/v1"
SUBJECT = UUID("a4a46170-4ee2-4a28-9c19-34dd2a53ff10")
PRIVATE_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
PUBLIC_KEY = PRIVATE_KEY.public_key()


class SigningKey:
    key = PUBLIC_KEY


class LocalJwks:
    def __init__(self, uri, cache_keys=True):
        assert uri == "https://local.example/auth/v1/.well-known/jwks.json"

    def get_signing_key_from_jwt(self, token):
        return SigningKey()


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("SUPABASE_JWT_ISSUER", ISSUER)
    monkeypatch.setenv("SUPABASE_JWKS_URL", ISSUER + "/.well-known/jwks.json")
    monkeypatch.setattr(jwt, "PyJWKClient", LocalJwks)
    app.dependency_overrides.clear()
    yield TestClient(app)
    app.dependency_overrides.clear()


def signed_token(**overrides):
    now = int(datetime.now(timezone.utc).timestamp())
    claims = {
        "sub": str(SUBJECT),
        "role": "authenticated",
        "aud": "authenticated",
        "iss": ISSUER,
        "iat": now,
        "exp": now + 300,
    }
    claims.update(overrides)
    return jwt.encode(claims, PRIVATE_KEY, algorithm="RS256", headers={"kid": "local-test"})


def test_recommendation_requires_verified_user_token_and_is_not_yet_enabled(client):
    payload = {"local_date": "2026-11-20", "time_zone": "Asia/Kolkata", "occasion": "lunch"}
    assert client.post("/v1/recommendations", json=payload).status_code == 401
    response = client.post("/v1/recommendations", json=payload, headers={"Authorization": "Bearer " + signed_token()})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "service_unavailable"


@pytest.mark.parametrize("changes", [
    {"exp": 1},
    {"iss": "https://attacker.invalid"},
    {"aud": "service_role"},
    {"role": "service_role"},
])
def test_invalid_or_out_of_scope_jwt_is_rejected(client, changes):
    response = client.post(
        "/v1/recommendations",
        json={"local_date": "2026-11-20", "time_zone": "Asia/Kolkata", "occasion": "dinner"},
        headers={"Authorization": "Bearer " + signed_token(**changes)},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthenticated"


def test_recommendation_contract_rejects_identity_workout_weight_and_recovery_fields(client):
    app.dependency_overrides[authenticated_identity] = lambda: auth.VerifiedIdentity(SUBJECT)
    base = {"local_date": "2026-11-20", "time_zone": "Asia/Kolkata", "occasion": "snack"}
    for forbidden in ({"user_id": str(SUBJECT)}, {"workout_history": []}, {"weight_kg": 70}, {"recovery": {}}):
        response = client.post("/v1/recommendations", json={**base, **forbidden})
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "invalid_request"
        assert "input" not in response.text
def test_bad_signature_is_rejected(client):
    other_private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    now = int(datetime.now(timezone.utc).timestamp())
    token = jwt.encode(
        {
            "sub": str(SUBJECT),
            "role": "authenticated",
            "aud": "authenticated",
            "iss": ISSUER,
            "iat": now,
            "exp": now + 300,
        },
        other_private_key,
        algorithm="RS256",
        headers={"kid": "local-test"},
    )
    response = client.post(
        "/v1/recommendations",
        json={"local_date": "2026-11-20", "time_zone": "Asia/Kolkata", "occasion": "lunch"},
        headers={"Authorization": "Bearer " + token},
    )
    assert response.status_code == 401
