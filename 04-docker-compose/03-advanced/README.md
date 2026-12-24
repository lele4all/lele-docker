# 03 — Advanced

Take a Compose stack from "works on my laptop" to something you can defend in a production review: passwords that are
not environment variables, one set of files for development and production, and releases you can roll back.

## Learning objectives

By the end of this level you will be able to:

- Give a password to a container as a file with Compose secrets, rotate it, and say what secrets do **not** protect.
- Split a stack into a shared base, a development file, and a production file, and predict how Compose merges them.
- Run a hardened production configuration on one server, release a new version, and roll back.
- Explain where Compose stops being enough and an orchestrator starts.

## Expected outcome

You can run the [LeLe Shop stack](shop-stack/README.md) in development and production mode from the same folder, prove
that its password is in no environment variable, and recover from a bad release with one command.

## Prerequisites

[02 — Intermediate](../02-intermediate/README.md), and a clone of this repository in `~/lele-docker`. Lesson 3 uses
[log rotation](../../01-containers/03-advanced/03-logging-drivers.md) and
[container hardening](../../05-container-security/03-advanced/README.md) without explaining them again.

## Estimated time

4–5 hours, plus 2–3 hours for the challenge.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Secrets as files](01-secrets.md) | 60 min |
| 2 | [One stack, several environments](02-development-and-production-files.md) | 60 min |
| 3 | [Release and roll back on one server](03-release-and-roll-back.md) | 60 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).
When you finish, try the [challenge](challenges/01-take-the-catalog-to-production.md): no solution is given.

Images used in this level: `nginx:1.30-alpine`, `postgres:18-alpine`, and `python:3.15-slim`.
Commands were run with Docker Engine 29.10 and Docker Compose 5.8 on Linux. Everything runs locally, at no cost.
