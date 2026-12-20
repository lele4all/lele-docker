---
status: accepted
date: 2026-12-20
decision-makers: LeLe maintainer
---

# 0003 — Supported learner environments

## Context and Problem Statement

Learners use Linux, Windows, and macOS, on x86-64 and ARM. Docker Desktop is convenient but requires a paid
subscription for larger companies ([license terms](https://docs.docker.com/subscription/desktop-license/)).
Supporting every runtime (Podman, Rancher Desktop, Colima) would multiply testing effort.

## Decision Drivers

- Free and local first.
- Every command must be executed before publication, by one maintainer.

## Considered Options

1. Docker Engine on Linux and WSL2, plus Docker Desktop.
2. Docker Desktop only.
3. Any OCI-compatible runtime.

## Decision Outcome

Chosen option: **1**.

| Platform | Supported setup | Tested |
| --- | --- | --- |
| Linux | Docker Engine | Yes, in CI and by the maintainer |
| Windows | Docker Engine inside WSL2, or Docker Desktop with the WSL2 backend | Yes, by the maintainer |
| macOS | Docker Desktop | Best effort |

- Examples target Docker Engine 29 and Docker Compose v5.
- Base images must publish both `linux/amd64` and `linux/arm64` variants.
- Podman, Rancher Desktop, and Colima may work but are not supported.
- No lesson in this repository needs a cloud account.

### Consequences

- Good, because everyone has a free path, including people at large companies.
- Good, because testing stays within one maintainer's time.
- Bad, because macOS issues may be found by learners first. They are fixed through issues.
