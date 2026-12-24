# 04 — Docker Compose

Describe a whole application (web server, API, database, one-off jobs) in one file, and start, stop, and rebuild it
with one command. Compose is how most teams run containers on a laptop and in CI, and it is the bridge to
orchestrators such as Kubernetes.

## Levels

| Level | You will be able to | Estimated time |
| --- | --- | --- |
| [00 — Prerequisites](00-prerequisites/README.md) | Check your Compose installation and read and write YAML | 1–2 h |
| [01 — Beginner](01-beginner/README.md) | Write a `compose.yaml`, run several services together, and build images with Compose | 4–5 h |
| [02 — Intermediate](02-intermediate/README.md) | Configure, order, and develop a multi-service application, then deliver the guided project | 10–11 h |
| [03 — Advanced](03-advanced/README.md) | Handle secrets, separate development from production, and release and roll back on one server | 4–5 h |
| [Interview preparation](interview/README.md) | Answer common interview questions about Compose and explain your reasoning | 1 h |

The guided project, the [LeLe Shop catalog service](02-intermediate/guided-project/README.md) with PostgreSQL, is part
of level `02` ([ADR-0004](../docs/adr/0004-guided-project-application-stack.md)). Level `05-real-world-projects` comes
after the first milestone. This topic has no `04-expert` level.

## How to use this topic

- Compose builds on everything before it: containers, images, networks, and volumes. If a word in a lesson is new,
  go back to the topic that teaches it (see [00 — Prerequisites](00-prerequisites/README.md)).
- Type the files yourself instead of copying them. YAML indentation mistakes are part of learning.
- Each lesson ends with an exercise. Try it before you open the solution.
