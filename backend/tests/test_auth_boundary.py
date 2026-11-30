from uuid import UUID

import pytest
from psycopg.pq import TransactionStatus

from platecoach_api.auth import AuthenticationError, VerifiedIdentity, extract_bearer_token, identity_from_verified_claims
from platecoach_api.db_context import recommendation_transaction

SUBJECT = UUID("a4a46170-4ee2-4a28-9c19-34dd2a53ff10")


def test_bearer_parser_rejects_missing_or_malformed_credentials():
    for value in (None, "", "Basic abc", "Bearer", "Bearer a b"):
        with pytest.raises(AuthenticationError):
            extract_bearer_token(value)
    assert extract_bearer_token("bEaReR token-value") == "token-value"


def test_identity_is_derived_only_from_authenticated_verified_claims():
    claims = {"sub": str(SUBJECT), "role": "authenticated", "aud": "authenticated"}
    assert identity_from_verified_claims(claims).subject == SUBJECT
    for override in ({"role": "service_role"}, {"aud": "other"}, {"sub": "not-a-uuid"}):
        with pytest.raises(AuthenticationError):
            identity_from_verified_claims({**claims, **override})


class Cursor:
    def __init__(self): self.calls = []
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def execute(self, query, params): self.calls.append((query, params))


class Info:
    transaction_status = TransactionStatus.IDLE


class Transaction:
    def __init__(self, conn): self.conn = conn
    def __enter__(self):
        self.conn.entered = True
        self.conn.info.transaction_status = TransactionStatus.INTRANS
    def __exit__(self, *args):
        self.conn.exited = True
        self.conn.info.transaction_status = TransactionStatus.IDLE
        return False


class Connection:
    def __init__(self):
        self.cursor_instance = Cursor()
        self.entered = self.exited = False
        self.info = Info()
    def transaction(self): return Transaction(self)
    def cursor(self): return self.cursor_instance


def test_rls_claim_is_parameterized_and_transaction_local():
    conn = Connection()
    identity = VerifiedIdentity(SUBJECT)
    with recommendation_transaction(conn, identity):
        pass
    query, params = conn.cursor_instance.calls[0]
    assert query == "select set_config('request.jwt.claims', %s, true)"
    assert '"sub": "' + str(SUBJECT) + '"' in params[0]
    assert conn.entered and conn.exited
    assert conn.info.transaction_status == TransactionStatus.IDLE


def test_nested_or_dirty_connection_is_rejected_before_setting_claims():
    conn = Connection()
    conn.info.transaction_status = TransactionStatus.INTRANS
    with pytest.raises(RuntimeError, match="must be idle"):
        with recommendation_transaction(conn, VerifiedIdentity(SUBJECT)):
            pass
    assert conn.cursor_instance.calls == []
