# 02 — Intermediate

Connect several containers the way real applications do, and protect their data: private networks, name-based
service discovery, and backups that you have actually restored.

## Learning objectives

By the end of this level you will be able to:

- Explain the default `bridge`, `host`, and `none` networks, and why user-defined networks are better.
- Create networks, connect and disconnect containers, and isolate groups of containers from each other.
- Connect containers by name through Docker's embedded DNS, on the container port, without publishing ports.
- Explain what `localhost` means inside a container, and reach a service on the host.
- Back up and restore a volume with a temporary container, and a PostgreSQL database with `pg_dump`.

## Expected outcome

You can run PostgreSQL on a private network, reach it by name from another container without publishing its port,
back it up while it runs, and prove the backup by restoring it into a fresh container.

## Prerequisites

[01 — Beginner](../01-beginner/README.md).

## Estimated time

3–4 hours, plus the challenge.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [User-defined networks](01-user-defined-networks.md) | 1 h |
| 2 | [Service discovery with Docker DNS](02-service-discovery.md) | 1 h |
| 3 | [Backing up and restoring volumes](03-backup-and-restore.md) | 1 h |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).
When you finish, try the [challenge](challenges/01-isolate-and-back-up-the-shop-database.md): no solution is given.

Images used in this level: `alpine:3.25`, `nginx:1.30-alpine`, and `postgres:18-alpine`. Commands were run with
Docker Engine 29.9 on Linux.
