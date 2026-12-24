# One stack, several environments

Development needs a build, live reload, and a database port for your SQL client. Production needs none of them, and
adds limits and restarts. Two complete Compose files would drift apart within weeks. Compose can instead **merge**
a shared file with a small one per environment.

## Learning objectives

- Explain which files Compose reads, with and without `-f`.
- Predict the result of a merge for single values, maps, and lists.
- Replace or remove an inherited value with `!override` and `!reset`.
- Check the final configuration before you apply it.

## Explanation

### Which files are used

| Command | Files merged, in order |
| --- | --- |
| `docker compose up` | `compose.yaml`, then `compose.override.yaml` if it exists |
| `docker compose -f compose.yaml -f compose.prod.yaml up` | Exactly those two. The override file is **ignored** |
| `COMPOSE_FILE=compose.yaml:compose.prod.yaml docker compose up` | The same two. It also works from `.env` |

The last file wins. The [shop stack](shop-stack/README.md) uses this to make development the short command:

| | `compose.yaml` (base) | `compose.override.yaml` (development) | `compose.prod.yaml` (production) |
| --- | --- | --- | --- |
| Project name | | `shop-dev` | `shop-prod` |
| `web` port | | `127.0.0.1:8080` | `80`, on every interface |
| `api` image | `lele-shop-api:dev` | built from `./api`, with `watch` | a released version, required |
| `db` port | | `127.0.0.1:5432` | |
| Restart, limits, log rotation | | | yes |
| Networks, health checks, secret | yes | | |

Different project names give each mode its own containers, networks, and **database volume**.

### How values merge

| Kind of value | Rule | Example keys |
| --- | --- | --- |
| Single value | The last file replaces it | `image`, `restart`, `mem_limit` |
| Map | Merged key by key | `environment`, `labels`, `deploy` |
| `command`, `entrypoint`, `healthcheck.test` | Replaced as a whole | |
| Other lists | **Appended** | `ports`, `cap_drop`, `security_opt` |
| `volumes` | Merged by path in the container | |

Lists are the surprise. An environment file **cannot remove a port by leaving it out**, and a "changed" port is a second
port. That gives the main design rule:

> Put in the base only what is true in every environment. Add in the other files; avoid having to remove.

That is why the base publishes no port and has no `build:`. When you cannot change the base, two YAML tags help:

| Tag | Effect |
| --- | --- |
| `ports: !override [...]` | Use this list instead of the merged one |
| `ports: !reset []` | Remove the inherited value |

### Files, profiles, or `include`?

| You want to | Use |
| --- | --- |
| Change **how** a service runs per environment | Several files, this lesson |
| Choose **whether** an optional service runs | [Profiles](../02-intermediate/04-profiles.md) |
| Combine separate applications, each with its own Compose file | [`include`](https://docs.docker.com/compose/how-tos/multiple-compose-files/include/) |

Keep differences small. Each one is something you did not test in development.

## Example

### See a list being appended

```bash
mkdir -p ~/lele-practice/merge && cd ~/lele-practice/merge
cat > compose.yaml <<'YAML'
name: merge-demo
services:
  web:
    image: nginx:1.30-alpine
    environment:
      LOG_LEVEL: info
      REGION: eu
    ports:
      - "127.0.0.1:8080:80"
YAML

cat > compose.staging.yaml <<'YAML'
services:
  web:
    environment:
      LOG_LEVEL: debug
    ports:
      - "127.0.0.1:9090:80"
YAML

docker compose -f compose.yaml -f compose.staging.yaml config | grep -E 'LOG_LEVEL|REGION|published'
```

```text
      LOG_LEVEL: debug
      REGION: eu
        published: "8080"
        published: "9090"
```

The variables merged by key, but both ports are published. Now replace the list:

```bash
sed -i 's/ports:/ports: !override/' compose.staging.yaml
docker compose -f compose.yaml -f compose.staging.yaml config | grep published
```

```text
        published: "9090"
```

### Compare the two modes of the shop

You need the `.env` file and the secret from [lesson 1](01-secrets.md). `config` prints the merged result and starts
nothing:

```bash
cd ~/lele-docker/04-docker-compose/03-advanced/shop-stack
docker compose config > /tmp/dev.yaml
docker compose -f compose.yaml -f compose.prod.yaml config > /tmp/prod.yaml
grep -E '^name|image:|published|host_ip|restart:' /tmp/dev.yaml
grep -E '^name|image:|published|host_ip|restart:' /tmp/prod.yaml
```

```text
name: shop-dev
    image: lele-shop-api:dev
    image: postgres:18-alpine
        host_ip: 127.0.0.1
        published: "5432"
    image: nginx:1.30-alpine
        host_ip: 127.0.0.1
        published: "8080"
name: shop-prod
    restart: unless-stopped
    image: lele-shop-api:1.0.0
    restart: unless-stopped
    image: postgres:18-alpine
    restart: unless-stopped
    image: nginx:1.30-alpine
        published: "80"
```

`diff /tmp/dev.yaml /tmp/prod.yaml` shows everything else. Read that diff in a review: it is the exact list of ways in
which production differs from what developers run.

> `config` prints interpolated values. With passwords in `.env` it would print them too, so do not paste its output in
> a ticket. With secrets it prints only the path of the file.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--one-stack-several-environments).

## Further reading

- [Merge Compose files](https://docs.docker.com/compose/how-tos/multiple-compose-files/merge/).
- [Compose file reference: merge rules, `!reset`, and `!override`](https://docs.docker.com/reference/compose-file/merge/).
