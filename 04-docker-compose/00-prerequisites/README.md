# 00 — Prerequisites

Compose runs containers, builds images, and connects them with networks and volumes. This level tells you which earlier
lessons you need, checks that Compose is installed, and teaches the YAML you will write in every `compose.yaml`.

## Learning objectives

By the end of this level you will be able to:

- Say which earlier lessons Compose builds on, and revisit the ones you are unsure about.
- Check that Docker Compose v5 is installed and explain why the command is `docker compose`, not `docker-compose`.
- Read and write YAML maps, lists, and strings, and avoid the type surprises that break Compose files.

## Expected outcome

`docker compose version` prints v5, and you can write a small YAML file that `docker compose config` accepts and
prints back exactly as you meant it.

## What you should already know

From topic `01-containers`:

| You need | Where it is taught |
| --- | --- |
| The terminal, Git, and Docker installed | [01-containers, level 00](../../01-containers/00-prerequisites/README.md) |
| Running containers, ports, `logs`, and `exec` | [01-containers, level 01](../../01-containers/01-beginner/README.md) |
| Environment variables, env files, restart policies, resource limits | [01-containers, level 02](../../01-containers/02-intermediate/README.md) |
| Health checks at runtime | [01-containers, level 03, lesson 4](../../01-containers/03-advanced/04-health-checks.md) |

From topics `02-images` and `03-networking-and-storage`, the basics are enough:

| You need | Where it is taught |
| --- | --- |
| What a Dockerfile is and how `docker build` uses it | [02-images, level 01](../../02-images/01-beginner/README.md) |
| Named volumes and bind mounts | [03-networking-and-storage, level 01](../../03-networking-and-storage/01-beginner/README.md) |
| How containers reach each other by name on a user-defined network | [03-networking-and-storage, level 02](../../03-networking-and-storage/02-intermediate/README.md) |

Each Compose lesson recalls what it uses, so you can also learn those topics in parallel.

## Estimated time

1–2 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Check your Compose setup](01-check-your-setup.md) | 20 min |
| 2 | [YAML for Compose files](02-yaml-basics.md) | 45 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

Images used in this level: `alpine:3.25`. Commands were run with Docker Engine 29.9 and Docker Compose 5.7 on Linux.
