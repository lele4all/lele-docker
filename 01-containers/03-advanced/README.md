# 03 — Advanced

Make containers behave well in production: stop cleanly when asked, keep their logs from filling the disk, and tell
the platform whether they are actually working, not just running.

## Learning objectives

By the end of this level you will be able to:

- Explain why PID 1 is special in a container, and fix signal handling and zombie processes with `exec` and `--init`.
- Make a container shut down gracefully, and tune the stop signal and the stop timeout.
- Choose a logging driver and configure log rotation per container and for the whole Engine.
- Add a health check at runtime and read its status, and explain what acts on it and what does not.

## Expected outcome

You can take a container that takes 10 seconds to stop, fills the disk with logs, and reports "Up" while it returns
errors, and turn it into one that stops in under a second, rotates its logs, and reports `unhealthy` when it is broken.

## Prerequisites

[02 — Intermediate](../02-intermediate/README.md). Lesson 4 of [01 — Beginner](../01-beginner/04-container-lifecycle.md)
(exit codes `137` and `143`) is used throughout.

## Estimated time

4–5 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [PID 1 and signals](01-pid-1-and-signals.md) | 1 h |
| 2 | [Graceful shutdown](02-graceful-shutdown.md) | 1 h |
| 3 | [Logging drivers and log rotation](03-logging-drivers.md) | 45 min |
| 4 | [Health checks at runtime](04-health-checks.md) | 45 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).
When you finish, try the [challenge](challenges/01-production-ready-container.md): no solution is given.

Images used in this level: `alpine:3.25` and `nginx:1.30-alpine`. Commands were run with Docker Engine 29.9 on Linux.
Writing health checks into images with the `HEALTHCHECK` instruction is covered in `02-images`.
