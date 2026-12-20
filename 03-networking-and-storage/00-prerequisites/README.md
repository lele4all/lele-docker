# 00 — Prerequisites

This topic has no new tools to install. It needs what you learned in [`01-containers`](../../01-containers/README.md):
running containers, reading their logs, and configuring them with environment variables.

## Learning objectives

By the end of this level you will know whether you are ready for [01 — Beginner](../01-beginner/README.md), and which
lesson to review if you are not.

## Expected outcome

You can answer every question in the self-check below without looking anything up.

## Estimated time

15 minutes, plus the time to review any lesson you need.

## Self-check

| # | Can you… | If not, review |
| --- | --- | --- |
| 1 | Run nginx in the background with a name, and remove it with one command? | [Running containers](../../01-containers/01-beginner/02-running-containers.md) |
| 2 | Run a command inside a running container and read its logs? | [`ps`, `logs`, and `exec`](../../01-containers/01-beginner/03-ps-logs-and-exec.md) |
| 3 | Explain why a file written inside a container disappears when the container is removed? | [What is a container?](../../01-containers/01-beginner/01-what-is-a-container.md) |
| 4 | Start PostgreSQL from `postgres:18-alpine` with a password from an environment variable? | [Environment variables](../../01-containers/02-intermediate/01-environment-variables.md) |
| 5 | Print one field of a container's configuration with `docker inspect --format`? | [Inspecting containers](../../01-containers/02-intermediate/04-inspecting-containers.md) |
| 6 | Explain which `prune` commands can delete data? | [Cleaning up](../../01-containers/02-intermediate/05-cleaning-up.md) |

## Exercise

Prove items 1 and 4 on your machine, then clean up.

<details>
<summary>Solution</summary>

```bash
docker run -d --name web nginx:1.30-alpine
docker logs web
docker rm -f web

docker run -d --name shop-db -e POSTGRES_PASSWORD=not-a-real-password postgres:18-alpine
sleep 5                                   # give PostgreSQL time to initialize
docker exec shop-db psql -U postgres -c "select 1;"
docker rm -f -v shop-db
```

`-v` also removes the anonymous volume that the `postgres` image creates for its data. Level `01` explains why
that volume exists and how to give it a name.

</details>

## Your environment

The commands are the same on Linux, on Windows with WSL2, and on macOS. Where Docker Desktop behaves differently,
the lesson says so. Commands were run with Docker Engine 29.9 on Linux.
