# Volumes

A container's writable layer is deleted with the container. A **volume** is storage that Docker manages outside any
container, so data survives when you remove, replace, or upgrade the container that uses it. Databases need volumes.

## Learning objectives

- Show that data in the writable layer is lost when a container is removed.
- Create, mount, list, inspect, and remove named volumes with `-v` and `--mount`.
- Keep a PostgreSQL database across container replacements, and explain what removes a volume.

## Explanation

```text
-v VOLUME_NAME:CONTAINER_PATH[:ro]
--mount type=volume,source=VOLUME_NAME,target=CONTAINER_PATH[,readonly]
```

Both options do the same thing. `-v` is shorter; `--mount` is more explicit and easier to read in scripts, and it is
the syntax closest to Compose files. LeLe uses `-v` in short examples and `--mount` when the options grow.

| Command | Effect |
| --- | --- |
| `docker volume create <name>` | Create an empty named volume |
| `docker volume ls` | List volumes |
| `docker volume inspect <name>` | Show details, such as where the data lives on the host |
| `docker volume rm <name>` | Remove a volume and **its data**. Refused while a container uses it |

Facts worth remembering:

- If the named volume does not exist, `docker run -v` creates it.
- A **named** volume has a name you chose. An **anonymous** volume has a random name and is created when an image
  declares a `VOLUME` and you mount nothing there, as `postgres` does.
- `docker rm -v` and `--rm` remove a container's **anonymous** volumes only. Named volumes are never removed with a
  container: you delete them on purpose with `docker volume rm`.
- When you mount an **empty** volume on a folder that has files in the image, Docker copies those files into the
  volume first. A bind mount (next lesson) never does this.
- On Linux the data lives under `/var/lib/docker/volumes/`. With Docker Desktop it lives inside Docker's virtual
  machine. Either way, manage it through containers, not by editing those files directly.

## Example

### Data in the writable layer is lost

```bash
docker run --name notes alpine:3.25 sh -c 'echo "first note" > /notes.txt'
docker rm notes
docker run --rm alpine:3.25 cat /notes.txt
```

```text
notes
cat: can't open '/notes.txt': No such file or directory
```

The new container starts from the image again. The file lived in the old container's writable layer.

### Data in a named volume survives

```bash
docker volume create notes-data
docker run --rm -v notes-data:/data alpine:3.25 sh -c 'echo "first note" >> /data/notes.txt'
docker run --rm -v notes-data:/data alpine:3.25 sh -c 'echo "second note" >> /data/notes.txt'
docker run --rm -v notes-data:/data:ro alpine:3.25 cat /data/notes.txt
```

```text
notes-data
first note
second note
```

Three containers, each removed by `--rm`, and the data is still there. `:ro` mounts the volume read-only:

```bash
docker run --rm --mount type=volume,source=notes-data,target=/data,readonly alpine:3.25 sh -c 'echo x > /data/x'
docker volume inspect notes-data
```

```text
sh: line 0: can't create /data/x: Read-only file system
[
    {
        "CreatedAt": "2026-12-20T04:08:29Z",
        "Driver": "local",
        "Labels": null,
        "Mountpoint": "/var/lib/docker/volumes/notes-data/_data",
        "Name": "notes-data",
        "Options": null,
        "Scope": "local"
    }
]
```

### A database that outlives its container

Since PostgreSQL 18, the official image keeps its data under `/var/lib/postgresql`, so that is the folder to mount:

```bash
docker run -d --name shop-db \
  -e POSTGRES_PASSWORD=not-a-real-password \
  -v shop-db-data:/var/lib/postgresql \
  postgres:18-alpine

sleep 5
docker exec shop-db psql -U postgres \
  -c "create table products (id int primary key, name text);" \
  -c "insert into products values (1, 'LeLe mug');"
```

```text
CREATE TABLE
INSERT 0 1
```

`sleep 5` gives PostgreSQL time to initialize before you connect. Now replace the container, as you would for an
upgrade:

```bash
docker rm -f shop-db
docker run -d --name shop-db \
  -e POSTGRES_PASSWORD=not-a-real-password \
  -v shop-db-data:/var/lib/postgresql \
  postgres:18-alpine

sleep 3
docker logs shop-db 2>&1 | grep Skipping
docker exec shop-db psql -U postgres -c "select * from products;"
```

```text
PostgreSQL Database directory appears to contain a database; Skipping initialization
 id |   name
----+----------
  1 | LeLe mug
(1 row)
```

The new container found the existing database in the volume and skipped initialization. Clean up, in this order:

```bash
docker rm -f shop-db
docker volume rm notes-data shop-db-data
```

> **Habit:** give every volume that holds data you care about a **name** that says what it holds, such as
> `shop-db-data`. Anonymous volumes are hard to tell apart and easy to prune by mistake.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--volumes).

## Further reading

- [Volumes](https://docs.docker.com/engine/storage/volumes/), Docker Docs.
- [postgres image: where to store data](https://hub.docker.com/_/postgres), Docker Hub.
