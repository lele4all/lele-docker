"""Unit tests: the API with an in-memory repository. No database, no network, runs during docker build."""

from decimal import Decimal

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.main import app, get_repository


class InMemoryProductRepository:
    def __init__(self) -> None:
        self.products: dict[int, dict] = {}
        self.healthy = True

    def ping(self) -> None:
        if not self.healthy:
            raise psycopg.OperationalError("database is down")

    def list(self) -> list[dict]:
        return list(self.products.values())

    def get(self, product_id: int) -> dict | None:
        return self.products.get(product_id)

    def create(self, name: str, price: Decimal) -> dict:
        product = {"id": len(self.products) + 1, "name": name, "price": price}
        self.products[product["id"]] = product
        return product


@pytest.fixture
def repository():
    return InMemoryProductRepository()


@pytest.fixture
def client(repository):
    app.dependency_overrides[get_repository] = lambda: repository
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health_is_ok_when_the_database_answers(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_health_is_503_when_the_database_is_down(client, repository):
    repository.healthy = False
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["status"] == "unavailable"


def test_create_then_get_a_product(client):
    created = client.post("/products", json={"name": "LeLe mug", "price": "12.90"})
    assert created.status_code == 201
    assert created.json() == {"id": 1, "name": "LeLe mug", "price": "12.90"}

    fetched = client.get("/products/1")
    assert fetched.status_code == 200
    assert fetched.json() == created.json()


def test_list_products(client):
    client.post("/products", json={"name": "LeLe mug", "price": "12.90"})
    client.post("/products", json={"name": "LeLe hoodie", "price": "49.00"})
    names = [product["name"] for product in client.get("/products").json()]
    assert names == ["LeLe mug", "LeLe hoodie"]


def test_unknown_product_is_404(client):
    response = client.get("/products/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "product not found"}


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "", "price": "1.00"},
        {"name": "LeLe mug", "price": "0"},
        {"name": "LeLe mug", "price": "1.999"},
        {"name": "LeLe mug"},
    ],
)
def test_invalid_products_are_rejected(client, payload):
    assert client.post("/products", json=payload).status_code == 422
