"""LeLe Shop catalog API: a small FastAPI service used to practice building images.

Products live in memory. The guided project in 04-docker-compose stores them in PostgreSQL.
"""

import os

from fastapi import FastAPI, HTTPException

app = FastAPI(title="LeLe Shop catalog")

PRODUCTS = {
    1: {"id": 1, "name": "LeLe mug", "price": 12.5},
    2: {"id": 2, "name": "LeLe t-shirt", "price": 20.0},
    3: {"id": 3, "name": "LeLe sticker pack", "price": 4.0},
}


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": os.environ.get("APP_VERSION", "dev")}


@app.get("/products")
def list_products() -> list[dict]:
    return list(PRODUCTS.values())


@app.get("/products/{product_id}")
def get_product(product_id: int) -> dict:
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="product not found")
    return PRODUCTS[product_id]
