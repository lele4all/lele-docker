# Startup order with health checks

`depends_on` tells Compose to start one service after another. On its own it waits only until the other container has
**started**, not until it is **ready**. A database container starts in milliseconds and accepts connections seconds
later, so an application that connects at startup fails at random. Health checks close that gap.

## Learning objectives

- Reproduce the startup race that plain `depends_on` leaves open.
- Write health checks and use the three `depends_on` conditions.
- Start a stack with `up --wait` and read why it failed when it does.

## Explanation

### `depends_on` conditions

| Condition | Compose starts the dependent service when the dependency is... | Typical use |
| --- | --- | --- |
| `service_started` (the short form `- db`) | Started | Services that retry connections on their own |
| `service_healthy` | Reporting **healthy** from its health check | Databases, APIs |
| `service_completed_successfully` | **Exited with code 0** | Migrations and seed jobs |

### Health check keys

You met health checks at runtime in
[01-containers, level 03](../../01-containers/03-advanced/04-health-checks.md). In Compose they are written per service:

| Key | Meaning |
| --- | --- |
| `test` | The command. `CMD` runs it directly, `CMD-SHELL` runs it with `/bin/sh -c` |
| `interval` | Time between checks once the container runs |
| `timeout` | How long one check may take |
| `retries` | Consecutive failures before the status is `unhealthy` |
| `start_period` | Grace period: failures do not count yet |
| `start_interval` | Time between checks **during** the start period, so a fast service is marked healthy quickly |

A health check should test what the dependent service needs. `pg_isready` asks PostgreSQL itself whether it accepts
connections. The API's check calls its own `/health` endpoint, which runs `select 1` on the database.

> The PostgreSQL image runs a temporary server while it initializes a new database, listening only on a local socket.
> `pg_isready` without `-h` can report that temporary server as ready, just before it restarts. Checking over TCP with
> `-h 127.0.0.1` waits for the real server.

### Health checks are not a retry strategy

Health checks fix the order at startup. A database can still restart while the application runs, so production code
must reconnect and retry anyway. Kubernetes has no `depends_on` at all: it relies on readiness probes and retries.

## Example

### The race

```bash
mkdir -p ~/lele-practice/startup-order && cd ~/lele-practice/startup-order
cat > compose.yaml <<'YAML'
services:
  db:
    image: postgres:18-alpine
    environment:
      POSTGRES_PASSWORD: not-a-real-password

  migrate:
    image: postgres:18-alpine
    command: ["psql", "-h", "db", "-U", "postgres", "-c", "create table products (name text);"]
    environment:
      PGPASSWORD: not-a-real-password
    depends_on:
      - db
YAML

docker compose up -d
sleep 5
docker compose logs migrate
docker compose ps -a --format '{{.Service}} {{.Status}}'
docker compose down -v
```

```text
migrate-1  | psql: error: connection to server at "db" (172.21.0.2), port 5432 failed: Connection refused
migrate-1  |  Is the server running on that host and accepting TCP/IP connections?
db Up 6 seconds
migrate Exited (2) 6 seconds ago
```

`db` was started first, as asked, but was not ready yet.

### The fix

Add a health check to `db`, make `migrate` wait for it, and make an `app` wait until the migration has succeeded:

```bash
cat > compose.yaml <<'YAML'
services:
  db:
    image: postgres:18-alpine
    environment:
      POSTGRES_PASSWORD: not-a-real-password
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -h 127.0.0.1 -U postgres"]
      interval: 10s
      timeout: 3s
      retries: 5
      start_period: 30s
      start_interval: 1s

  migrate:
    image: postgres:18-alpine
    command: ["psql", "-h", "db", "-U", "postgres", "-c", "create table products (name text);"]
    environment:
      PGPASSWORD: not-a-real-password
    depends_on:
      db:
        condition: service_healthy

  app:
    image: alpine:3.25
    command: ["echo", "migrations done, app starting"]
    depends_on:
      migrate:
        condition: service_completed_successfully
YAML

docker compose up -d
docker compose logs migrate app --no-log-prefix
docker compose down -v
```

```text
 Container startup-order-db-1 Started
 Container startup-order-db-1 Waiting
 Container startup-order-db-1 Healthy
 Container startup-order-migrate-1 Started
 Container startup-order-migrate-1 Waiting
 Container startup-order-migrate-1 Exited
 Container startup-order-app-1 Started
CREATE TABLE
migrations done, app starting
```

### Wait for the whole stack

`up -d` returns as soon as the containers are started. `up -d --wait` returns when every service is running and
healthy, and **exits with an error** otherwise. That makes it the right command for scripts and CI. In the shop stack:

```bash
cd ~/lele-docker/04-docker-compose/02-intermediate/shop-stack
docker compose up -d --wait
docker compose ps --format 'table {{.Service}}\t{{.Status}}'
```

```text
 ...
 Container shop-db-1 Healthy
 Container shop-api-1 Healthy
 Container shop-web-1 Healthy
SERVICE   STATUS
api       Up 2 seconds (healthy)
db        Up 5 seconds (healthy)
web       Up 1 second
```

Now break it on purpose: start the stack with a different password than the one the database was created with.

```bash
POSTGRES_PASSWORD=wrong-password docker compose up -d --wait --wait-timeout 60
echo $?
```

```text
 Container shop-api-1 Waiting
 Container shop-api-1 Error dependency api failed to start
dependency failed to start: container shop-api-1 is unhealthy
1
```

Find out why, with the tools from `01-containers`:

```bash
docker compose logs api --tail 2
docker inspect shop-api-1 --format '{{json .State.Health.Log}}'
```

```text
api-1  | 127.0.0.1 - - [20/Dec/2026 07:39:26] "GET /health HTTP/1.1" 503 -
api-1  | 127.0.0.1 - - [20/Dec/2026 07:39:36] "GET /health HTTP/1.1" 503 -
... "ExitCode":1,"Output":"... urllib.error.HTTPError: HTTP Error 503: Service Unavailable\n"}]
```

The API cannot log in. `POSTGRES_PASSWORD` is used **only when the database volume is empty**: the existing data still
has the old password. Run `docker compose up -d --wait` again without the override to fix it, or `down -v` to start
from an empty volume.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--startup-order-with-health-checks).

## Further reading

- [Control startup order](https://docs.docker.com/compose/how-tos/startup-order/).
- [Compose file reference: `healthcheck`](https://docs.docker.com/reference/compose-file/services/#healthcheck) and
  [`depends_on`](https://docs.docker.com/reference/compose-file/services/#depends_on).
