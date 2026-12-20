# Challenge: add an orders service

The LeLe Shop can list products, but nobody can buy them. Add a second service, **orders**, next to the
[catalog service](../guided-project/README.md), using only the requirements below. This is the work a team lead would
hand you as a ticket.

## Requirements

### The service

1. `POST /orders` accepts `{"product_id": 1, "quantity": 2}` and returns `201` with the order: its ID, the product ID,
   the quantity, the **unit price at the time of the order**, and the total.
2. `GET /orders/{id}` returns one order, or `404`.
3. `GET /health` returns `200` only when the service can reach its own database.
4. Before it stores an order, the service asks the **catalog service** for the product over HTTP. An unknown product
   returns `422`. If the catalog is unavailable, it returns `503` and stores nothing.
5. Use any language you like. Python with FastAPI lets you reuse what the catalog does.

### The containers

1. The orders service has **its own PostgreSQL database** in its own container and volume. It never connects to the
   catalog's database: services own their data.
2. Its image follows every rule of the guided project's step 3: slim multi-stage build, a `test` stage with unit tests,
   a non-root numeric user, a `HEALTHCHECK`, a `.dockerignore`, and no secrets.
3. Both services run from one Compose project. Choose, and justify in writing, whether that is one `compose.yaml` or
   several files combined with `include:`.
4. Networks follow least privilege: each database is reachable only by its own service, and the orders service can
   reach the catalog API.
5. Only the two APIs are published, on `127.0.0.1`.

## Acceptance criteria

- From a clean clone with a `.env` per the `.env.example`, `docker compose up -d --build --wait` exits with `0`.
- `POST /orders` for product `1`, quantity `2`, returns `201` with the total `25.80`.
- `POST /orders` for product `999` returns `422`.
- With the catalog stopped (`docker compose stop <catalog service>`), `POST /orders` returns `503`, and the orders
  table has no new row.
- An integration test, run with `docker compose --profile test run --rm <service>`, covers the three cases above.
- From the orders database container, the catalog database host name does not resolve.
- `docker compose --profile "*" down -v` leaves no containers, networks, or volumes behind.

## Deliverables

- The code, Dockerfile, and Compose changes.
- A short **Engineering Decisions** table, like the guided project's, with at least: how the services talk to each
  other, why each has its own database, and what happens when the catalog is down.
- Three **Interview Talking Points** about your design.

No solution is provided. Share your design in
[Discussions](https://github.com/lele4all/lele-playground/discussions) if you want feedback.
