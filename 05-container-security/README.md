# 05 — Container Security

Go beyond the security basics and harden containers the way production platforms expect: reduce what root can do,
filter what the kernel accepts, make the file system read-only, and find known vulnerabilities and leaked secrets
before attackers do.

Security basics (non-root users, no secrets in images, pinned versions) are taught from level `01` in every topic.
This topic adds only the advanced and expert depth ([ADR-0001](../docs/adr/0001-topics-levels-and-git-basics.md)),
so it starts at level `03`.

## Levels

| Level | You will be able to | Estimated time |
| --- | --- | --- |
| [03 — Advanced](03-advanced/README.md) | Run containers with least privilege, filter system calls, and scan images with Trivy | 5–6 h |
| [Interview preparation](interview/README.md) | Answer common interview questions about container security and explain your reasoning | 1–2 h |

Level `04-expert` (container threat modeling, image signing, and supply-chain security) is planned after the first
milestone. This topic has no `05-real-world-projects` level.

## Prerequisites

- Topic [01 — Containers](../01-containers/README.md), levels `00` to `03`.
- Topics `02-images`, `03-networking-and-storage`, and `04-docker-compose`, levels `01` and `02`, are recommended.
  The lessons here run images with `docker run` and build only throwaway images, so they can be followed without them.

## How to use this topic

- Run every command on a machine you own. Some lessons show how an attacker abuses a weak configuration.
- Type the commands yourself instead of copying them. Mistakes are part of learning.
- Each lesson ends with an exercise. Try it before you open the solution.
