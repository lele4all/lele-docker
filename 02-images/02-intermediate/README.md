# 02 — Intermediate

Turn a working image into a good one: fast to rebuild, small, free of secrets, running as a normal user, and able to
tell Docker whether it is healthy. Every lesson improves the same application, the LeLe Shop **catalog API**, written
with FastAPI.

## Learning objectives

By the end of this level you will be able to:

- Order Dockerfile instructions so that code changes rebuild in seconds.
- Keep the build context small and free of secrets with `.dockerignore`.
- Use multi-stage builds to leave build tools and leftovers out of the final image.
- Run containers as a non-root user.
- Add a `HEALTHCHECK` to an image without installing extra tools.

## Expected outcome

You can read any Dockerfile and explain how to make it faster, smaller, and safer, and you have built the
[catalog API image](examples/catalog-api/Dockerfile), a starting point for the guided project in
`04-docker-compose`.

## Prerequisites

[01 — Beginner](../01-beginner/README.md), and
[PID 1 and signals](../../01-containers/03-advanced/01-pid-1-and-signals.md) and
[health checks at runtime](../../01-containers/03-advanced/04-health-checks.md) from `01-containers`.

## Estimated time

5–6 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Build cache and instruction order](01-build-cache.md) | 45 min |
| 2 | [The build context and `.dockerignore`](02-dockerignore.md) | 45 min |
| 3 | [Multi-stage builds](03-multi-stage-builds.md) | 1 h 15 min |
| 4 | [Running as a non-root user](04-non-root-user.md) | 45 min |
| 5 | [`HEALTHCHECK` in the image](05-healthcheck-instruction.md) | 45 min |

Example applications: [`examples/catalog-api`](examples/catalog-api/) (Python, FastAPI) and
[`examples/go-hello`](examples/go-hello/) (Go). Exercises with solutions are in [exercises/](exercises/README.md).
The level ends with a challenge: [optimize a Dockerfile](challenges/01-optimize-a-dockerfile.md).

Images used in this level: `python:3.15-slim`, `golang:1.27-alpine`, and `scratch`. Python packages: FastAPI 0.168.3
and Uvicorn 0.58.0. Commands were run with Docker Engine 29.9 on Linux. Sizes are rounded and can differ by a few MB on
your machine when base images get patches.
