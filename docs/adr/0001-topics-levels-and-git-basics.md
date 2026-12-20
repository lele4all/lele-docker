---
status: accepted
date: 2026-12-20
decision-makers: LeLe maintainer
---

# 0001 — Topics, levels per topic, and Git basics

## Context and Problem Statement

`lele-docker` is the first technology repository. The ecosystem applies levels `00`–`05` per topic
([ADR-0005](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0005-learning-content-structure.md)),
and Git basics must live inside `lele-docker`
([ADR-0004](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0004-repository-creation-and-implementation-order.md)).
With per-topic levels there is no repository-level `00-prerequisites` folder, so Git needs a precise home.

## Decision Drivers

- Learners meet Docker at work in a predictable order: containers, images, networking and storage, Compose, security.
- The layout convention must stay identical across repositories.
- One maintainer: the topic list must fit the first milestone.

## Considered Options

1. Git in the first topic: `01-containers/00-prerequisites/`.
2. A repository-level `00-prerequisites/` folder for Git, the terminal, and installation.
3. A separate `lele-git` repository.

## Decision Outcome

Chosen option: **1**.

Topics, in order:

| Topic | Levels planned |
| --- | --- |
| `01-containers` | 00–04 |
| `02-images` | 00–04 |
| `03-networking-and-storage` | 00–04 |
| `04-docker-compose` | 00–03 and 05 |
| `05-container-security` | 03–04 |

- `01-containers/00-prerequisites/` covers the terminal, installing Docker, and Git and GitHub basics.
- Git basics are capped at five lessons: repositories and commits, branches and merges, remotes and pull requests,
  a trunk-based workflow, and `.gitignore` with keeping secrets out of Git. Deeper material links to the official
  [Pro Git book](https://git-scm.com/book/en/v2).
- Later topics' `00-prerequisites` only link back to the topics they need.
- Security basics (non-root users, no secrets in images, pinned versions) are taught from level `01` in every topic.
  `05-container-security` adds only the advanced and expert depth.
- Topic and level folders are created with their first lesson; empty placeholders are never committed.

### Consequences

- Good, because the ecosystem layout convention is followed without exceptions.
- Good, because a learner who already knows Git can skip one level folder.
- Bad, because Git is harder to find from outside Docker. The playground learning path links to it directly.
- Revisit if Git material exceeds the five-lesson cap: that is the trigger to propose `lele-git`.
