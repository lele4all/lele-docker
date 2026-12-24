# Exercises — 03 Advanced

One exercise per lesson. Try each one before you open the solution.

Exercises 1 and 2 use the shop stack. Work on a copy, so the repository stays clean:

```bash
mkdir -p ~/lele-practice
cp -r ~/lele-docker/04-docker-compose/03-advanced/shop-stack ~/lele-practice/shop-advanced
cd ~/lele-practice/shop-advanced
[ -f .env ] || cp .env.example .env
[ -d secrets ] || mkdir -m 700 secrets
openssl rand -hex 24 > secrets/db_password.txt
```

The copy uses the same project names as the original, so run only one of them at a time, and start from a clean
database: `docker compose down -v`.

## Exercise 1 — Secrets as files

Lesson: [Secrets as files](../01-secrets.md)

A laptop with a copy of the password was stolen. Rotate the password.

1. Start the development stack. Change the password in PostgreSQL **and** in the secret file, without recreating any
   container, and prove that the shop works. Hint: PostgreSQL reads `POSTGRES_PASSWORD_FILE` only when the volume is
   empty, so changing the file alone is not enough.
2. Now replace the file with `mv` instead of writing into it. Which password does the `api` container see? Does
   `docker compose up -d` fix it?
3. An auditor asks: "So the password is encrypted now?" Answer in two sentences.

<details>
<summary>Solution</summary>

```bash
docker compose up -d --build --wait
openssl rand -hex 24 > secrets/new.txt
echo "alter user shop password '$(cat secrets/new.txt)'" | docker compose exec -T db psql -U shop -d shop
curl -s localhost:8080/api/health; echo
cat secrets/new.txt > secrets/db_password.txt
curl -s localhost:8080/api/health; echo
```

```text
ALTER ROLE
{"error": "OperationalError"}
{"status": "ok"}
```

Between the two changes the API could not log in. `cat ... >` writes into the **same** file, which the container has
mounted, and the API reads it on every connection, so no restart is needed. To avoid the short gap, real systems
alternate between two database users.

```bash
mv secrets/new.txt secrets/moved.txt
openssl rand -hex 24 > secrets/new.txt
mv secrets/new.txt secrets/db_password.txt
md5sum secrets/db_password.txt
docker compose exec api md5sum /run/secrets/db_password
docker compose up -d
docker compose exec api md5sum /run/secrets/db_password
```

The two checksums differ, before and after `up -d`. A bind mount points to the file that existed when the container
started. `mv` put a **different** file at that path, and the container still has the old one. `up -d` compares
configuration, not the content of secret files, so it changes nothing. Many editors also save by replacing the file.
`docker compose up -d --force-recreate` mounts the new file (and then the API fails, because this last password was
never set in PostgreSQL).

For the auditor: "No, it is a plain file that root and Docker administrators on that host can read. It is no longer in
the container's environment or in `docker inspect`, and encryption, access control, and an audit log need a secret
manager."

```bash
docker compose down -v
rm secrets/moved.txt
```

</details>

## Exercise 2 — One stack, several environments

Lesson: [One stack, several environments](../02-development-and-production-files.md)

The team wants a **staging** copy that is as close to production as possible.

1. Write `compose.staging.yaml`, used **on top of** the base and production files. Staging is named `shop-staging`, is
   published only on `127.0.0.1:8082`, and limits the database to 256 MB. Everything else stays as in production.
2. Before you start it, prove with `config` that there is exactly one published port.
3. Start it with the API image `lele-shop-api:1.0.0` and call it.
4. Why is staging layered on production instead of on development?

<details>
<summary>Solution</summary>

```bash
cat > compose.staging.yaml <<'YAML'
name: shop-staging

services:
  web:
    ports: !override
      - "127.0.0.1:8082:80"

  db:
    deploy:
      resources:
        limits:
          memory: 256m
YAML

export COMPOSE_FILE=compose.yaml:compose.prod.yaml:compose.staging.yaml
docker compose config | grep -E '^name|published|host_ip'
docker build -q -t lele-shop-api:1.0.0 api
docker compose up -d --wait
curl -s localhost:8082/api/products
```

```text
name: shop-staging
        host_ip: 127.0.0.1
        published: "8082"
```

Without `!override`, staging would publish port `80` as well. The memory limit needs no tag: `deploy` is a map, and
`memory` is a single value, so the last file wins.

Staging exists to find problems that development cannot show. Layered on production, it has the same read-only file
system, limits, and released image, and its file lists the only differences.

```bash
docker compose down -v
unset COMPOSE_FILE
```

Do not forget `unset`: the variable would silently apply to every later command in this shell.

</details>

## Exercise 3 — Release and roll back on one server

Lesson: [Release and roll back on one server](../03-release-and-roll-back.md)

Use the `~/lele-practice/shop-server` folder of the lesson, running version `1.1.0`. If you removed it, run the lesson
again up to the rollback.

1. Write `release.sh`, called as `./release.sh lele-shop-api:1.2.0`. It changes `API_IMAGE` in `.env` and runs
   `docker compose up -d --wait`. If that fails, it restores the previous image, starts it, and exits with `1`.
2. Test it with the broken `1.2.0`, and check that the shop works afterwards.
3. The script restores service, but customers still saw errors. Why can this script not avoid that?

<details>
<summary>Solution</summary>

```bash
cd ~/lele-practice/shop-server
cat > release.sh <<'SH'
#!/usr/bin/env bash
set -euo pipefail

new="${1:?usage: ./release.sh IMAGE:VERSION}"
old="$(sed -n 's/^API_IMAGE=//p' .env)"

deploy() {
  sed -i "s|^API_IMAGE=.*|API_IMAGE=$1|" .env
  docker compose up -d --wait --wait-timeout 60
}

if deploy "$new"; then
  echo "released $new"
else
  echo "release of $new failed, rolling back to $old" >&2
  deploy "$old"
  exit 1
fi
SH
chmod +x release.sh

./release.sh lele-shop-api:1.2.0
echo "exit code: $?"
curl -s localhost:8081/api/health; echo
grep API_IMAGE .env
```

```text
 ...
release of lele-shop-api:1.2.0 failed, rolling back to lele-shop-api:1.1.0
 ...
exit code: 1
{"status": "ok", "version": "1.1.0"}
API_IMAGE=lele-shop-api:1.1.0
```

Compose removes the old container before the new one is healthy, so there is always a gap, and a bad release makes it
longer. To avoid it, the old and new versions must run side by side while a proxy moves the traffic (a blue-green or
rolling release). You can script that on one server, but at that point an orchestrator is usually cheaper to maintain.

```bash
docker compose down -v
docker image rm lele-shop-api:1.0.0 lele-shop-api:1.1.0 lele-shop-api:1.2.0
```

</details>
