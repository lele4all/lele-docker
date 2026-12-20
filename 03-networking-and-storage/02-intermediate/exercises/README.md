# Exercises — 02 Intermediate

One exercise per lesson. Try each one before you open the solution. Clean up the containers, volumes, and networks
you create at the end of each exercise.

## Exercise 1 — User-defined networks

Lesson: [User-defined networks](../01-user-defined-networks.md)

1. Create two networks, `catalog-net` and `orders-net`.
2. Run nginx as `catalog` on `catalog-net`, and `alpine:3.25 sleep 600` as `orders` on `orders-net`.
3. Show that `orders` cannot reach `http://catalog`.
4. Without restarting anything, let `orders` reach `catalog`. Prove it, and list the containers on `catalog-net`.
5. Disconnect `orders` again. Then try to remove `catalog-net` while `catalog` still runs. What happens?
6. Clean up the containers and both networks.

<details>
<summary>Solution</summary>

```bash
docker network create catalog-net
docker network create orders-net
docker run -d --name catalog --network catalog-net nginx:1.30-alpine
docker run -d --name orders --network orders-net alpine:3.25 sleep 600

docker exec orders wget -qO- -T 3 http://catalog          # wget: bad address 'catalog'

docker network connect catalog-net orders
docker exec orders wget -qO- -T 3 http://catalog | grep title
docker network inspect --format '{{range .Containers}}{{.Name}} {{end}}' catalog-net
```

```text
<title>Welcome to nginx!</title>
orders catalog
```

```bash
docker network disconnect catalog-net orders
docker network rm catalog-net
```

```text
Error response from daemon: error while removing network: network catalog-net has active endpoints (name:"catalog" id:"4dcbf39fe87e")
exit status 1
```

Docker refuses to remove a network that a container uses, so you cannot cut a running container off by accident.

```bash
docker rm -f catalog orders
docker network rm catalog-net orders-net
```

</details>

## Exercise 2 — Service discovery

Lesson: [Service discovery with Docker DNS](../02-service-discovery.md)

1. On a network `catalog-net`, run two nginx containers, `catalog-1` and `catalog-2`, that share the alias `catalog`.
   Change each one's home page so it prints `replica-1` or `replica-2`.
2. From a temporary `alpine:3.25` container, request `http://catalog` six times in a row. Which replicas answer?
3. Stop `catalog-1` and request `http://catalog` three more times. What changes?
4. A teammate's application container has `DATABASE_HOST=localhost` and cannot connect to the `catalog-db` container
   on the same network. Explain the problem and the fix in two sentences.
5. Clean up.

<details>
<summary>Solution</summary>

```bash
docker network create catalog-net
docker run -d --name catalog-1 --network catalog-net --network-alias catalog nginx:1.30-alpine
docker run -d --name catalog-2 --network catalog-net --network-alias catalog nginx:1.30-alpine
docker exec catalog-1 sh -c 'echo replica-1 > /usr/share/nginx/html/index.html'
docker exec catalog-2 sh -c 'echo replica-2 > /usr/share/nginx/html/index.html'

docker run --rm --network catalog-net alpine:3.25 sh -c 'for i in 1 2 3 4 5 6; do wget -qO- http://catalog; done'
```

```text
replica-2
replica-2
replica-1
replica-2
replica-2
replica-1
```

Both replicas answer, in no fixed order: the DNS server returns both addresses in a random order, and the client
uses the first one. This spreads load, but it is not a real load balancer: it does not count connections or
check health.

```bash
docker stop catalog-1
docker run --rm --network catalog-net alpine:3.25 sh -c 'for i in 1 2 3; do wget -qO- http://catalog; done'
```

```text
replica-2
replica-2
replica-2
```

A stopped container leaves the network, so its address is no longer returned. Only `replica-2` answers.

Question 4: inside a container, `localhost` is the container itself, so the application looks for PostgreSQL in its
own container. Set `DATABASE_HOST=catalog-db` and use the container port, `5432`.

```bash
docker rm -f catalog-1 catalog-2
docker network rm catalog-net
```

</details>

## Exercise 3 — Backup and restore

Lesson: [Backing up and restoring volumes](../03-backup-and-restore.md)

1. In `~/lele-practice/backups`, run `postgres:18-alpine` as `catalog-db` with the volume `catalog-db-data`. Create a
   table `categories (name text)` with three rows.
2. Make a **file-level** backup of the volume to `catalog-db-data.tar.gz`, safely.
3. Restore it into the volume `catalog-db-data-restored`, start `catalog-db-restored` on it, and count the rows.
4. Make a **logical** backup as plain SQL, `catalog.sql`, while `catalog-db` runs. Restore it into a new, empty
   container `catalog-db-sql` with `psql`, and count the rows.
5. You must move this database to PostgreSQL 19 next year. Which backup do you use, and why?
6. Clean up everything, including both backup files.

<details>
<summary>Solution</summary>

```bash
mkdir -p ~/lele-practice/backups && cd ~/lele-practice/backups
docker run -d --name catalog-db -e POSTGRES_PASSWORD=not-a-real-password \
  -v catalog-db-data:/var/lib/postgresql postgres:18-alpine
sleep 5
docker exec catalog-db psql -U postgres \
  -c "create table categories (name text); insert into categories values ('mugs'), ('stickers'), ('t-shirts');"

docker stop catalog-db
docker run --rm -v catalog-db-data:/data:ro -v "$PWD":/backup alpine:3.25 \
  tar -czf /backup/catalog-db-data.tar.gz -C /data .
docker start catalog-db

docker run --rm -v catalog-db-data-restored:/data -v "$PWD":/backup:ro alpine:3.25 \
  tar -xzf /backup/catalog-db-data.tar.gz -C /data
docker run -d --name catalog-db-restored -e POSTGRES_PASSWORD=not-a-real-password \
  -v catalog-db-data-restored:/var/lib/postgresql postgres:18-alpine
sleep 3
docker exec catalog-db-restored psql -U postgres -tA -c "select count(*) from categories;"   # 3
```

"Safely" means stopping the database first, so that the archive is consistent, and mounting the volume read-only in
the backup container. The restore needs no `docker volume create`: `-v` creates the volume.

```bash
docker exec catalog-db pg_dump -U postgres postgres > catalog.sql
docker run -d --name catalog-db-sql -e POSTGRES_PASSWORD=not-a-real-password postgres:18-alpine
sleep 5
docker exec -i catalog-db-sql psql -U postgres -q < catalog.sql
docker exec catalog-db-sql psql -U postgres -tA -c "select count(*) from categories;"        # 3
```

The restore prints one small `set_config` table: the dump runs `select pg_catalog.set_config(...)` at its start.

Question 5: the logical backup. A file-level backup contains PostgreSQL 18's on-disk format, which PostgreSQL 19 cannot
open directly. A dump is SQL, which a newer version can load. (For large databases, PostgreSQL also offers
`pg_upgrade`; see its documentation.)

```bash
docker rm -f -v catalog-db catalog-db-restored catalog-db-sql
docker volume rm catalog-db-data catalog-db-data-restored
rm -f catalog-db-data.tar.gz catalog.sql
```

</details>
