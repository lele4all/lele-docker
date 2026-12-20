# Exercises — 02 Intermediate

One exercise per lesson. Try each one before you open the solution.

Exercises 1, 3, 4, and 5 change the shop stack. Work on a copy, so the repository stays clean:

```bash
cp -r ~/lele-docker/04-docker-compose/02-intermediate/shop-stack ~/lele-practice/shop-stack
cd ~/lele-practice/shop-stack
```

Both folders use the project name `shop`, so run only one of them at a time.

## Exercise 1 — Configuration with `.env` files and interpolation

Lesson: [Configuration with `.env` files and interpolation](../01-configuration-and-env-files.md)

1. Create `.env` from `.env.example` with a fake password, and publish the shop on port `8090` **without editing
   `compose.yaml`**. Prove it with `curl`.
2. Predict, then check: what does `POSTGRES_DB= docker compose config --quiet` do, and why?
3. `.env` says `POSTGRES_PASSWORD=not-a-real-password`, and your shell has `POSTGRES_PASSWORD=from-shell` exported.
   Which value does Compose use? Prove it with `docker compose config --environment`.

<details>
<summary>Solution</summary>

```bash
cd ~/lele-practice/shop-stack
cp .env.example .env
sed -i 's/change-me/not-a-real-password/' .env
echo "WEB_PORT=8090" >> .env
docker compose up -d --wait
curl -s localhost:8090/                                  # LeLe Shop is running. Try /api/products
```

`compose.yaml` publishes `${WEB_PORT:-8080}`, so setting `WEB_PORT` in `.env` is enough.

```bash
POSTGRES_DB= docker compose config --quiet
```

```text
error while interpolating services.api.environment.POSTGRES_DB: required variable POSTGRES_DB is missing a value: set POSTGRES_DB in .env
```

The shell sets `POSTGRES_DB` to an empty string, which overrides `.env`. `:?` rejects unset **and** empty values.

```bash
POSTGRES_PASSWORD=from-shell docker compose config --environment | grep PASSWORD    # POSTGRES_PASSWORD=from-shell
```

The shell wins over `.env`. That is useful in CI, where secrets arrive as environment variables, and surprising on a
laptop with an old `export` in your shell profile.

</details>

## Exercise 2 — Startup order with health checks

Lesson: [Startup order with health checks](../02-startup-order-and-healthchecks.md)

Start from the fixed `~/lele-practice/startup-order/compose.yaml` of the lesson.

1. Add a `seed` service that inserts `'LeLe mug'` into `products` after `migrate` succeeds, and make `app` wait for
   `seed` instead. Add `-v ON_ERROR_STOP=1` to both `psql` commands, so that an SQL error gives a non-zero exit code.
2. Run `docker compose up -d` and check the order in the logs.
3. Run `docker compose up -d` **a second time**, without `down`. What happens, and how do you fix the migration?

<details>
<summary>Solution</summary>

```yaml
  migrate:
    image: postgres:18-alpine
    command: ["psql", "-h", "db", "-U", "postgres", "-v", "ON_ERROR_STOP=1", "-c", "create table products (name text);"]
    environment:
      PGPASSWORD: not-a-real-password
    depends_on:
      db:
        condition: service_healthy

  seed:
    image: postgres:18-alpine
    command: ["psql", "-h", "db", "-U", "postgres", "-v", "ON_ERROR_STOP=1", "-c", "insert into products values ('LeLe mug');"]
    environment:
      PGPASSWORD: not-a-real-password
    depends_on:
      migrate:
        condition: service_completed_successfully

  app:
    image: alpine:3.25
    command: ["echo", "migrated and seeded, app starting"]
    depends_on:
      seed:
        condition: service_completed_successfully
```

```bash
docker compose up -d
docker compose logs --no-log-prefix migrate seed app
```

```text
CREATE TABLE
INSERT 0 1
migrated and seeded, app starting
```

The second `up -d` runs `migrate` again, and it fails:

```text
 Container startup-order-app-1 not started: condition "service_completed_successfully" of service "migrate" not met
 Container startup-order-seed-1 not started: condition "service_completed_successfully" of service "migrate" not met
service "migrate" didn't complete successfully: exit 1
```

`docker compose logs migrate` shows `ERROR:  relation "products" already exists`. One-off jobs run on **every** `up`,
so migrations must be **idempotent**: `create table if not exists products (name text);`. Real projects use a
migration tool that records which migrations already ran. The seed has the same problem: it would insert a second mug.
Clean up with `docker compose down -v`.

