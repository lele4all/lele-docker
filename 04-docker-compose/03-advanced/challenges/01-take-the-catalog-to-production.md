# Challenge: take the catalog service to production

The [catalog service](../../02-intermediate/guided-project/README.md) lists its own weakness: "Environment variables
carry the database password." A pilot customer wants it on a single server next month. Prepare it, using only the
requirements below.

## Requirements

Work on a copy of [`catalog-service/`](../../02-intermediate/guided-project/catalog-service/) in `~/lele-practice`.

1. **Secret.** The service accepts `POSTGRES_PASSWORD_FILE`, and still accepts `POSTGRES_PASSWORD`, because
   `lele-kubernetes` runs the same image with the variable. Decide what happens when both or neither are set, and cover
   each case with a unit test.
2. **Files.** Split the configuration into a base, a development, and a production file. Production has no `build:`, no
   integration-test service, and no way to start without an explicit image version.
3. **Hardening.** In production, the API has a read-only root file system, no capabilities, `no-new-privileges`, and
   memory, CPU, and process limits. All services rotate their logs and restart after a reboot.
4. **Release.** One script releases a version, checks it with a request to `/products` as well as with the health
   check, and rolls back if either fails.
5. **Runbook.** One page that a colleague can follow without you: release, roll back, rotate the password, back up, and
   restore.

## Acceptance criteria

- The password is not in the output of `docker inspect` for any container, or of `docker compose config`.
- The unit tests and the integration tests of the project still pass in development mode.
- `docker compose config` for production shows one published port, and fails with a clear message without an image
  version.
- Development and production run at the same time on one machine, with separate data.
- A release whose `/health` answers `200` but whose `/products` answers `500` is rolled back by your script.
- Someone else, or you a week later, restores a backup into an empty volume by following only the runbook.

## Deliverables

- The code, the Compose files, the script, and the runbook.
- An **Engineering Decisions** table with at least: where the password lives and who can read it, what differs between
  development and production and why, and how long an outage a release causes (measure it).
- A short answer for the customer: which failures does this single server **not** survive, and what would you propose
  next?

No solution is provided. Share your design in
[Discussions](https://github.com/lele4all/lele-playground/discussions) if you want feedback.
