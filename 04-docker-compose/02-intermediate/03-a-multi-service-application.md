# A multi-service application

Time to read a `compose.yaml` the size you will find in real repositories. The
[LeLe Shop stack](shop-stack/README.md) has a reverse proxy, an API built from source, a database, and a client tool,
split across two networks.

## Learning objectives

- Read every line of a realistic `compose.yaml` and explain why it is there.
- Separate services with more than one network.
- Mount configuration files read-only, seed a database on first start, and limit memory in Compose.

## Explanation

Open [`shop-stack/compose.yaml`](shop-stack/compose.yaml) next to this lesson. Lessons 1 and 2 covered the
`${...}` variables and the health checks; here are the other decisions, service by service.

### `web`: the only door

```yaml
web:
  image: nginx:1.30-alpine
  ports:
    - "127.0.0.1:${WEB_PORT:-8080}:80"
  volumes:
    - ./web/nginx.conf:/etc/nginx/conf.d/default.conf:ro
```

- It is the **only** service with `ports:`. The API and the database are reachable only from inside the project.
- The nginx configuration is a **bind mount** of a file from the repository, with `:ro` (read-only): the container can
  read it but cannot change your file. [`web/nginx.conf`](shop-stack/web/nginx.conf) forwards `/api/` to `http://api:8000/`.
  Browsers talk to one origin, and the API never faces the outside world directly.

### `api`: built from source

```yaml
api:
  build: ./api
  image: lele-shop-api:dev
```

The [Dockerfile](shop-stack/api/Dockerfile) is short and runs as the unprivileged `nobody` user. Topic `02-images`
explains how to [cache better](../../02-images/02-intermediate/01-build-cache.md) and
[build in stages](../../02-images/02-intermediate/03-multi-stage-builds.md) for smaller images.

### Two networks

```text
web:  networks: [frontend]
api:  networks: [frontend, backend]
db:   networks: [backend]
```

A service can only reach services that share a network with it. So `web` reaches `api`, `api` reaches `db`, and
`web` cannot even resolve the name `db`. If the proxy were compromised, the database would still be one hop away. Once
you declare `networks:`, the project's `default` network is no longer used by those services.

### `db`: data, seed, and limits

```yaml
volumes:
  - db-data:/var/lib/postgresql
  - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql:ro
deploy:
  resources:
    limits:
      memory: 256m
```

- The named volume keeps the data across `down` and `up`.
- The PostgreSQL image runs the files in `/docker-entrypoint-initdb.d/` **once**, when the volume is empty.
  [`db/init.sql`](shop-stack/db/init.sql) creates the `products` table with three products. To run it again, delete
  the volume with `down -v`.
- `deploy.resources.limits` is the Compose way to write `--memory`. `cpus` and `pids` work the same way.

### `restart: unless-stopped`

`web`, `api`, and `db` come back after a crash or a reboot of Docker, but stay stopped when you stop them on purpose.

## Example

Start the stack (lesson 1 created `.env`) and call it through the proxy:

```bash
cd ~/lele-docker/04-docker-compose/02-intermediate/shop-stack
docker compose up -d --wait
curl -s localhost:8080/
curl -s localhost:8080/api/products
```

```text
LeLe Shop is running. Try /api/products
[{"id": 1, "name": "LeLe mug", "price": 12.9}, {"id": 2, "name": "LeLe sticker pack", "price": 4.5}, {"id": 3, "name": "LeLe hoodie", "price": 49.0}]
```

Check the network boundaries from inside the containers:

```bash
docker compose exec web wget -qO- http://api:8000/products    # allowed: same network
docker compose exec web getent hosts db                        # not on the same network
echo $?
```

```text
[{"id": 1, "name": "LeLe mug", ...}]
2
```

`getent` prints nothing and exits with `2`: the name `db` does not exist on the `frontend` network.
Now check the limit and the user:

```bash
docker stats --no-stream --format 'table {{.Name}}\t{{.MemUsage}}' shop-db-1
docker compose exec api id
```

```text
NAME        MEM USAGE / LIMIT
shop-db-1   24.43MiB / 256MiB
uid=65534(nobody) gid=65534(nogroup) groups=65534(nogroup)
```

Leave the stack running for the next lessons, or stop it with `docker compose down`.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--a-multi-service-application).

## Further reading

- [Networking in Compose](https://docs.docker.com/compose/how-tos/networking/).
- [Compose file reference: `deploy`](https://docs.docker.com/reference/compose-file/deploy/).
- [postgres image: initialization scripts](https://hub.docker.com/_/postgres).
