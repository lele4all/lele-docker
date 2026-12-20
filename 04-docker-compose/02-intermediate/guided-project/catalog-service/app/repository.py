"""Data access for products: plain SQL through psycopg 3, no ORM.

The API depends on the ProductRepository protocol, not on PostgreSQL, so unit tests can replace it
with an in-memory fake.
"""

import os
from decimal import Decimal
from typing import Protocol

import psycopg
from psycopg.rows import dict_row


class ProductRepository(Protocol):
    def ping(self) -> None: ...

    def list(self) -> list[dict]: ...

    def get(self, product_id: int) -> dict | None: ...

    def create(self, name: str, price: Decimal) -> dict: ...


def conninfo_from_env() -> str:
    """Build a connection string from the same variables the postgres image uses."""
    return psycopg.conninfo.make_conninfo(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=2,
    )


class PostgresProductRepository:
    """One short connection per call: simple and enough for this project (see Engineering Decisions)."""

    def __init__(self, conninfo: str) -> None:
        self._conninfo = conninfo

    def _connect(self) -> psycopg.Connection:
        return psycopg.connect(self._conninfo, row_factory=dict_row)

    def ping(self) -> None:
        with self._connect() as conn:
            conn.execute("select 1")

    def list(self) -> list[dict]:
        with self._connect() as conn:
            return conn.execute("select id, name, price from products order by id").fetchall()

    def get(self, product_id: int) -> dict | None:
        with self._connect() as conn:
            return conn.execute(
                "select id, name, price from products where id = %s", (product_id,)
            ).fetchone()

    def create(self, name: str, price: Decimal) -> dict:
        with self._connect() as conn:
            return conn.execute(
                "insert into products (name, price) values (%s, %s) returning id, name, price",
                (name, price),
            ).fetchone()
