---
status: accepted
date: 2026-12-20
decision-makers: LeLe maintainer
---

# 0005 — Container CI checks and image scanning

## Context and Problem Statement

Every example must keep working as Docker, base images, and dependencies change. CI must catch broken examples,
insecure images, and supply-chain risks without making documentation pull requests slow.

## Decision Drivers

- Free GitHub Actions minutes for public repositories.
- Supply-chain safety: the `trivy-action` GitHub Action was compromised in March 2026
  ([GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)).
- Industry relevance for learners preparing for interviews.

## Considered Options for the image scanner

1. Trivy CLI, installed at a pinned version with checksum verification.
2. Grype.
3. Docker Scout (needs a Docker account in CI).

## Decision Outcome

Chosen option: **1 — Trivy CLI**, because it is the most widely used scanner in industry.
It is installed directly, not through a third-party action.

Two workflows run in this repository:

| Workflow | Checks | Runs on |
| --- | --- | --- |
| `docs-quality` | Markdown lint and link check, shared from the organization `.github` repository | Every pull request, push, and weekly |
| `containers` | hadolint on every Dockerfile, `docker compose config` on every Compose file | Changes to container files |

When the guided project lands, `containers` gains these jobs for the project:

- Build with Docker Buildx and the GitHub Actions cache.
- Run unit tests in the `test` build stage, then the integration test.
- Smoke test: `docker compose up --wait`, request `/health`, `docker compose down -v`.
- Scan the image with Trivy, failing on CRITICAL or HIGH vulnerabilities that have a fix. Also run weekly.
- Dependabot for Docker base images and Python packages.

Rules for every workflow:

- Third-party actions and tool images are pinned by commit SHA or image digest.
- `permissions` default to `contents: read`.
- No image is pushed to a registry before the advanced levels.

### Consequences

- Good, because documentation-only pull requests run only the fast docs jobs.
- Good, because the supply-chain incident becomes a real case study for `02-images` level `03`.
- Bad, because pinned tools need manual or Dependabot updates. Dependabot covers actions; tool versions are
  reviewed quarterly.
