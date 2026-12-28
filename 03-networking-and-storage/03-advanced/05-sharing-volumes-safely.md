# Sharing volumes safely

One container writes product images, another serves them. Both mount the same volume, and the first deployment fails with
`Permission denied`. This lesson explains who owns a volume, how to give each container only its part, and what changes when
the data must be reachable from more than one server.

## Learning objectives

- Explain where a volume's owner comes from, and fix it for a non-root container.
- Mount one folder of a volume, read-only, with `volume-subpath`.
- Say when several containers may write to one volume, and when a shared volume is the wrong tool.

## Explanation

A volume is a folder on the host, with ordinary Linux owners and permissions. When a container mounts an **empty** volume,
Docker first copies what the image has at that path, **including the owner**. If the image has nothing there, the folder
belongs to `root`. After the first file exists, Docker never touches the owner again.

So the first container to mount a volume decides who can write to it.

| Need | Option |
| --- | --- |
| The container only reads | `readonly` (or `:ro`) |
| The container needs one folder | `volume-subpath=FOLDER` |
| Start with an empty folder, without the image's files | `volume-nocopy` |

These work with `--mount type=volume,src=...,dst=...`.

## Example

### Who owns the volume

```bash
docker volume create media
docker run --rm --user 1000 -v media:/data alpine:3.25 touch /data/logo.txt
```

```text
media
touch: /data/logo.txt: Permission denied
```

`alpine` has no `/data`, so the folder belongs to `root`. The right place for the fix is the **image**: create the folder
with the right owner.

```bash
docker build -q -t uploader:1.0.0 - <<'DOCKERFILE'
FROM alpine:3.25
RUN adduser -D -u 1000 app && mkdir /data && chown app /data
USER app
DOCKERFILE
docker run --rm -v media:/data uploader:1.0.0 sh -c 'ls -ld /data; touch /data/logo.txt && echo written'
```

```text
drwxr-xr-x    2 app      root          4096 Dec 27 14:29 /data
written
```

It worked because `media` was still **empty**, so Docker copied the owner. Now repeat it with a volume that already has a
file from `root`, the usual state in production after you change an image to non-root:

```bash
docker volume create old-media
docker run --rm -v old-media:/data alpine:3.25 touch /data/old.txt
docker run --rm -v old-media:/data uploader:1.0.0 touch /data/new.txt
docker run --rm -v old-media:/data alpine:3.25 chown -R 1000:1000 /data
docker run --rm -v old-media:/data uploader:1.0.0 sh -c 'touch /data/new.txt && echo written'
```

```text
old-media
touch: /data/new.txt: Permission denied
written
```

The `chown` is a one-time migration, run by a short-lived `root` container while the application is stopped. Do not solve
it by running the application as `root`, or with `chmod 777`.

### One folder for each container

The volume holds public images and private invoices. The web server needs only the images:

```bash
docker run --rm -v media:/data uploader:1.0.0 sh -c '
  mkdir /data/images /data/invoices
  echo "LeLe logo" > /data/images/logo.txt
  echo "private" > /data/invoices/0001.txt'

docker run -d --name web -p 8080:80 \
  --mount type=volume,src=media,dst=/usr/share/nginx/html,volume-subpath=images,readonly \
  nginx:1.30-alpine
sleep 1
curl -s localhost:8080/logo.txt
docker exec web ls /usr/share/nginx/html
docker exec web touch /usr/share/nginx/html/hacked.txt
```

```text
LeLe logo
logo.txt
touch: /usr/share/nginx/html/hacked.txt: Read-only file system
```

The invoices are not hidden by a rule in nginx that someone may change: they do not exist in that container. The folder must
exist before the container starts, or Docker refuses:

```bash
docker run --rm --mount type=volume,src=media,dst=/data,volume-subpath=reports alpine:3.25 ls /data
```

```text
docker: Error response from daemon: cannot access path /var/lib/docker/volumes/media/_data/reports: lstat /var/lib/docker/volumes/media/_data/reports: no such file or directory
```

### Several writers

Docker does not coordinate writers. Two containers can mount a volume read-write at once, and what happens next depends on
the application:

- **Different files:** fine. Write to a temporary name and rename it at the end, so that a reader never sees half a file.
- **The same file:** the application must lock it. Most do not.
- **A database:** never let two servers use one data folder. PostgreSQL checks for a lock file, but that check is not made
  to protect a folder shared by containers or hosts.

### A volume has no size limit by default

```bash
docker volume create -o size=10m small-media
```

```text
Error response from daemon: create small-media: quota size requested but no quota support
```

The `size` option needs a file system with project quotas under Docker's data folder. Without one, a container that
fills its volume fills the **host's disk**, and every other container suffers. Give volumes that can grow their own disk, or
at least an alert on free space.

Clean up:

```bash
docker rm -f web
docker volume rm media old-media
docker image rm uploader:1.0.0
```

### More than one server

The `local` driver can also mount network storage: options `type=nfs` or `type=cifs` with the server's address, as shown in
[Docker's documentation](https://docs.docker.com/engine/storage/volumes/). This
lesson does not run it, because it needs a file server. Know the trade-offs before you choose it:

| Option | Fits | Watch out for |
| --- | --- | --- |
| Local volume | One server, databases | The data does not follow the container to another server |
| NFS or CIFS volume | Files shared by a few servers | Every file operation crosses the network; if the server stops, containers hang; risky for databases |
| Object storage, such as S3 | Images, uploads, backups | The application must use an API instead of files |

For product images, object storage is usually the better design: no owners, no shared disk, and any number of servers.
`lele-aws` teaches it on a local emulator.

## Exercise

Do [exercise 5](exercises/README.md#exercise-5--sharing-volumes-safely).

## Further reading

- [Volumes](https://docs.docker.com/engine/storage/volumes/), Docker Docs: subdirectories, pre-filling, and drivers.
- [`docker volume create`](https://docs.docker.com/reference/cli/docker/volume/create/), Docker Docs: driver options.
- [Creating a database cluster](https://www.postgresql.org/docs/18/creating-cluster.html), PostgreSQL documentation, on
  network file systems.