`up -d --wait` is not a good fit for this file: it expects every service to keep running, so it reports an error when
`app` exits, even with code `0`.

</details>

## Exercise 3 — A multi-service application

Lesson: [A multi-service application](../03-a-multi-service-application.md)

1. Limit the `api` service to 128 MB of memory and half a CPU in `compose.yaml`, apply the change, and prove both limits
   with `docker inspect`.
2. Which services did Compose recreate when you applied the change?
3. Show that `api` can resolve `web`, but `db` cannot. Explain why the database does not need the `frontend` network.

<details>
<summary>Solution</summary>

Add to the `api` service:

```yaml
    deploy:
      resources:
        limits:
          memory: 128m
          cpus: "0.5"
```

```bash
docker compose up -d --wait
docker inspect shop-api-1 --format 'memory={{.HostConfig.Memory}} nanocpus={{.HostConfig.NanoCpus}}'
```

```text
 Container shop-web-1 Running
 Container shop-db-1 Running
 Container shop-api-1 Recreate
 Container shop-api-1 Recreated
memory=134217728 nanocpus=500000000
```

Only `api` was recreated: its configuration changed, the others did not.

```bash
docker compose exec api python -c "import socket; print(socket.gethostbyname('web'))"   # an address
docker compose exec db getent hosts web; echo $?                                          # 2
```

The database only answers the API. Keeping it off `frontend` means a compromised proxy cannot even reach it: the
principle of least privilege, applied to networks.

</details>

## Exercise 4 — Optional services with profiles

Lesson: [Optional services with profiles](../04-profiles.md)

1. Add a `loadgen` service in a `test` profile. It uses `alpine:3.25`, joins the `frontend` network, and sends five
   requests to `http://web/api/products` with `wget`, printing `request N ok` for each.
2. Show that `docker compose config --services` does not list it, then run it once.
3. Find its requests in the API logs. Then remove every container of the project, whatever its profile, and the volume.

<details>
<summary>Solution</summary>

```yaml
  loadgen:
    image: alpine:3.25
    profiles:
      - test
    command: ["sh", "-c", "for i in 1 2 3 4 5; do wget -qO- http://web/api/products > /dev/null && echo request $$i ok; done"]
    depends_on:
      web:
        condition: service_started
    networks:
      - frontend
```

```bash
docker compose config --services       # db, api, web: no loadgen
docker compose run --rm loadgen
```

```text
request 1 ok
request 2 ok
request 3 ok
request 4 ok
request 5 ok
```

`$$i` stops Compose from interpolating `$i`. Then:

```bash
docker compose logs api --tail 1       # ... "GET /products HTTP/1.1" 200 -
docker compose --profile "*" down -v
```

</details>

## Exercise 5 — Develop with `watch`

Lesson: [Develop with `watch`](../05-develop-with-watch.md)

The stack's rule syncs only `app.py`. As the API grows, new Python files would be missed.

1. Replace the `app.py` rule with one that syncs the whole `./api` folder to `/app` and restarts, but ignores
   `requirements.txt`, the `Dockerfile`, and `__pycache__/`.
2. Add a `rebuild` rule for the `Dockerfile`, next to the one for `requirements.txt`.
3. Run `docker compose watch`. Change the `not found` error message in `app.py` and check it with
   `curl -s localhost:8080/api/nope`. Then add a comment to the `Dockerfile` and watch the rebuild.
4. Why must `requirements.txt` be ignored by the sync rule?

<details>
<summary>Solution</summary>

```yaml
    develop:
      watch:
        - path: ./api
          target: /app
          action: sync+restart
          ignore:
            - requirements.txt
            - Dockerfile
            - __pycache__/
        - path: ./api/requirements.txt
          action: rebuild
        - path: ./api/Dockerfile
          action: rebuild
```

```bash
docker compose watch
# in a second terminal:
sed -i 's/"error": "not found"/"error": "no such page"/' api/app.py
curl -s localhost:8080/api/nope                     # {"error": "no such page"}
echo "# trigger" >> api/Dockerfile                  # the first terminal shows the rebuild
```

Copying a new `requirements.txt` into the container changes nothing: the packages were installed when the image was
built. A dependency change needs a `rebuild`, so the sync rule must not also claim the file.
Stop with `Ctrl+C` and clean up with `docker compose down -v`.

</details>
