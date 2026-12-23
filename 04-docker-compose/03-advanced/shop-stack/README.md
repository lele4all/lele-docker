# LeLe Shop stack, ready for two environments

The example application for [04-docker-compose, level 03](../README.md). The services are the same as in the
[level 02 stack](../../02-intermediate/shop-stack/README.md): nginx, a Python API, and PostgreSQL. What changes is how
they are configured.

```mermaid
flowchart LR
    base["compose.yaml<br/>services, networks, health checks, secret"]
    dev["compose.override.yaml<br/>build, watch, local ports"]
    prod["compose.prod.yaml<br/>released image, restart, limits, log rotation"]
    base --> shopdev(["project shop-dev"])
    dev -- "added automatically" --> shopdev
    base --> shopprod(["project shop-prod"])
    prod -- "added with -f" --> shopprod
```

| File | Contains |
| --- | --- |
| [`compose.yaml`](compose.yaml) | What is true everywhere. It publishes no port |
| [`compose.override.yaml`](compose.override.yaml) | Development only |
| [`compose.prod.yaml`](compose.prod.yaml) | Production only |
| `.env` | Configuration that is not secret. Copied from [`.env.example`](.env.example), ignored by Git |
| `secrets/db_password.txt` | The database password. You create it, and Git ignores the folder |

## Run it

```bash
cp .env.example .env
mkdir -m 700 secrets
openssl rand -hex 24 > secrets/db_password.txt
docker compose up -d --build --wait
curl -s localhost:8080/api/products
docker compose down -v            # -v also deletes the database volume
```

[Lesson 3](../03-release-and-roll-back.md) runs it in production mode.

## Engineering Decisions

| Problem | Decision | Alternatives | Trade-offs and reasons |
| --- | --- | --- | --- |
| Password delivery | A Compose secret from a file | Environment variable; a secret from an environment variable | Not visible in `docker inspect`. A file source also works with `read_only: true`, which an environment source does not |
| Reading the password | The API reads the file on every connection | Read once at startup | A rotated password works without a restart. It costs one small file read per connection |
| Environments | A base file plus one file per environment | One file with profiles; a full copy per environment | Copies drift apart. Profiles switch services on and off, but cannot change one service |
| Default mode | Development, through `compose.override.yaml` | Name every file with `-f` | The daily command stays short. The risk is running development mode on a server, so the server sets `COMPOSE_FILE` |
| Project names | `shop-dev` and `shop-prod` | One name | The two modes never share a database volume, even on the same machine |
| API image in production | A required, versioned `API_IMAGE`, never a build | Build on the server | The server runs what was tested, and a rollback is a change of version |

### Limitations

- Updating a service stops it for a moment: one server and one container per service.
- No TLS. A public server needs a certificate, on this proxy or in front of it.
- The secret is a plain file on the host. Anyone with root or Docker access on that host can read it.
- The API connects as the database owner. A real service would use a role with fewer privileges.
- Backups are not included: see [backup and restore](../../../03-networking-and-storage/02-intermediate/03-backup-and-restore.md).
