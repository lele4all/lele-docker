# 02 — Intermediate

Run a multi-service application the way teams do at work: configuration outside the file, services that start in the
right order, separate networks, optional tools, and a fast edit-and-reload loop.

## Learning objectives

By the end of this level you will be able to:

- Configure a Compose project with `.env` files, interpolation, defaults, and required variables.
- Start services in the right order with health checks and `depends_on` conditions, and wait for a healthy stack.
- Read and extend a multi-service `compose.yaml` with a reverse proxy, an API, a database, separate networks, and limits.
- Keep optional services out of the default stack with profiles.
- Develop with `docker compose watch`, so code changes reach the running container without a manual rebuild.

## Expected outcome

You can start the [LeLe Shop stack](shop-stack/README.md) (nginx, a Python API, and PostgreSQL) from a clean clone with
one command, explain every line of its `compose.yaml`, and change its code while it runs.

## Prerequisites

[01 — Beginner](../01-beginner/README.md), and a clone of this repository:

```bash
git clone https://github.com/lele4all/lele-docker.git ~/lele-docker
cd ~/lele-docker/04-docker-compose/02-intermediate/shop-stack
```

## Estimated time

5–6 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Configuration with `.env` files and interpolation](01-configuration-and-env-files.md) | 45 min |
| 2 | [Startup order with health checks](02-startup-order-and-healthchecks.md) | 60 min |
| 3 | [A multi-service application](03-a-multi-service-application.md) | 60 min |
| 4 | [Optional services with profiles](04-profiles.md) | 30 min |
| 5 | [Develop with `watch`](05-develop-with-watch.md) | 45 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).
When you finish, try the [challenge](challenges/01-fix-a-broken-stack.md): no solution is given.

Images used in this level: `alpine:3.25`, `nginx:1.30-alpine`, `postgres:18-alpine`, and `python:3.15-slim`.
Commands were run with Docker Engine 29.9 and Docker Compose 5.7 on Linux.

Next: the guided project, the LeLe Shop catalog service, will be added to this level.
