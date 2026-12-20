# Backing up and restoring volumes

A volume keeps data when a container is removed, but not when the volume is deleted, the disk fails, or someone runs
`docker volume prune -a`. A backup you have never restored is only a hope. This lesson backs up a volume two ways and
proves each backup by restoring it.

## Learning objectives

- Back up a volume to an archive on your machine with a temporary container, and restore it into a new volume.
- Make a logical backup of PostgreSQL with `pg_dump` and restore it with `pg_restore`.
- Choose between a file-level and a logical backup, and explain why a running database needs care.

## Explanation

Docker has no `docker volume backup` command. You run a short-lived container that mounts **two** things: the volume
to back up, and a folder on your machine where the archive goes. Any image with `tar` works; `alpine` is small.

```text
docker run --rm -v VOLUME:/data:ro -v "$PWD":/backup alpine:3.25 tar -czf /backup/ARCHIVE.tar.gz -C /data .
```

There are two kinds of backup:

| | File-level (`tar` of the volume) | Logical (`pg_dump`) |
| --- | --- | --- |
| What it saves | Every file in the volume, as it is | SQL objects and rows |
| Works for | Any volume | One database engine |
| Consistent while running? | **No**: stop the database first | Yes: `pg_dump` takes a consistent snapshot |
| Restore into | The same database version | The same or a newer version |
| Size | Whole data folder, indexes included | Usually much smaller |

A database writes to many files at once. A `tar` taken while it runs can capture half of a change and fail to start
later. Stop the container, back up, start it again; or use the database's own tool. For production, use the
database's tool and a backup schedule; `04-docker-compose` level `03` and later repositories build on this.

`--volumes-from <container>` mounts every volume of another container at the same paths. It is handy when you do
not know the volume names.

## Example

Create a database with some data:

```bash
mkdir -p ~/lele-practice/backups && cd ~/lele-practice/backups

docker run -d --name shop-db -e POSTGRES_PASSWORD=not-a-real-password \
  -v shop-db-data:/var/lib/postgresql postgres:18-alpine
sleep 5
docker exec shop-db psql -U postgres \
  -c "create table products (id int primary key, name text);" \
  -c "insert into products values (1, 'LeLe mug'), (2, 'LeLe sticker');"
```

```text
CREATE TABLE
INSERT 0 2
```

### File-level backup and restore

Stop the database, archive the volume read-only, and start the database again:

```bash
docker stop shop-db
docker run --rm -v shop-db-data:/data:ro -v "$PWD":/backup alpine:3.25 \
  tar -czf /backup/shop-db-data.tar.gz -C /data .
docker start shop-db
ls -lh shop-db-data.tar.gz
```

```text
shop-db
shop-db
-rw-r--r-- 1 root root 4.7M Dec 20 04:09 shop-db-data.tar.gz
```

The archive belongs to `root` because the container wrote it as `root` (see [bind mounts](../01-beginner/03-bind-mounts.md)).
Restore it into a **new** volume, and start a second database on it to prove the backup works:

```bash
docker run --rm -v shop-db-restore:/data -v "$PWD":/backup:ro alpine:3.25 \
  tar -xzf /backup/shop-db-data.tar.gz -C /data
docker run -d --name shop-db-check -e POSTGRES_PASSWORD=not-a-real-password \
  -v shop-db-restore:/var/lib/postgresql postgres:18-alpine
sleep 3
docker exec shop-db-check psql -U postgres -c "select * from products order by id;"
```

```text
 id |     name
----+--------------
  1 | LeLe mug
  2 | LeLe sticker
(2 rows)
```

### Logical backup and restore

`pg_dump` runs inside the database container while it serves traffic. The `>` is interpreted by **your** shell, so
the dump lands on your machine:

```bash
docker exec shop-db pg_dump -U postgres --format=custom postgres > shop.dump
ls -l shop.dump
```

```text
-rw-rw-r-- 1 learner learner 1844 Dec 20 04:09 shop.dump
```

Restore it into a fresh, empty database. `-i` keeps standard input open, so `< shop.dump` reaches `pg_restore`:

```bash
docker run -d --name shop-db-new -e POSTGRES_PASSWORD=not-a-real-password postgres:18-alpine
sleep 5
docker exec -i shop-db-new pg_restore -U postgres -d postgres < shop.dump
docker exec shop-db-new psql -U postgres -c "select count(*) from products;"
```

```text
 count
-------
     2
(1 row)
```

### Find a container's volumes

```bash
docker inspect --format '{{range .Mounts}}{{.Type}} {{.Name}} -> {{.Destination}}{{"\n"}}{{end}}' shop-db
docker run --rm --volumes-from shop-db alpine:3.25 du -sh /var/lib/postgresql
```

```text
volume shop-db-data -> /var/lib/postgresql
39.2M    /var/lib/postgresql
```

Clean up everything, including the archives:

```bash
docker rm -f -v shop-db shop-db-check shop-db-new
docker volume rm shop-db-data shop-db-restore
rm -f shop.dump shop-db-data.tar.gz
```

You can delete the `root`-owned archive because the folder is yours.

> **Security from day one:** a backup holds all your data, including any personal data and password hashes. Store it
> as carefully as the database itself, never commit it to Git, and add `*.dump` and `*.tar.gz` to `.gitignore` in any
> folder where you make them.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--backup-and-restore).

## Further reading

- [Back up, restore, or migrate data volumes](https://docs.docker.com/engine/storage/volumes/#back-up-restore-or-migrate-data-volumes),
  Docker Docs.
- [Backup and restore](https://www.postgresql.org/docs/current/backup.html), PostgreSQL documentation.
