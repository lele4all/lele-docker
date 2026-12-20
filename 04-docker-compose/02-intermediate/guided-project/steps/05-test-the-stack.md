# Step 5 — Test the stack

Unit tests prove the code. They cannot prove that the image starts, that the API reaches PostgreSQL over the network,
or that a product really lands in a table. Those need tests against the running stack.

Applies: [startup order and `up --wait`](../../02-startup-order-and-healthchecks.md) and
[profiles](../../04-profiles.md).

## Goal

Three levels of tests, each one fast enough to run on every change:

| Level | What it proves | Where it runs | Command |
| --- | --- | --- | --- |
| Unit | The API logic, with an in-memory repository | `test` build stage | `docker build --target test .` |
| Integration | The API, PostgreSQL, the network, and the schema together | A container on the Compose network | `docker compose --profile test run --rm integration-tests` |
| Smoke | A clean start works and reports healthy | Your machine or CI | `up --wait`, `curl /health`, `down -v` |

## Unit tests: a fake instead of a database

[`tests/unit/test_api.py`](../catalog-service/tests/unit/test_api.py) replaces the real repository with an
`InMemoryProductRepository` through FastAPI's `dependency_overrides`. This works because the API depends on the
`ProductRepository` **protocol** in [`app/repository.py`](../catalog-service/app/repository.py), not on PostgreSQL:
the dependency inversion principle, used for testability. The nine tests run in under a second during the build, as
you saw in step 3.

## Integration tests: from inside the network

[`tests/integration/test_stack.py`](../catalog-service/tests/integration/test_stack.py) calls the real API at
`BASE_URL`. The `integration-tests` service runs it from the `test` image, on the `public` network, with
`BASE_URL=http://api:8000`, and waits until `api` is healthy:

```bash
cd ~/lele-docker/04-docker-compose/02-intermediate/guided-project/catalog-service
docker compose --profile test run --rm --build integration-tests
```

```text
 ...
...                                                                      [100%]
3 passed in 0.16s
```

Running the tests in a container means CI needs nothing but Docker, and the tests reach the API exactly as another
service on the network would. Each test creates its own uniquely named product, so the tests can run again on the same
database without failing.

## Smoke test: the five-minute promise

The smoke test repeats what a new developer does on day one, from an empty state:

```bash
docker compose --profile "*" down -v
docker compose up -d --wait && curl -sf localhost:8000/health && docker compose down -v
echo " smoke test exit code: $?"
```

```text
 ...
{"status":"ok","version":"1.0.0"}
 ...
 smoke test exit code: 0
```

`curl -f` turns an HTTP error into a non-zero exit code, and `&&` stops at the first failure. Every command returns an
exit code that a CI system can act on, which is the subject of the next step.

## The complete check, in order

```bash
docker build --target test -t lele-catalog-service:test .          # unit tests
docker compose up -d --build --wait                                 # build and start
docker compose --profile test run --rm integration-tests            # integration tests
curl -sf localhost:8000/health                                      # smoke
docker compose --profile "*" down -v                                # leave nothing behind
```

If all five commands succeed, the project works from a clean clone. You have finished the guided project: go back to
the [project README](../README.md) for the Engineering Decisions and the Interview Talking Points, and present the
project out loud once, as if in an interview.

Next: the [follow-up challenge](../../challenges/02-add-an-orders-service.md).
