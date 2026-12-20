# Step 4 — Compose the stack

Replace the `docker run` commands of step 1 and the build of step 3 with one
[`compose.yaml`](../catalog-service/compose.yaml) that a new developer runs with one command.

Applies: every lesson of this level, in particular
[`.env` and interpolation](../../01-configuration-and-env-files.md),
[startup order with health checks](../../02-startup-order-and-healthchecks.md), and
[a multi-service application](../../03-a-multi-service-application.md). For networks, see
[user-defined networks](../../../../03-networking-and-storage/02-intermediate/01-user-defined-networks.md).

## Goal

`docker compose up -d --build --wait` starts PostgreSQL, waits until it is healthy, starts the API, waits until **it**
is healthy, and only then returns. The database is unreachable from your machine and from the internet.

## Read the file

| Part of `compose.yaml` | Why |
| --- | --- |
| `build.target: runtime` | Builds the runtime stage of step 3, explicitly |
| `ports: "127.0.0.1:${API_PORT:-8000}:8000"` | Only the API is published, only on localhost, on a port each developer can change |
| `${POSTGRES_PASSWORD:?...}` | No `.env`, no start: a clear error instead of a confusing connection failure |
| `depends_on: db: condition: service_healthy` | The API starts after `pg_isready` succeeds over TCP |
| No `healthcheck:` on `api` | The image's `HEALTHCHECK` from step 3 is used. Compose can override it, but does not need to |
| `networks: data: internal: true` | The `data` network has no route outside Docker. `db` is only on `data`; `api` is on `public` and `data` |
| `deploy.resources.limits.memory` | A leak in one service cannot take the whole laptop down |
| `integration-tests` with `profiles: [test]` | Built from the `test` stage, started only on demand (step 5) |

## Run it

```bash
cd ~/lele-docker/04-docker-compose/02-intermediate/guided-project/catalog-service
cp .env.example .env              # then change the password in .env
docker compose up -d --build --wait
docker compose ps --format 'table {{.Service}}\t{{.Status}}\t{{.Ports}}'
```

```text
 ...
 Container catalog-db-1 Healthy
 Container catalog-api-1 Healthy
SERVICE   STATUS                   PORTS
api       Up 1 second (healthy)    127.0.0.1:8000->8000/tcp
db        Up 4 seconds (healthy)   5432/tcp
```

`db` lists `5432/tcp` without a host address: the port exists inside the network, but nothing is published.

## Use the API

```bash
curl -s localhost:8000/health
curl -s localhost:8000/products
curl -s -X POST localhost:8000/products -H 'Content-Type: application/json' \
  -d '{"name": "LeLe cap", "price": "15.00"}'
curl -s -X POST localhost:8000/products -H 'Content-Type: application/json' \
  -d '{"name": "LeLe cap", "price": "15.001"}'
```

```text
{"status":"ok","version":"1.0.0"}
[{"id":1,"name":"LeLe mug","price":"12.90"},{"id":2,"name":"LeLe sticker pack","price":"4.50"},{"id":3,"name":"LeLe hoodie","price":"49.00"}]
{"id":4,"name":"LeLe cap","price":"15.00"}
{"detail":[{"type":"decimal_max_places","loc":["body","price"],"msg":"Decimal input should have no more than 2 decimal places",...}]}
```

Open `http://localhost:8000/docs` in a browser to try the same requests from the generated documentation.

## Check the boundaries

```bash
docker compose exec api python -c "import socket; print(socket.gethostbyname('db'))"
docker compose exec db wget -qO- -T 3 http://registry-1.docker.io
docker network inspect catalog_data --format '{{.Internal}}'
```

```text
172.19.0.2
wget: bad address 'registry-1.docker.io'
true
```

The API resolves `db`. The database cannot even resolve an internet host name: on an internal network, Docker's DNS
only answers for containers on that network.

## Data survives, until you say otherwise

```bash
docker compose down
docker compose up -d --wait
curl -s localhost:8000/products/4
```

```text
{"id":4,"name":"LeLe cap","price":"15.00"}
```

`docker compose down -v` would delete the `db-data` volume and the cap with it. Leave the stack running for step 5.

Next: [Step 5 — Test the stack](05-test-the-stack.md).
