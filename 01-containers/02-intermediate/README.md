# 02 — Intermediate

Use containers the way you will at work: configure them without rebuilding, keep them running, stop one container
from starving the others, find any detail about them, and keep your machine clean.

## Learning objectives

By the end of this level you will be able to:

- Configure a container with environment variables and env files, without leaking real secrets.
- Choose a restart policy and explain what each one does.
- Limit memory, CPU, and processes, and recognize an out-of-memory kill.
- Find any detail about a container with `docker inspect` and Go templates.
- Reclaim disk space safely with `prune` commands.

## Expected outcome

You can run PostgreSQL in a container configured from an env file, with a restart policy and resource limits,
inspect its configuration, and clean up everything it left behind.

## Prerequisites

[01 — Beginner](../01-beginner/README.md).

## Estimated time

4–5 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Configuration with environment variables](01-environment-variables.md) | 45 min |
| 2 | [Restart policies](02-restart-policies.md) | 30 min |
| 3 | [Resource limits](03-resource-limits.md) | 45 min |
| 4 | [Inspecting containers](04-inspecting-containers.md) | 45 min |
| 5 | [Cleaning up](05-cleaning-up.md) | 30 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).
When you finish, try the [challenge](challenges/01-debug-a-failing-container.md): no solution is given.

Images used in this level: `alpine:3.25`, `nginx:1.30-alpine`, and `postgres:18-alpine`. Commands were run with
Docker Engine 29.9 on Linux.
