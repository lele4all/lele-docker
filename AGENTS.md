# AGENTS.md

Instructions for AI coding agents (any provider) working in `lele-docker`.
The ecosystem-wide rules in [lele-playground/AGENTS.md](https://github.com/lele4all/lele-playground/blob/main/AGENTS.md) also apply.

## Project context

- `lele-docker` teaches Docker and Docker Compose. Kubernetes, cloud registries, and Terraform belong to other repositories: link to them, never copy them here.
- Topics are ordered folders (`01-containers` to `05-container-security`). Levels `00`–`05` live **inside each topic**.
- Git and GitHub basics live in `01-containers/00-prerequisites`, capped at five lessons ([ADR-0001](docs/adr/0001-topics-levels-and-git-basics.md)).
- The guided project uses the shared LeLe e-commerce domain ([ADR-0004](docs/adr/0004-guided-project-application-stack.md)).

## Rules

1. Write all repository content in English.
2. Do not change accepted ADRs silently. If a task conflicts with one, stop and explain the conflict.
3. Do not create empty level or topic folders. A folder appears with its first lesson.
4. Pin every image by version tag (`postgres:18`, never `latest`) and every GitHub Action by commit SHA.
5. Every command in a lesson must have been executed. Never claim a command ran if it did not.
6. Never include real secrets. Use obviously fake values and `.env.example` files.
7. Examples must run on Docker Engine 29 and Compose v5 on Linux; note any difference for Windows or macOS.
8. Do not add maturity labels (Planning, Beta, Stable, Deprecated).

## Content conventions

- [Repository layout](https://github.com/lele4all/lele-playground/blob/main/docs/conventions/repository-layout.md)
- [Content style guide](https://github.com/lele4all/lele-playground/blob/main/docs/conventions/content-style-guide.md)
- [Naming conventions](https://github.com/lele4all/lele-playground/blob/main/docs/conventions/naming.md)
- When a level is completed, update the progress table in [README.md](README.md) and ask the maintainer to update the playground catalog.

## Checks in this repository

```bash
npx markdownlint-cli2 "**/*.md"
lychee --config lychee.toml --offline .
git ls-files '*Dockerfile' | xargs -r docker run --rm -i -v "$PWD:/work" -w /work hadolint/hadolint:v2.17.0 hadolint --config .hadolint.yaml
git ls-files '*compose.yaml' | xargs -r -I{} docker compose -f {} config --quiet
```

The `docs-quality` and `containers` GitHub Actions workflows run the same checks.

`release-catalog` publishes `ghcr.io/lele4all/lele-shop-catalog` when a `catalog-vX.Y.Z` tag is pushed. Never push such a
tag without the maintainer's approval: a published version cannot be changed ([ADR-0005](docs/adr/0005-container-ci-checks-and-image-scanning.md)).

## Workflow

- Trunk-based development: short-lived branches from `main`, one pull request per lesson group.
- Commit messages follow Conventional Commits (`docs:`, `feat:`, `fix:`, `ci:`, `chore:`).
- Report what changed, why, the files touched, the checks run with their results, known limitations, and next steps.
