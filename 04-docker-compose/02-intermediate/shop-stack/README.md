# LeLe Shop stack

The example application for [04-docker-compose, level 02](../README.md). It is a small, realistic stack:

```mermaid
flowchart LR
    browser([Your browser]) -- "localhost:8080" --> web
    subgraph frontend [network: frontend]
        web["web<br/>nginx reverse proxy"]
    end
    subgraph backend [network: backend]
        db[("db<br/>PostgreSQL 18")]
        psql["psql<br/>profile: tools"]
    end
    web -- "/api/ → api:8000" --> api["api<br/>Python, builds from ./api"]
    api -- "db:5432" --> db
    psql -.-> db
    db --- volume[(db-data volume)]
```

`api` is on both networks; `web` cannot reach `db` at all.

| Service | Image | Role |
| --- | --- | --- |
| `web` | `nginx:1.30-alpine` | The only published port. Forwards `/api/` to `api` |
| `api` | built from [`api/`](api/) | A tiny products API (standard library plus psycopg). The guided project replaces it |
| `db` | `postgres:18-alpine` | Data in the `db-data` volume, seeded by [`db/init.sql`](db/init.sql) on first start |
| `psql` | `postgres:18-alpine` | A database client, started only with the `tools` profile |

## Run it

```bash
cp .env.example .env              # then change the password in .env
docker compose up -d --wait
curl -s localhost:8080/api/products
docker compose down -v            # -v also deletes the database volume
```

Each lesson of level 02 explains one part of [`compose.yaml`](compose.yaml).
