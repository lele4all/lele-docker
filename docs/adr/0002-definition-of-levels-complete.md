---
status: accepted
date: 2026-12-20
decision-makers: LeLe maintainer
---

# 0002 — Definition of "levels 00–02 complete"

## Context and Problem Statement

A new technology repository starts only when the previous one has levels `00`–`02` complete
([ADR-0004](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0004-repository-creation-and-implementation-order.md)).
With levels per topic, and topics that skip levels, "complete" needs a testable definition.

## Decision Outcome

Levels `00`–`02` are complete when **every topic that plans those levels in [ADR-0001](0001-topics-levels-and-git-basics.md) has them published**, and:

- Each level has a `README.md` with learning objectives, expected outcomes, and estimated time.
- Each lesson has an explanation, a runnable example, and an exercise with a solution.
- Each of those topics has an `interview/` folder.
- The guided project in `04-docker-compose/02-intermediate/` runs from a clean clone and passes its checks.
- The `docs-quality` and `containers` workflows are green on `main`.

`05-container-security` starts at level `03`, so it does not block the milestone.
Reaching this state closes the LeLe first milestone, which opens external pull requests
([ADR-0008](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0008-contribution-model.md)).

### Consequences

- Good, because the milestone can be checked against a list instead of judged.
- Bad, because advanced security content waits until after the milestone. Basics are still taught from level `01`.
