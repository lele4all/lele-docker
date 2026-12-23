# Secrets as files

In level `02` the database password was an environment variable, and you saw that `docker inspect` prints it. Compose
**secrets** deliver the same value as a file inside the container, and only to the services that ask for it.

## Learning objectives

- Declare a secret and grant it to the services that need it.
- Use the `_FILE` convention of official images, and support it in your own application.
- Fix the permission problem that non-root containers have with secret files.
- Explain what Compose secrets protect, and what they do not.

## Explanation

A secret has two halves: the project **declares** it, and each service is **granted** it.

```yaml
services:
  api:
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password    # a path, not the password
    secrets:
      - db_password                                       # the grant
secrets:
  db_password:                                            # the declaration
    file: ./secrets/db_password.txt
```

The container finds the value in `/run/secrets/db_password`. A service without the grant has no such file.

### The application must read a file

Many official images, `postgres` included, accept `POSTGRES_PASSWORD_FILE` next to `POSTGRES_PASSWORD`. It is a
convention of those images, not a feature of Docker: your own code has to do the same. In the
[shop API](shop-stack/api/app.py) it is one function:

```python
def read_password():
    return Path(os.environ["POSTGRES_PASSWORD_FILE"]).read_text().strip()
```

`strip()` matters: most tools end a file with a newline, and a password with an extra newline is a wrong password.

### Two sources

| Source | How it reaches the container | `uid`, `gid`, `mode` | With `read_only: true` |
| --- | --- | --- | --- |
| `file: ./path` | A read-only bind mount of your file | Ignored, with a warning | Works |
| `environment: VAR` | Compose copies the value into the container | Applied | Refused |

Use `file:` by default. `environment:` suits a CI job, where secrets arrive as variables and no file should be left on
the runner.

### Permissions: the trap of file secrets

Because a file secret is a bind mount, the container sees the **owner and mode of the file on your host**. The API
runs as `nobody`, so a file with mode `600` that belongs to you is unreadable to it. The pattern used here protects the
folder and leaves the file readable:

```text
secrets/                 700   other users of the host cannot enter
secrets/db_password.txt  644   the container's user can read the mounted file
```

### What secrets protect, and what they do not

| The password no longer appears in | The password can still be read by |
| --- | --- |
| `docker inspect` and `docker compose config` | root, and anyone in the `docker` group on the host |
| The environment of the process, its children, and crash reports | Anyone who can `exec` into a container that has the grant |
| The containers of services without the grant | Whoever can read the file or its backups: it is not encrypted |

So Compose secrets reduce **accidental** leaks. They are not a vault. In production, a secret manager (AWS Secrets
Manager, HashiCorp Vault) stores the value, controls access, and records who read it, and the deployment writes the
file. The application does not change: it still reads a file.

This lesson is about secrets at **run** time. A secret needed during a **build** uses
[BuildKit secret mounts](../../02-images/02-intermediate/02-dockerignore.md) instead.

## Example

Create the configuration and a random password, then start the stack:

```bash
cd ~/lele-docker/04-docker-compose/03-advanced/shop-stack
cp .env.example .env
mkdir -m 700 secrets
openssl rand -hex 24 > secrets/db_password.txt
docker compose up -d --build --wait
curl -s localhost:8080/api/products
```

```text
[{"id": 1, "name": "LeLe mug", "price": 12.9}, {"id": 2, "name": "LeLe sticker pack", "price": 4.5}, {"id": 3, "name": "LeLe hoodie", "price": 49.0}]
```

The password never appeared on your screen or in your shell history. Look for it where level `02` leaked it:

```bash
docker inspect shop-dev-api-1 --format '{{range .Config.Env}}{{println .}}{{end}}' | grep POSTGRES
docker compose exec api ls -l /run/secrets
docker compose exec web ls /run/secrets
```

```text
POSTGRES_DB=shop
POSTGRES_PASSWORD_FILE=/run/secrets/db_password
POSTGRES_USER=shop
total 4
-rw-r--r-- 1 1000 1000 49 Dec 23 21:52 db_password
ls: /run/secrets: No such file or directory
```

`inspect` shows a path. The file has the numeric owner it has on your host (yours may differ), and `web`, which has no
grant, has no file.

### Break it with permissions

Make the file private to your user, as you would do with an SSH key:

```bash
chmod 600 secrets/db_password.txt
docker compose exec api cat /run/secrets/db_password
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/api/health
```

```text
cat: /run/secrets/db_password: Permission denied
502
```

The API's `nobody` user cannot open the file, so nginx gets no answer from it. `docker compose logs api` shows the
`PermissionError`. File sharing on macOS may treat modes differently: this output comes from Linux.

Repair it, and clean up:

```bash
chmod 644 secrets/db_password.txt
curl -s localhost:8080/api/health       # {"status": "ok"}
docker compose down -v
```

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--secrets-as-files).

## Further reading

- [Use secrets in Compose](https://docs.docker.com/compose/how-tos/use-secrets/).
- [Compose file reference: `secrets`](https://docs.docker.com/reference/compose-file/secrets/).
- [postgres image: Docker secrets](https://hub.docker.com/_/postgres).
