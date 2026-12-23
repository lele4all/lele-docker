# Release and roll back on one server

A single server with Compose is a reasonable production setup for an internal tool or a small shop, if you know its
limits. In this lesson you prepare a "server" folder without source code, run the production files, release a new
version, break it, and roll back.

## Learning objectives

- Explain each production setting of the shop stack, and what happens without it.
- Release by changing an image version, and let `--wait` decide whether the release worked.
- Roll back to the previous version, and explain what a rollback does not undo.
- Name the limits of Compose on one server.

## Explanation

### What production adds

Open [`compose.prod.yaml`](shop-stack/compose.prod.yaml) next to this table.

| Setting | Without it |
| --- | --- |
| `image: ${API_IMAGE:?...}` | The server could build or run an untested `dev` image. Here it stops with an error instead |
| `restart: unless-stopped` | A crash or a reboot leaves the shop down until someone notices |
| `deploy.resources.limits` | One leaking service takes the memory of all the others |
| `logging` with `max-size` and `max-file` | [Logs grow until the disk is full](../../01-containers/03-advanced/03-logging-drivers.md) |
| `read_only`, `cap_drop`, `no-new-privileges` on `api` | An attacker inside the container has [more to work with](../../05-container-security/03-advanced/README.md) |

`x-logging` is an **extension field**: Compose ignores top-level keys that start with `x-`. The YAML anchor `&logging`
names the block and `*logging` reuses it, so the three services cannot drift apart. Anchors work inside one file only.

`web` is not hardened on purpose: that is the
[challenge of topic 05](../../05-container-security/03-advanced/challenges/01-harden-the-shop-web-server.md).

### A release is an image version

```mermaid
flowchart LR
    build["Build once<br/>lele-shop-api:1.1.0"] --> test["Test that image"] --> change["Server: change<br/>API_IMAGE"] --> up["up -d --wait"]
    up -- "exit 0" --> done(["Released"])
    up -- "exit 1" --> back["Restore the old<br/>API_IMAGE, up -d --wait"]
```

- **Build once.** The image that passed the tests is the one that runs. Building on the server can give a different
  result, because base images and packages move.
- **Never reuse a version.** If `1.1.0` can change, "roll back to `1.1.0`" means nothing. For a guarantee, pin the
  digest too, as in `image:1.1.0@sha256:...`.
- **`--wait` is the gate.** It exits with `1` when a service does not become healthy, so a script can react. It is only
  as good as your health checks.
- **Data does not roll back.** The old code meets the new schema. Make each schema change compatible with the previous
  version, and [back up](../../03-networking-and-storage/02-intermediate/03-backup-and-restore.md) before a migration.

