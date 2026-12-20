# Step 6 — Continuous integration

Step 5 ended with five commands that prove the project works. A machine should run them on every change, so nobody
has to remember. This step reads the CI job that does it in this repository.

Applies: everything so far, plus
[scanning images with Trivy](../../../../05-container-security/03-advanced/05-scanning-images-with-trivy.md).

## Goal

Understand every step of the `catalog-service` job in
[`.github/workflows/containers.yml`](../../../../.github/workflows/containers.yml), and why it is ordered the way it is.

## When it runs

The `containers` workflow runs on pull requests and pushes to `main` that change a Dockerfile, a Compose file, or any
file of the catalog service, and every Monday. The weekly run matters: an image that has not changed in months can
still gain new known vulnerabilities, because the vulnerability databases change.

## The job, step by step

| Step | Command | Fails when |
| --- | --- | --- |
| Unit tests | Build the `test` target with Buildx | A unit test fails, or the build breaks |
| Build the runtime image | Build the `runtime` target, reusing the cached layers | The image cannot be built |
| Start the stack | `cp .env.example .env`, then `docker compose up -d --wait` | A service does not become healthy within 120 s |
| Integration tests | `docker compose --profile test run --rm integration-tests` | An integration test fails |
| Smoke test | `curl -sSf http://127.0.0.1:8000/health` | `/health` is not `200` |
| Show logs on failure | `docker compose logs`, only `if: failure()` | Never: it only helps you debug |
| Stop the stack | `docker compose --profile "*" down -v`, `if: always()` | Never: it always cleans up |
| Install Trivy | Download a pinned version and **verify its SHA-256** | The download does not match the expected checksum |
| Scan the image | `trivy image --severity CRITICAL,HIGH --ignore-unfixed --exit-code 1` | A CRITICAL or HIGH vulnerability with an available fix |

Four decisions are worth explaining in an interview:

- **Fast feedback first.** Unit tests run before anything starts, so a simple mistake fails in seconds, not minutes.
- **Build once, test what ships.** Both targets share the Buildx cache (`type=gha`), and `load: true` puts the images
  into the runner's Docker. Compose then finds `lele-catalog-service:dev` and `:test` already present and does not
  rebuild them, so the integration tests run against the exact image that was scanned.
- **CI uses the committed `.env.example`.** Its values are fake by design. Real secrets would come from GitHub
  encrypted secrets, never from the repository.
- **No third-party action for the scanner.** Trivy is installed directly at a pinned version with a checksum, and every
  action is pinned by commit SHA. In March 2026 the `trivy-action` GitHub Action was compromised
  ([ADR-0005](../../../../docs/adr/0005-container-ci-checks-and-image-scanning.md)): pinning by SHA and verifying
  downloads is how you stay safe when a tool you trust is attacked.

## Dependabot

[`.github/dependabot.yml`](../../../../.github/dependabot.yml) opens a pull request every week when the base image
(`python:3.15-slim`) or a pinned Python package has a new version. Each pull request runs this job, so an update that
breaks a test or adds a vulnerability is caught before it is merged.

## Check yourself

- Why does the job build the `test` target explicitly instead of relying on `docker build .`?
- What would you lose if the scan ran before the tests? And if it ran only weekly?
- The smoke test passes but the integration tests fail. What does that tell you about the problem?

You have finished the guided project. Go back to the [project README](../README.md) for the Engineering Decisions and
the Interview Talking Points, and present the project out loud once, as if in an interview.

Next: the [follow-up challenge](../../challenges/02-add-an-orders-service.md).
