# Step 1 — Run the database alone

Start with the part that holds the data. Running PostgreSQL alone first proves the schema and the seed data before any
application code is involved, and shows exactly what Compose will automate in step 4.

Applies: [volumes](../../../../03-networking-and-storage/01-beginner/02-volumes.md) and
[environment variables](../../../../01-containers/02-intermediate/01-environment-variables.md).

## Goal

PostgreSQL 18 runs with the catalog's schema, three seed products, and data that survives the container.

## Read the schema

Open [`catalog-service/db/init.sql`](../catalog-service/db/init.sql). Three details matter:

- `generated always as identity` gives each product an ID; the application never chooses it.
- `check` constraints reject an empty name or a price of zero or less **in the database**, whatever the application
  does.
- Every statement is idempotent (`if not exists`, `where not exists`), so running the file twice does no harm. One-off
  scripts must always be safe to run again (lesson 2 of this level).

## Run it

```bash
cd ~/lele-docker/04-docker-compose/02-intermediate/guided-project/catalog-service

docker run -d --name catalog-db \
  -e POSTGRES_USER=catalog -e POSTGRES_DB=catalog -e POSTGRES_PASSWORD=not-a-real-password \
  -v catalog-db-data:/var/lib/postgresql \
  -v "$PWD/db/init.sql:/docker-entrypoint-initdb.d/init.sql:ro" \
  postgres:18-alpine
sleep 6
docker exec catalog-db psql -U catalog -d catalog -c "select id, name, price from products;"
```

```text
 id |       name        | price
----+-------------------+-------
  1 | LeLe mug          | 12.90
  2 | LeLe sticker pack |  4.50
  3 | LeLe hoodie       | 49.00
(3 rows)
```

The image ran `init.sql` because the volume was empty. Now try to break a rule:

```bash
docker exec catalog-db psql -U catalog -d catalog \
  -c "insert into products (name, price) values ('LeLe cap', -1);"
```

```text
ERROR:  new row for relation "products" violates check constraint "products_price_check"
DETAIL:  Failing row contains (4, LeLe cap, -1.00).
```

## Prove the data outlives the container

Remove the container and start a new one on the same volume, **without** the init script and with a different
password:

```bash
docker rm -f catalog-db
docker run -d --name catalog-db -e POSTGRES_PASSWORD=x \
  -v catalog-db-data:/var/lib/postgresql postgres:18-alpine
sleep 3
docker exec catalog-db psql -U catalog -d catalog -tc "select count(*) from products;"
```

```text
     3
```

The products and the `catalog` user are still there: the image only initializes an **empty** volume, so the new
variables were ignored. Remember this the day a password change "does nothing".

Clean up:

```bash
docker rm -f catalog-db
docker volume rm catalog-db-data
```

## Check yourself

- Why mount `init.sql` with `:ro`?
- What would happen if `init.sql` were not idempotent and you ran it by hand a second time?

Next: [Step 2 — A naive Dockerfile, measured](02-a-naive-dockerfile.md).
