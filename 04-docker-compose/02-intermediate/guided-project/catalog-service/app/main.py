"""LeLe Shop catalog service: list, get, and create products, plus a health endpoint."""

import os
from decimal import Decimal
from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.repository import PostgresProductRepository, ProductRepository, conninfo_from_env

APP_VERSION = os.environ.get("APP_VERSION", "dev")

app = FastAPI(title="LeLe Shop catalog service", version=APP_VERSION)


class ProductIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    # Money is never a float: Decimal keeps 12.90 exact, and JSON carries it as the string "12.90".
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)


class Product(BaseModel):
    id: int
    name: str
    price: Decimal


def get_repository() -> ProductRepository:
    return PostgresProductRepository(conninfo_from_env())


Repository = Annotated[ProductRepository, Depends(get_repository)]


@app.get("/health")
def health(repository: Repository):
    try:
        repository.ping()
    except psycopg.Error:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "unavailable", "version": APP_VERSION},
        )
    return {"status": "ok", "version": APP_VERSION}


@app.get("/products")
def list_products(repository: Repository) -> list[Product]:
    return repository.list()


@app.get("/products/{product_id}")
def get_product(product_id: int, repository: Repository) -> Product:
    product = repository.get(product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="product not found")
    return product


@app.post("/products", status_code=status.HTTP_201_CREATED)
def create_product(product: ProductIn, repository: Repository) -> Product:
    return repository.create(product.name, product.price)
