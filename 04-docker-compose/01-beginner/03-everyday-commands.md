# Everyday Compose commands

Compose commands work on the **project** in the current folder and take **service names**, not container names.
Most of them mirror a `docker` command you already know.

## Learning objectives

- Start, inspect, and stop a project with `up`, `ps`, `logs`, `stop`, `start`, and `down`.
- Run commands in a service with `exec` and `run`, and explain the difference.
- Know what `down` removes and what it keeps.

## Explanation

| Command | What it does | Docker CLI equivalent |
| --- | --- | --- |
| `docker compose up -d` | Create or update, then start every service in the background | `network create` + `volume create` + `run -d` |
| `docker compose ps` | List the project's running containers (`-a` for all) | `docker ps` |
| `docker compose logs -f <service>` | Follow the logs of one service, or all if omitted | `docker logs -f` |
| `docker compose exec <service> <cmd>` | Run a command in the **running** container | `docker exec -it` |
| `docker compose run --rm <service> <cmd>` | Start a **new**, one-off container from the service definition | `docker run --rm` |
| `docker compose stop` / `start` | Stop or start containers without removing them | `docker stop` / `start` |
| `docker compose top` | Show the processes in each container | `docker top` |
| `docker compose down` | Stop and remove containers and networks | `docker rm -f` + `network rm` |
| `docker compose down -v` | Also remove the project's volumes: **data is lost** | `+ docker volume rm` |

Three details save time:

- `up -d` is **idempotent**: run it again and Compose changes only what differs from the file. That is how you apply
  an edit.
- `exec` needs a running container; `run` creates a new one, with the service's image, environment, and networks, but
  without its published ports.
- Commands must be run from the project folder, or with `-f path/to/compose.yaml`, or with `-p <project>` for commands
  that only need the name, such as `docker compose -p catalog ps`.

## Example

```bash
mkdir -p ~/lele-practice/hello-compose && cd ~/lele-practice/hello-compose
cat > compose.yaml <<'YAML'
services:
  web:
    image: nginx:1.30-alpine
    ports:
      - "8080:80"
  db:
    image: postgres:18-alpine
    environment:
      POSTGRES_PASSWORD: not-a-real-password
YAML

docker compose up -d
docker compose ps --format 'table {{.Name}}\t{{.Service}}\t{{.Status}}'
```

```text
NAME                  SERVICE   STATUS
hello-compose-db-1    db        Up 3 seconds
hello-compose-web-1   web       Up 3 seconds
```

Send a request, then read the last log lines of `web` only. Each line is prefixed with the container it came from:

```bash
curl -s -o /dev/null localhost:8080
docker compose logs web --tail 2
```

```text
web-1  | 2026/12/20 04:10:50 [notice] 1#1: start worker process 23
web-1  | 172.18.0.1 - - [20/Dec/2026:04:10:54 +0000] "GET / HTTP/1.1" 200 896 "-" "curl/8.5.0" "-"
```

Run a command inside the running database, then a one-off command in a new container:

```bash
docker compose exec db psql -U postgres -tc "select version();"
docker compose run --rm db postgres --version
```

```text
 PostgreSQL 18.7 on x86_64-pc-linux-musl, compiled by gcc ...
postgres (PostgreSQL) 18.7
```

Stop one service and start it again:

```bash
docker compose stop web
docker compose ps -a --format 'table {{.Service}}\t{{.Status}}'
docker compose start web
```

```text
SERVICE   STATUS
db        Up 4 seconds
web       Exited (0) Less than a second ago
```

Finally, remove the project:

```bash
docker compose down
docker ps -a
```

```text
...
 Network hello-compose_default Removed
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

> The `postgres` image declares a volume for its data directory. Because this file does not name one, Docker created an
> **anonymous volume** that `down` leaves behind. Use `down -v` to remove it too, or give the data a named volume as in
> the next lesson.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--everyday-compose-commands).

## Further reading

- [`docker compose` CLI reference](https://docs.docker.com/reference/cli/docker/compose/).
- [`docker compose up`](https://docs.docker.com/reference/cli/docker/compose/up/) and
  [`docker compose down`](https://docs.docker.com/reference/cli/docker/compose/down/).
