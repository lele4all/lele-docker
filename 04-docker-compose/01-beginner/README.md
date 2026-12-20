# 01 — Beginner

Replace long `docker run` commands with one file. Describe services in `compose.yaml`, start and stop them together,
let them find each other by name, keep their data in volumes, and build your own images with Compose.

## Learning objectives

By the end of this level you will be able to:

- Explain what Compose adds to the Docker CLI and when to use it.
- Write a `compose.yaml` with services, images, ports, environment variables, and restart policies.
- Use the everyday Compose commands: `up`, `ps`, `logs`, `exec`, `run`, `stop`, `start`, and `down`.
- Connect services by service name and keep data in a named volume.
- Build an image from a Dockerfile with Compose and rebuild it after a change.

## Expected outcome

You can start a web server and a PostgreSQL database from one `compose.yaml`, connect to the database by its service
name, keep its data across restarts, and remove everything with one command.

## Prerequisites

[00 — Prerequisites](../00-prerequisites/README.md).

## Estimated time

4–5 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Why Compose?](01-why-compose.md) | 30 min |
| 2 | [The `compose.yaml` file](02-the-compose-file.md) | 45 min |
| 3 | [Everyday Compose commands](03-everyday-commands.md) | 45 min |
| 4 | [Services, networks, and volumes](04-services-networks-and-volumes.md) | 60 min |
| 5 | [Building images with Compose](05-building-images.md) | 45 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

Images used in this level: `alpine:3.25`, `nginx:1.30-alpine`, and `postgres:18-alpine`. Commands were run with
Docker Engine 29.9 and Docker Compose 5.7 on Linux.
