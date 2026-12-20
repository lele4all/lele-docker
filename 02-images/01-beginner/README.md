# 01 — Beginner

Build your own images: write a Dockerfile, understand the layers it produces, give your images meaningful versions,
and use the instructions you will meet in almost every Dockerfile.

## Learning objectives

By the end of this level you will be able to:

- Write a Dockerfile for a small application, build it, and run it.
- Explain how instructions become layers, read them with `docker history`, and avoid layers that waste space.
- Tag images with versions and explain how tags relate to image IDs.
- Use `ARG`, `ENV`, `LABEL`, `EXPOSE`, `ENTRYPOINT`, and `CMD`, and choose the exec form for commands.

## Expected outcome

You can containerize a small Python web service, run it on your machine, and explain every line of its Dockerfile.

## Prerequisites

[00 — Prerequisites](../00-prerequisites/README.md).

## Estimated time

4–5 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Your first Dockerfile](01-first-dockerfile.md) | 1 h |
| 2 | [Images are layers](02-layers.md) | 1 h |
| 3 | [Tags and versions](03-tags-and-versions.md) | 45 min |
| 4 | [Dockerfile instructions you will use every day](04-dockerfile-instructions.md) | 1 h |

Example applications: [`examples/hello-web`](examples/hello-web/) and [`examples/greeter`](examples/greeter/).
Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

Images used in this level: `python:3.15-slim` and `alpine:3.25`. Commands were run with Docker Engine 29.9 on Linux.
