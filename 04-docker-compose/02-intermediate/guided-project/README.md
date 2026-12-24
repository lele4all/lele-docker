# Guided project: LeLe Shop catalog service

Containerize a small product catalog API with PostgreSQL, step by step, until it runs from a clean clone with one
command and proves itself with automated tests. This is the first service of the LeLe Shop, the e-commerce domain that
the other LeLe repositories reuse: `lele-kubernetes` will deploy this same image.

## Problem statement

The LeLe Shop needs a **catalog service**: list products, get one product, and create products. A new developer must be
able to run it, with its database, in under five minutes on Linux, Windows, or macOS, without installing Python or
PostgreSQL. The image must be small, run without root, report its health, and never contain a secret. Every change
must be tested before it can break anyone.

## What you will build

| Endpoint | Result |
| --- | --- |
| `GET /health` | `200` with `{"status": "ok"}` when the database answers, `503` otherwise |
| `GET /products` | All products |
| `GET /products/{id}` | One product, or `404` |
| `POST /products` | Creates a product from `{"name": ..., "price": "12.90"}` and returns `201`, or `422` for invalid input |

The code is in [`catalog-service/`](catalog-service/): about 130 lines of application code and 120 lines of tests, deliberately boring so the
learning stays on Docker. FastAPI handles HTTP, and plain SQL through psycopg 3 handles data
([ADR-0004](../../../docs/adr/0004-guided-project-application-stack.md)).

## Steps

Each step applies one part of what you learned and links back to the lesson.

| # | Step | You apply | Time |
| --- | --- | --- | --- |
| 1 | [Run the database alone](steps/01-run-the-database.md) | Volumes, init scripts (topic `03`) | 30 min |
| 2 | [A naive Dockerfile, measured](steps/02-a-naive-dockerfile.md) | First Dockerfile (topic `02`, level `01`) | 45 min |
| 3 | [A production-ready image](steps/03-a-production-ready-image.md) | Multi-stage, non-root, health check, `.dockerignore` (topic `02`, level `02`) | 60 min |
| 4 | [Compose the stack](steps/04-compose-the-stack.md) | Health checks, `.env`, private networks (this topic) | 60 min |
| 5 | [Test the stack](steps/05-test-the-stack.md) | Test stage, integration tests, smoke test (this topic) | 60 min |
| 6 | [Continuous integration](steps/06-continuous-integration.md) | Build, test, scan, and smoke-test on every change (topic `05`) | 30 min |

Then try the [follow-up challenge](../challenges/02-add-an-orders-service.md): add an orders service on your own.

## How to run

```bash
git clone https://github.com/lele4all/lele-docker.git ~/lele-docker
cd ~/lele-docker/04-docker-compose/02-intermediate/guided-project/catalog-service
cp .env.example .env                         # then change the password in .env
docker compose up -d --build --wait
```

## Expected results

```bash
curl -s localhost:8000/health
curl -s localhost:8000/products/1
docker compose --profile test run --rm integration-tests
```

```text
{"status":"ok","version":"1.0.0"}
{"id":1,"name":"LeLe mug","price":"12.90"}
...
3 passed in 0.16s
```

The interactive API documentation that FastAPI generates is at `http://localhost:8000/docs`.

## Cleanup

```bash
docker compose --profile "*" down -v --rmi local
```

This removes the containers, networks, the database volume, and the images built by the project. Nothing runs in the
cloud, so there is no cost.

## Architecture

### Context

```mermaid
flowchart TB
    developer(["Developer or another LeLe service<br/>[Person / System]"])
    catalog["Catalog service<br/>[Software system]<br/>Lists, gets, and creates products"]
    developer -- "HTTP/JSON on 127.0.0.1:8000" --> catalog
```

### Containers

```mermaid
flowchart LR
    client(["HTTP client"])
    subgraph public ["network: public"]
        api["api<br/>[Container: Python 3.15, FastAPI, Uvicorn]<br/>REST API, runs as UID 10001"]
        tests["integration-tests<br/>[Container: pytest, profile test]"]
    end
    subgraph data ["network: data (internal)"]
        db[("db<br/>[Container: PostgreSQL 18]<br/>products table")]
    end
    volume[("db-data<br/>[Named volume]")]
    client -- "127.0.0.1:8000" --> api
    tests -- "http://api:8000" --> api
    api -- "SQL over TCP, db:5432" --> db
    db --- volume
```

`api` is attached to both networks. `data` is `internal`: the database has no route to the internet and no published
port, so only the API can reach it.

## Engineering Decisions

