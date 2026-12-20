# Services, networks, and volumes

Compose gives every project its own network, so services find each other by **service name**. Named volumes keep data
when containers are replaced. Topic [`03-networking-and-storage`](../../03-networking-and-storage/README.md) explains how both work; this lesson shows how to use
them from a Compose file.

## Learning objectives

- Connect one service to another by its service name.
- Keep a database's data in a named volume, and prove it survives `down` and `up`.
- Know exactly when `down -v` destroys data.

## Explanation

### The default network

`docker compose up` creates a network called `<project>_default` and attaches every service to it. Docker's embedded
DNS server answers each **service name** with the address of its container. So inside the project:

- the web server reaches the database at host `db`, port `5432`, the **container** port;
- published ports (`ports:`) are only needed for traffic coming from **your machine**, not between services.

Never use container IP addresses: they change every time a container is recreated. Use service names.

### Named volumes

A named volume is declared twice: under the top-level `volumes:` key, and under the service that mounts it.
Compose prefixes it with the project name, for example `shop-basics_db-data`.

| Command | Containers | Networks | Named volumes |
| --- | --- | --- | --- |
| `docker compose stop` | Stopped, kept | Kept | Kept |
| `docker compose down` | Removed | Removed | **Kept** |
| `docker compose down -v` | Removed | Removed | **Removed** |

`down -v` is the "reset my local database" command. Never run it on a machine whose data you care about.

> Since PostgreSQL 18, the official image keeps its data under `/var/lib/postgresql/18/docker`. Mount the volume at
> `/var/lib/postgresql`, as below. Older tutorials mount `/var/lib/postgresql/data`, which does not work with 18.

## Example

```bash
mkdir -p ~/lele-practice/shop-basics && cd ~/lele-practice/shop-basics
cat > compose.yaml <<'YAML'
services:
  web:
    image: nginx:1.30-alpine
    ports:
      - "8080:80"

  db:
    image: postgres:18-alpine
    environment:
      POSTGRES_PASSWORD: not-a-real-password
      POSTGRES_DB: shop
    volumes:
      - db-data:/var/lib/postgresql

volumes:
  db-data:
YAML

docker compose up -d
```

```text
 Volume shop-basics_db-data Creating
 Network shop-basics_default Creating
 Volume shop-basics_db-data Created
 Network shop-basics_default Created
 ...
 Container shop-basics-db-1 Started
```

### Service names are host names

From the `web` container, look up `db`:

```bash
docker compose exec web getent hosts db
```

```text
172.19.0.3        db  db
```

Now connect over the network, as an application would. `run` starts a second, temporary container from the `db`
service, used here only as a `psql` client. Over the network, PostgreSQL asks for the password:

```bash
docker compose run --rm -e PGPASSWORD=not-a-real-password db \
  psql -h db -U postgres -d shop -c "select current_database(), inet_server_addr();"
```

```text
 current_database | inet_server_addr
------------------+------------------
 shop             | 172.19.0.3
(1 row)
```

`PGPASSWORD` is fine for a local exercise with a fake value; level `02` moves passwords out of the file.

### Data survives `down`

```bash
docker compose exec db psql -U postgres -d shop \
  -c "create table products (name text); insert into products values ('LeLe mug');"
docker compose down
docker compose up -d
docker compose exec db psql -U postgres -d shop -tc "select name from products;"
```

```text
CREATE TABLE
INSERT 0 1
...
 LeLe mug
```

If `psql` answers `the database system is starting up`, wait a few seconds and run it again. The containers were
replaced, but the volume, and the mug, were kept. Now reset everything:

```bash
docker compose down -v
docker volume ls --filter name=shop-basics
```

```text
...
 Volume shop-basics_db-data Removed
DRIVER    VOLUME NAME
```

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--services-networks-and-volumes).

## Further reading

- [Networking in Compose](https://docs.docker.com/compose/how-tos/networking/).
- [Compose file reference: volumes](https://docs.docker.com/reference/compose-file/volumes/).
- [postgres image: `PGDATA` and PostgreSQL 18](https://hub.docker.com/_/postgres).
