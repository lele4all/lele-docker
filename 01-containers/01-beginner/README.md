# 01 — Beginner

Understand what a container is and manage containers from the command line: run them, look inside them,
follow their lifecycle, and choose the images they start from.

## Learning objectives

By the end of this level you will be able to:

- Explain what a container is, how it differs from a virtual machine, and how it relates to an image.
- Run containers in the foreground, in the background, and interactively.
- List containers, read their logs, and run commands inside them.
- Stop, start, restart, and remove containers, and read their exit codes.
- Pull images by tag and digest, and explain why LeLe never uses `latest`.

## Expected outcome

You can start an nginx web server in a container, open it in your browser, debug it with `docker logs` and
`docker exec`, and remove it cleanly.

## Prerequisites

[00 — Prerequisites](../00-prerequisites/README.md), or a terminal you are comfortable with and Docker installed.

## Estimated time

4–5 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [What is a container?](01-what-is-a-container.md) | 45 min |
| 2 | [Running containers](02-running-containers.md) | 45 min |
| 3 | [Looking inside: `ps`, `logs`, and `exec`](03-ps-logs-and-exec.md) | 45 min |
| 4 | [The container lifecycle](04-container-lifecycle.md) | 45 min |
| 5 | [Pulling images: registries, tags, and digests](05-pulling-images.md) | 45 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

Images used in this level: `alpine:3.25` and `nginx:1.30-alpine`. Commands were run with Docker Engine 29.9 on Linux.
