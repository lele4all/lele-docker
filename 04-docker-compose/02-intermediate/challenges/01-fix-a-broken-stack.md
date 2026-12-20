# Challenge: fix a broken stack

A teammate wrote this `compose.yaml` for a local copy of the shop. "It works on my machine, sometimes," they say.
On a fresh clone it fails in several different ways, and even when it starts it has problems a reviewer should catch.

```yaml
version: "3.8"

services:
  web:
    image: nginx:1.30-alpine
    container_name: web
    ports:
      - "8080:80"
    volumes:
      - ./web/nginx.conf:/etc/nginx/conf.d/default.conf
    depends_on:
      - api

  api:
    build: ./api
    environment:
      DB_HOST: localhost
      POSTGRES_USER: shop
      POSTGRES_DB: shop
      POSTGRES_PASSWORD: SuperSecret123
    ports:
      - "8000:8000"
    depends_on:
      - db

  db:
    image: postgres:latest
    environment:
      POSTGRES_USER: shop
      POSTGRES_DB: shop
      POSTGRES_PASSWORD: SuperSecret123
    ports:
      - "5432:5432"
    volumes:
      - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql
      - /var/lib/postgresql/data
```

## Requirements

1. Copy the [shop stack](../shop-stack/README.md) to `~/lele-practice/broken-shop`, replace its `compose.yaml` with the
   file above, and run it. Find **every** problem, using only the commands from levels `01` and `02` and the topics
   before this one (`config`, `up --wait`, `ps`, `logs`, `exec`, `inspect`). Do not compare it with the original file
   first.
2. Fix the file so that it:
   - reads every value that differs between machines from `.env`, refuses to start without a password, and keeps a
     committed `.env.example`;
   - starts in the right order every time, and `docker compose up -d --wait` succeeds from a clean clone;
   - publishes only the web server, on localhost;
   - keeps the database in a named volume that survives `down`;
   - pins every image version;
   - can run twice on the same machine under different project names (`-p`), on different ports.
3. Write a short review comment (10–15 lines) for your teammate: each problem, the evidence you found for it (an error
   message, a log line, a status), and why it matters at work.

## Acceptance criteria

- `docker compose config --quiet` succeeds with your `.env`, and fails with a clear message without it.
- From a clean state, `docker compose up -d --wait` exits with `0` and `curl -s localhost:8080/api/products` returns
  the three products.
- `docker compose ps` shows published ports only for `web`, bound to `127.0.0.1`.
- `docker compose down` then `up -d --wait` keeps data you inserted; `down -v` removes it.
- `WEB_PORT=8081 docker compose -p shop2 up -d --wait` starts a second, independent copy next to the first.
- `docker compose --profile "*" down -v`, run for both project names, leaves no containers, networks, or volumes behind.

No solution is provided. Share your review comment in
[Discussions](https://github.com/lele4all/lele-playground/discussions) if you want feedback.
