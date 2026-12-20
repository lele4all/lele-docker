# The `compose.yaml` file

A Compose file has a few top-level sections. `services` is the only one you always need. Each service turns into one
or more containers, and its keys map almost one to one to the `docker run` options you already know.

## Learning objectives

- Name the top-level sections of a Compose file.
- Translate `docker run` options into service keys.
- Validate a file with `docker compose config` before you run it.

## Explanation

### Top-level sections

| Section | Purpose |
| --- | --- |
| `name` | The project name. Optional: the default is the folder name |
| `services` | The containers to run. Required |
| `volumes` | Named volumes that services use |
| `networks` | Extra networks. Optional: every project gets a `default` network |

Old files often start with `version: "3.8"`. That key is **obsolete**: Compose v2 and later follow the
[Compose Specification](https://compose-spec.io/) and ignore it with a warning. Do not add it.

### From `docker run` to a service

| `docker run` option | Service key | Example |
| --- | --- | --- |
| image argument | `image` | `image: postgres:18-alpine` |
| `-p 8080:80` | `ports` | `- "8080:80"` |
| `-e NAME=value` | `environment` | `POSTGRES_DB: catalog` |
| `-v data:/path` | `volumes` | `- db-data:/var/lib/postgresql` |
| `--restart unless-stopped` | `restart` | `restart: unless-stopped` |
| command after the image | `command` | `command: ["echo", "hi"]` |
| `--name` | `container_name` | Avoid it: it prevents running two copies of the project |

Compose names containers `<project>-<service>-<number>`, such as `catalog-db-1`. You almost never need the full name,
because Compose commands take the **service name**.

### Publish ports to localhost only

`"5432:5432"` publishes the port on every network interface of your machine, so anyone on the same Wi-Fi can try your
database password. For local development, bind to `127.0.0.1`: `"127.0.0.1:5432:5432"`. It is a small habit that
prevents real incidents.

## Example

A catalog database and a one-off service, with a project name:

```bash
mkdir -p ~/lele-practice/catalog && cd ~/lele-practice/catalog
cat > compose.yaml <<'YAML'
name: catalog

services:
  db:
    image: postgres:18-alpine
    environment:
      POSTGRES_USER: catalog
      POSTGRES_PASSWORD: not-a-real-password
      POSTGRES_DB: catalog
    ports:
      - "127.0.0.1:5432:5432"
    restart: unless-stopped

  hello:
    image: alpine:3.25
    command: ["echo", "The catalog database is service db"]
YAML

docker compose config --quiet
docker compose up -d
docker compose ps -a --format 'table {{.Name}}\t{{.Status}}\t{{.Ports}}'
```

```text
NAME              STATUS                     PORTS
catalog-db-1      Up 3 seconds               127.0.0.1:5432->5432/tcp
catalog-hello-1   Exited (0) 3 seconds ago
```

`hello` printed its message and exited with `0`; that is expected for a one-off command. `ps -a` includes stopped
containers, like `docker ps -a`. Read the message and check the restart policy:

```bash
docker compose logs hello
docker inspect catalog-db-1 --format '{{.HostConfig.RestartPolicy.Name}}'
```

```text
hello-1  | The catalog database is service db
unless-stopped
```

### Let Compose catch typos

Compose validates every key against the specification. Rename `ports` to `portz` and check again:

```bash
sed -i 's/    ports:/    portz:/' compose.yaml
docker compose config --quiet
```

```text
validating /home/you/lele-practice/catalog/compose.yaml: services.db.portz false schema
```

The message names the exact path of the unknown key. Restore the file and clean up:

```bash
sed -i 's/portz/ports/' compose.yaml
docker compose down
```

> On macOS, `sed -i` needs an empty argument: `sed -i '' 's/a/b/' file`. Or edit the file in your editor.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--the-composeyaml-file).

## Further reading

- [Compose file reference: services](https://docs.docker.com/reference/compose-file/services/).
- [Compose file reference: version and name](https://docs.docker.com/reference/compose-file/version-and-name/).
