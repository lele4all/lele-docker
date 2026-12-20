"""Integration test: the real service and PostgreSQL, started with Docker Compose.

Run with: docker compose --profile test run --rm integration-tests
"""

import os
import uuid

import httpx2 as httpx

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")


def test_health_reaches_the_database():
    response = httpx.get(f"{BASE_URL}/health", timeout=5)
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_seed_data_is_present():
    names = [product["name"] for product in httpx.get(f"{BASE_URL}/products", timeout=5).json()]
    assert "LeLe mug" in names


def test_a_created_product_is_stored_in_postgresql():
    name = f"Integration test product {uuid.uuid4().hex[:8]}"
    created = httpx.post(f"{BASE_URL}/products", json={"name": name, "price": "9.99"}, timeout=5)
    assert created.status_code == 201
    product_id = created.json()["id"]

    fetched = httpx.get(f"{BASE_URL}/products/{product_id}", timeout=5)
    assert fetched.status_code == 200
    assert fetched.json() == {"id": product_id, "name": name, "price": "9.99"}
