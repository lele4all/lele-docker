---
status: accepted
date: 2026-12-20
decision-makers: LeLe maintainer
---

# 0004 — Guided project application stack

## Context and Problem Statement

The first guided project containerizes a small application step by step. The application must be small enough
that learning stays on Docker, and it must seed the shared e-commerce domain
([ADR-0005](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0005-learning-content-structure.md))
so `lele-kubernetes` can deploy it later.

## Considered Options

1. Python with FastAPI.
2. Java with Spring Boot.
3. Go.

## Decision Outcome

Chosen option: **1 — Python with FastAPI**, because the code stays short and readable for beginners,
builds are fast in CI, and `lele-ai` reuses Python later.

- **Service:** the LeLe Shop **catalog service**: list, get, and create products, plus a `/health` endpoint.
- **Data:** PostgreSQL with a named volume, accessed with plain SQL through psycopg 3. No ORM, to keep the code small.
- **Tests:** pytest unit tests in a `test` build stage, and one integration test against the Compose stack.
- **Location:** `04-docker-compose/02-intermediate/guided-project/`.
- Versions (Python, FastAPI, PostgreSQL) are pinned to the current stable releases when the project is written,
  and kept current by Dependabot.

### Consequences

- Good, because the application stays around 200 lines and readers focus on Docker.
- Good, because the service becomes the first bounded context of the integrated e-commerce project.
- Bad, because a compiled-language example (Java, Go) would show a larger multi-stage build saving.
  A short Java or Go comparison exercise in `02-images` covers that lesson.