A real server pulls images from a **registry**. This lesson uses local tags to stay offline. The guided project shows a
real pipeline that [publishes a versioned image](../02-intermediate/guided-project/README.md#published-image).

### Where Compose stops

| Limit | Consequence | What solves it |
| --- | --- | --- |
| An update stops the old container before the new one is ready | A short outage per release, and a long one for a bad release | Rolling updates in an orchestrator |
| `restart:` reacts to a process that exits, not to `unhealthy` | A hung service stays up and broken | Liveness probes in Kubernetes |
| One host | If it fails, everything is down | Several nodes, a managed database |

Needing these is the reason to move to Kubernetes, not the word "production".

## Example

### Prepare the server

Build release `1.0.0`, then create a folder with only what a server needs. There is no `api/` and no development file:

```bash
cd ~/lele-docker/04-docker-compose/03-advanced/shop-stack
docker build -q -t lele-shop-api:1.0.0 api

mkdir -p ~/lele-practice/shop-server
cp -r compose.yaml compose.prod.yaml web db ~/lele-practice/shop-server/
cd ~/lele-practice/shop-server
mkdir -m 700 secrets
openssl rand -hex 24 > secrets/db_password.txt

cat > .env <<'ENV'
COMPOSE_FILE=compose.yaml:compose.prod.yaml
POSTGRES_USER=shop
POSTGRES_DB=shop
WEB_PORT=8081
API_IMAGE=lele-shop-api:1.0.0
ENV

docker compose up -d --wait
docker compose ps --format 'table {{.Name}}\t{{.Image}}\t{{.Ports}}'
```

```text
NAME              IMAGE                 PORTS
shop-prod-api-1   lele-shop-api:1.0.0   8000/tcp
shop-prod-db-1    postgres:18-alpine    5432/tcp
shop-prod-web-1   nginx:1.30-alpine     0.0.0.0:8081->80/tcp
```

`COMPOSE_FILE` in `.env` means nobody has to remember `-f` at three in the morning. Port `8081` avoids a clash with a
development stack. Check that the settings reached the container:

```bash
docker inspect shop-prod-api-1 --format \
  'readonly={{.HostConfig.ReadonlyRootfs}} capdrop={{.HostConfig.CapDrop}} log={{.HostConfig.LogConfig.Type}} memory={{.HostConfig.Memory}} restart={{.HostConfig.RestartPolicy.Name}}'
```

```text
readonly=true capdrop=[ALL] log=local memory=134217728 restart=unless-stopped
```

### Release 1.1.0

The new version reports itself in `/health`. Change a copy of the code and build it:

```bash
cp -r ~/lele-docker/04-docker-compose/03-advanced/shop-stack/api ~/lele-practice/shop-api-1.1.0
sed -i 's/{"status": "ok"}/{"status": "ok", "version": "1.1.0"}/' ~/lele-practice/shop-api-1.1.0/app.py
docker build -q -t lele-shop-api:1.1.0 ~/lele-practice/shop-api-1.1.0
```

On the server, the release is one line of `.env`:

```bash
sed -i 's/^API_IMAGE=.*/API_IMAGE=lele-shop-api:1.1.0/' .env
docker compose up -d --wait
curl -s localhost:8081/api/health
```

```text
 Container shop-prod-db-1 Running
 Container shop-prod-web-1 Running
 Container shop-prod-api-1 Recreate
 Container shop-prod-api-1 Recreated
 ...
{"status": "ok", "version": "1.1.0"}
```

Only `api` was recreated. `web` and `db` kept running, but requests that arrived during the swap got a `502`.

### A bad release, and the way back

Version `1.2.0` starts a file that does not exist:

```bash
printf 'FROM lele-shop-api:1.1.0\nCMD ["python", "missing.py"]\n' | docker build -q -t lele-shop-api:1.2.0 -
sed -i 's/^API_IMAGE=.*/API_IMAGE=lele-shop-api:1.2.0/' .env
docker compose up -d --wait
echo "exit code: $?"
curl -s -o /dev/null -w '%{http_code}\n' localhost:8081/api/products
docker compose logs api --no-log-prefix --tail 1
```

```text
 ...
dependency failed to start: container shop-prod-api-1 is unhealthy
exit code: 1
502
python: can't open file '/app/missing.py': [Errno 2] No such file or directory
```

You may get `504` instead of `502`, depending on whether the container is between two restarts.

The gate noticed, but the shop is **down**: the old container was removed before the new one proved itself. Roll back:

```bash
sed -i 's/^API_IMAGE=.*/API_IMAGE=lele-shop-api:1.1.0/' .env
docker compose up -d --wait
curl -s localhost:8081/api/health       # {"status": "ok", "version": "1.1.0"}
```

Keep this folder for the exercise, or remove everything:

```bash
docker compose down -v
docker image rm lele-shop-api:1.0.0 lele-shop-api:1.1.0 lele-shop-api:1.2.0
```

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--release-and-roll-back-on-one-server).

## Further reading

- [Use Compose in production](https://docs.docker.com/compose/how-tos/production/).
- [Extension fields](https://docs.docker.com/reference/compose-file/extension/) and
  [fragments](https://docs.docker.com/reference/compose-file/fragments/).
- [`docker compose up`](https://docs.docker.com/reference/cli/docker/compose/up/).
