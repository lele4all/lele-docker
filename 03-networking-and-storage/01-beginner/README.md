# 01 — Beginner

Reach a container from your machine, and keep its data when the container is gone: publish ports, store data in
volumes, and share files with bind mounts.

## Learning objectives

By the end of this level you will be able to:

- Publish a container port on your machine, and restrict it to `127.0.0.1`.
- Debug a published port that does not answer.
- Keep data in named volumes across container replacements, and explain what removes a volume.
- Share files and configuration with bind mounts, read-only when possible, without `root`-owned leftovers.
- Choose between a volume and a bind mount for a given job.

## Expected outcome

You can run PostgreSQL with its data in a named volume, replace the container without losing a row, and serve a
page from your own folder with nginx, reachable only from your machine.

## Prerequisites

[00 — Prerequisites](../00-prerequisites/README.md).

## Estimated time

3–4 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Publishing ports](01-publishing-ports.md) | 45 min |
| 2 | [Volumes](02-volumes.md) | 1 h |
| 3 | [Bind mounts](03-bind-mounts.md) | 45 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

Images used in this level: `alpine:3.25`, `nginx:1.30-alpine`, and `postgres:18-alpine`. Commands were run with
Docker Engine 29.9 on Linux.