| Problem | Decision | Alternatives | Trade-offs and reasons |
| --- | --- | --- | --- |
| Application stack | Python 3.15, FastAPI, psycopg 3, plain SQL | Java with Spring Boot, Go; an ORM | Short, readable code keeps the focus on Docker. No ORM keeps the SQL visible. Recorded in ADR-0004 |
| Base image | `python:3.15-slim`, multi-stage | `python:3.15` (full), Alpine, distroless | Slim is 228 MB against 1.74 GB for the full image, keeps glibc (no musl surprises with wheels), and has a shell for debugging. Distroless is smaller but harder to debug for learners |
| Tests in the build | A `test` stage that runs unit tests and is only built when targeted | Tests in CI only, on the host | The same image layers are tested and shipped, and nobody needs Python installed. The stage is skipped by a normal build, so it never slows down or bloats the runtime image |
| Database access | One short connection per request | A connection pool (`psycopg_pool`) | Simple and correct at this scale. A pool is the first change under real load, listed below |
| Schema | An idempotent `init.sql`, run by the postgres image on an empty volume | A migration tool (Alembic, Flyway) | Enough for one table. It cannot change an existing schema, so a migration tool comes with the second schema change |
| Money | `numeric(10, 2)` in SQL, `Decimal` in Python, a JSON string such as `"12.90"` | Floats | Floats cannot represent `12.90` exactly. Strings in JSON avoid rounding in every client |
| Networks | `public` for the API, `internal` `data` network for the database | One default network | The database is unreachable from the host and cannot reach the internet. Costs one extra line per service |
| Configuration | `${VAR:?}` interpolation from an ignored `.env`, `.env.example` committed | `env_file:`, values in `compose.yaml` | Fails before any container starts if a value is missing, and each service gets only the variables it needs |
| Runtime user | UID 10001, numeric, created in the image | Root, `nobody` | Numeric IDs let Kubernetes check `runAsNonRoot`. A dedicated ID does not collide with other images' users |
| pip in the runtime image | Removed | Kept | The runtime never installs packages. Removing pip also removes the HIGH vulnerability that Trivy reports in the `setuptools` copy that pip vendors |

### Limitations and future improvements

- Environment variables carry the database password. Level `03` teaches
  [Compose secrets](../../03-advanced/01-secrets.md), and its
  [challenge](../../03-advanced/challenges/01-take-the-catalog-to-production.md) applies them to this service.
- No pagination, update, or delete on products. They add code, not Docker learning.
- No authentication: the service is only published on `127.0.0.1`. An API gateway handles it in later LeLe projects.
- A connection pool, a migration tool, and structured JSON logs come before any production use.
- Pushing an image to a registry yourself is an advanced lesson. The maintainer publishes this one, as described below.

## Published image

Other LeLe repositories deploy this service from `ghcr.io/lele4all/lele-shop-catalog` instead of copying its code
([ecosystem ADR-0012](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0012-sharing-application-images-between-repositories.md)).
You do not need it for this project: the steps above build the same image locally.

To release a version, the maintainer tags a commit of `main`:

```bash
git switch main && git pull
git tag -a catalog-v1.0.0 -m "catalog service 1.0.0"
git push origin catalog-v1.0.0
```

The [`release-catalog`](../../../.github/workflows/release-catalog.yml) workflow repeats the CI checks, builds the
image for `linux/amd64` and `linux/arm64`, scans and starts both, and publishes the version. Its run summary shows the
exact reference, tag and digest, that consumers pin. A published version never changes: a fix is a new version.

## Interview Talking Points

Use these to present the project in a senior or tech-lead conversation. Each one is a decision, its trade-off, and what
you would change in production.

1. **"I optimized for the developer's first five minutes."** One command from a clean clone, `--wait` so scripts know
   when it is ready, and `${VAR:?}` so a missing password fails fast with a clear message instead of a confusing
   database error.
2. **"The image I test is the image I ship."** Unit tests run inside a `test` build stage that shares the dependency
   layers with the runtime stage, and the integration tests run in a container on the Compose network against the real
   PostgreSQL. A failing unit test fails the build itself.
3. **"I measured before optimizing."** The naive image was 1.74 GB, ran as root, contained the `.env` file with the
   password, and reinstalled every dependency on each code change. The final image is 228 MB, runs as UID 10001, has no
   secrets, and rebuilds in under a second after a code change.
4. **"Defense in depth, sized to the risk."** Non-root user, no pip in the runtime, an internal network for the
   database, ports bound to localhost, memory limits, and a vulnerability scan that blocks fixable HIGH and CRITICAL
   findings. I would add a read-only file system and dropped capabilities next (topic `05-container-security`).
5. **"I know what I would change at scale."** A connection pool, a migration tool, secrets instead of environment
   variables, and readiness probes instead of `depends_on` when this moves to Kubernetes. Each one is listed in the
   Engineering Decisions with its trigger.
6. **"Decisions are written down."** The stack choice is an ADR; the trade-offs above are in the README. A new team
   member can see not only what was built, but why.

Likely follow-ups: Why not Alpine? (musl and pre-built wheels.) How would you deploy it? (Same image, Kubernetes
Deployment with readiness and liveness probes on `/health`, a Secret for the password, and a managed PostgreSQL.)
What happens if the database restarts? (Health turns `503`, the next request reconnects; Kubernetes would stop routing
traffic until it is ready again.)
