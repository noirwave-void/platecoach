"""Recommender-only transaction-local RLS claims; caller must use restricted DB credentials."""
from __future__ import annotations

import json
from contextlib import contextmanager
from typing import Iterator, Protocol

from psycopg.pq import TransactionStatus

from .auth import VerifiedIdentity


class CursorLike(Protocol):
    def execute(self, query: str, params: tuple[str, ...]) -> object: ...


class ConnectionInfoLike(Protocol):
    transaction_status: TransactionStatus


class ConnectionLike(Protocol):
    info: ConnectionInfoLike
    def transaction(self): ...
    def cursor(self): ...


@contextmanager
def recommendation_transaction(connection: ConnectionLike, identity: VerifiedIdentity) -> Iterator[ConnectionLike]:
    """Require a clean checkout and set claims only inside an outer transaction."""
    if connection.info.transaction_status != TransactionStatus.IDLE:
        raise RuntimeError("Recommendation connection must be idle before setting identity claims.")
    claims = json.dumps({"sub": str(identity.subject), "role": "authenticated", "aud": "authenticated"})
    with connection.transaction():
        with connection.cursor() as cursor:
            cursor.execute("select set_config('request.jwt.claims', %s, true)", (claims,))
        yield connection
    if connection.info.transaction_status != TransactionStatus.IDLE:
        raise RuntimeError("Recommendation transaction did not return the connection to idle state.")
