# Interview preparation — Docker Compose

Thirteen questions interviewers ask about Docker Compose, from junior to senior roles. For each one: the reasoning a good
answer shows, a common wrong answer, and the follow-up you are likely to get.

Try to answer out loud before you read. Interviewers care more about **why** than about command flags.

| # | Question | Level |
| --- | --- | --- |
| 1 | [What Compose is for](#1-what-problem-does-docker-compose-solve-and-where-would-you-not-use-it) | 01 |
| 2 | [`stop`, `down`, and `down -v`](#2-what-is-the-difference-between-docker-compose-stop-down-and-down--v) | 01 |
| 3 | [Service discovery](#3-how-does-one-service-reach-another-in-compose-and-why-does-localhost-not-work) | 01 |
| 4 | [Old code after `up`](#4-you-changed-the-code-ran-docker-compose-up--d-and-the-old-version-still-runs-why) | 01 |
| 5 | [`depends_on` and readiness](#5-why-does-depends_on-not-guarantee-that-the-database-is-ready) | 02 |
| 6 | [Configuration and secrets](#6-how-do-you-configure-a-compose-project-for-different-machines-without-leaking-secrets) | 02 |
| 7 | [One-off jobs that fail the second time](#7-a-migration-service-works-on-the-first-up-and-fails-on-the-second-why) | 02 |
| 8 | [Networks for a three-tier stack](#8-how-would-you-design-the-networks-for-a-web-api-and-database-stack) | 02 |
| 9 | [Optional services](#9-how-do-you-keep-optional-tools-in-a-compose-file-without-starting-them-for-everyone) | 02 |
| 10 | [`watch` versus bind mounts](#10-how-do-you-get-a-fast-development-loop-with-compose) | 02 |
| 11 | [What Compose secrets protect](#11-what-do-compose-secrets-protect-that-environment-variables-do-not) | 03 |
| 12 | [One stack, several environments](#12-how-do-you-run-the-same-stack-in-development-and-production) | 03 |
| 13 | [Releases on a single server](#13-how-do-you-release-and-roll-back-with-compose-on-a-single-server) | 03 |

## 1. What problem does Docker Compose solve, and where would you not use it?

**A good answer:** Compose describes a multi-container application (services, networks, volumes, configuration) in one
declarative, versioned file, and creates or updates all of it with one command. That gives every developer and CI job
the same environment, makes onboarding a `git clone` plus `docker compose up`, and makes the setup reviewable in pull
requests. It runs on **one** Docker host, so it is not the tool for production across several machines: there is no
scheduling across nodes, no self-healing when a host dies, and no rolling updates. That is the job of an orchestrator
such as Kubernetes or a managed container service.

**Common wrong answer:** "Compose is for development, Kubernetes is for production." Compose is fine for single-server
workloads, demos, and labs; what matters is whether you need more than one host and automatic recovery.

**Follow-ups:** What would you change to run the same stack on Kubernetes? (Services become Deployments and Services,
health checks become probes, `.env` becomes ConfigMaps and Secrets, named volumes become PersistentVolumeClaims.)

## 2. What is the difference between `docker compose stop`, `down`, and `down -v`?

**A good answer:** `stop` stops containers and keeps them, so `start` resumes them. `down` removes the containers and
networks but **keeps named volumes**, so data survives. `down -v` also removes the project's volumes: that is the
"reset my database" command, and it destroys data. A senior answer mentions that `down` also ignores services in
inactive profiles, and that anonymous volumes are a common source of leftover disk usage.

**Common wrong answer:** "`down` deletes everything." Named volumes survive `down` by design.

**Follow-ups:** How do you reset only the database? (`down -v`, or remove that one volume while the project is down.)
How do you back up a named volume? (Run a temporary container that mounts it and archives it, covered in
[`03-networking-and-storage`](../../03-networking-and-storage/02-intermediate/03-backup-and-restore.md).)

## 3. How does one service reach another in Compose, and why does `localhost` not work?

**A good answer:** Compose creates a network per project and attaches every service to it. Docker's embedded DNS
resolves each **service name** to its container's address, so the API connects to `db:5432`, using the container port.
`localhost` inside a container is the container itself, not the host and not other containers. Published ports
(`ports:`) are only for traffic from outside, such as your browser. Never hard-code IP addresses: they change when
containers are recreated.

**Common wrong answer:** "Publish the database port and connect to `localhost:5432`." That works from your laptop, not
from another container, and it exposes the database for no reason.

**Follow-ups:** How would the API reach a service running on your laptop, outside Docker? (`host.docker.internal`,
which Docker Desktop provides and Linux needs `extra_hosts: ["host.docker.internal:host-gateway"]` for.)

## 4. You changed the code, ran `docker compose up -d`, and the old version still runs. Why?

**A good answer:** for a service with `build:`, Compose builds the image only if it does not exist. After the first
build, `up -d` compares the **configuration** with the running containers, not your source files, so nothing looks
changed. Use `up -d --build`, or `docker compose build` then `up -d`, or `watch` during development. In CI, always build
explicitly.

**Common wrong answer:** "Docker cached the old code, so run `docker system prune`." The build cache is not the
problem: the build never ran.

**Follow-ups:** The rebuild is slow. What do you check? (Instruction order and `.dockerignore`, covered in [`02-images`](../../02-images/02-intermediate/README.md).)

## 5. Why does `depends_on` not guarantee that the database is ready?

**A good answer:** the short form of `depends_on` only orders container **start**. A database process starts in
milliseconds and accepts connections seconds later, so the application loses a race. The fix is a health check on the
database (for PostgreSQL, `pg_isready` over TCP) and `condition: service_healthy` on the dependent service, plus
`service_completed_successfully` for migration jobs. `docker compose up --wait` then makes scripts and CI wait for a
healthy stack. A senior answer adds that this fixes startup only: the application must still retry connections,
because the database can restart at any time, and Kubernetes has no `depends_on` at all.

**Common wrong answer:** "Add `sleep 10` to the entrypoint." It is slow when the database is fast and still fails when
it is slow.

**Follow-ups:** What makes a good health check? (It tests what consumers need, is cheap, and has a timeout. A health
check that calls other services can cascade failures.)

## 6. How do you configure a Compose project for different machines without leaking secrets?

**A good answer:** keep values that differ between machines out of `compose.yaml` with interpolation: `${VAR:-default}`
for safe defaults and `${VAR:?message}` for values that must be provided, such as passwords. Values come from the shell
or from an `.env` file next to `compose.yaml`; the shell wins. Commit `.env.example` with fake values, ignore `.env`.
Distinguish interpolation (values in the Compose file) from `environment:` and `env_file:` (variables inside the
container). Environment variables are visible through `docker inspect`, so for real secrets use Compose secrets
([mounted files](../03-advanced/01-secrets.md)) locally and a secret manager in production.

**Common wrong answer:** "Put the password in `compose.yaml`, the repository is private." Private repositories are
cloned to many laptops and CI systems, and Git history keeps the password forever.

**Follow-ups:** You changed `POSTGRES_PASSWORD` and the API cannot log in any more. Why? (The image uses it only to
initialize an empty volume; the existing database keeps the old password.)

## 7. A migration service works on the first `up` and fails on the second. Why?

**A good answer:** one-off services run again on every `docker compose up`. A migration that runs
`create table products` fails the second time because the table exists, and every service waiting on
`service_completed_successfully` is not started. Migrations must be **idempotent**: `if not exists`, or a migration
tool that records which versions already ran (Flyway, Liquibase, Alembic). The same applies to seed data, which would
otherwise be inserted twice.

**Common wrong answer:** "Run `down -v` before every `up`." That throws away the developer's data to hide a design
problem that will reappear in production.

**Follow-ups:** How does this look in Kubernetes? (An init container or a Job, with the same idempotency requirement.)

## 8. How would you design the networks for a web, API, and database stack?

**A good answer:** two networks. `frontend` holds the reverse proxy and the API; `backend` holds the API and the
database. Only the proxy publishes a port, bound to `127.0.0.1` on a laptop. So the database cannot even be resolved
from the proxy, and a compromise of the most exposed component does not give direct access to the data. It is least
privilege applied to the network, and it maps directly to Kubernetes NetworkPolicies later.

**Common wrong answer:** "Everything on the default network is fine because it is all internal." Internal is not the
same as trusted: segmentation limits the blast radius.

**Follow-ups:** Why bind published ports to `127.0.0.1`? (Without it, the port listens on every interface, and anyone on
the same network can try it. Docker's port publishing can also bypass host firewall rules such as `ufw`.)

## 9. How do you keep optional tools in a Compose file without starting them for everyone?

**A good answer:** profiles. A service with `profiles: [tools]` starts only with `--profile tools`, with
`COMPOSE_PROFILES`, or when it is named explicitly, as in `docker compose run --rm psql`. Good candidates are debugging
clients, admin UIs, and load generators; anything the application needs to work is not optional. Mention the trap:
`down` does not see inactive profiles, so use `--profile "*" down` to clean up everything.

**Common wrong answer:** "Comment the service out when you do not need it." Commented code drifts, and every developer
ends up with a different file.

**Follow-ups:** When would you use several Compose files instead? (When the same service needs different configuration
per environment, for example `compose.yaml` plus `compose.override.yaml`: see
[question 12](#12-how-do-you-run-the-same-stack-in-development-and-production).)

## 10. How do you get a fast development loop with Compose?

**A good answer:** `docker compose watch` (or `up --watch`) with `develop.watch` rules: `sync` for code that the runtime
reloads, `sync+restart` for code read at startup, `rebuild` for dependencies and the Dockerfile. Unlike a bind mount of
the source folder, the container keeps running the real image, dependencies installed in the image are not hidden, and
there is no slow file sharing across the virtual machine on macOS and Windows. Watch is a development tool only: in
production, the image is the release.

**Common wrong answer:** "Mount the source code into the container in production too, so deploys are just `git pull`."
Then the image no longer describes what runs, and rollbacks, scanning, and reproducibility are lost.

**Follow-ups:** A dependency change does not take effect with `sync`. Why? (Dependencies were installed at build time:
that file needs a `rebuild` rule.)

## 11. What do Compose secrets protect that environment variables do not?

**A good answer:** a secret is mounted as a file in `/run/secrets/` and only in the services that are granted it. The
value no longer appears in `docker inspect`, in `docker compose config`, or in the process environment, which child
processes inherit and crash reports print. It is **not** encryption: with a file source it is a bind mount of a plain
file, readable by root and by anyone with Docker access on the host. In production, a secret manager stores and audits
the value, and the application still just reads a file. Mention that the application must support it, usually through a
`_FILE` variable.

**Common wrong answer:** "Compose secrets are encrypted." Docker Swarm encrypts its secrets at rest; Compose mounts a
file.

**Follow-ups:** A non-root container cannot read its secret. Why? (The mount keeps the host file's owner and mode, and
Compose ignores `uid` and `mode` for file sources.) How do you rotate a database password? (Change it in the database
and in the file. The variable or file of the image is only read when the volume is empty.)

## 12. How do you run the same stack in development and production?

**A good answer:** a base `compose.yaml` with what is true everywhere, `compose.override.yaml` for development, which
Compose adds automatically, and `compose.prod.yaml`, added with `-f` or `COMPOSE_FILE`. Single values are replaced, maps
merge by key, and most lists, such as `ports`, are **appended**. So the base must not contain anything an environment
has to remove; `!override` and `!reset` are the exception for files you cannot change. Review the result with
`docker compose config`. A senior answer adds that every difference between environments is untested risk, so keep the
files small.

**Common wrong answer:** "One complete Compose file per environment." They drift, and a fix made in one is forgotten in
the other.

**Follow-ups:** Production publishes two ports after you changed one. Why? (Lists append.) What happens if someone runs
plain `docker compose up` on the server? (It uses the development override. Setting `COMPOSE_FILE` in the server's
`.env`, and not copying the override file there, prevents it.)

## 13. How do you release and roll back with Compose on a single server?

**A good answer:** build and test an image once, give it a version that never changes, and set that version on the
server. `docker compose up -d --wait` recreates only what changed and exits with an error if a service does not become
healthy; the rollback is the same command with the previous version. Then name the limits: Compose stops the old
container before the new one is ready, so each release has a short outage and a bad one lasts until the rollback;
`restart:` ignores `unhealthy`; and one host is a single point of failure. The database does not roll back, so schema
changes must work with the previous version of the code.

**Common wrong answer:** "`git pull` and `docker compose up --build` on the server." The server then runs something
nobody tested, and there is no old image to go back to.

**Follow-ups:** When would you move to Kubernetes? (When you need releases without downtime, more than one host, or
automatic recovery of hung services, and someone has the time to run it.)
