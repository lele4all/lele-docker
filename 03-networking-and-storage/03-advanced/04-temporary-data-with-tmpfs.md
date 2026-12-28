# Temporary data with `tmpfs`

Not all data deserves a volume. Some should disappear: thumbnails in progress, test databases, decrypted files. A `tmpfs`
mount keeps them in memory. It is fast and leaves nothing behind, but it takes its space from the container's memory.

## Learning objectives

- Choose between the writable layer, `tmpfs`, and a volume for each kind of data.
- Limit a `tmpfs`, and explain what happens when you do not.
- Run a throwaway database in memory for tests, and say what those tests do not prove.

## Explanation

| | Writable layer | `tmpfs` | Volume |
| --- | --- | --- | --- |
| Lives in | Disk | Memory (and swap, if the host has it) | Disk |
| After `docker restart` | Kept | **Lost** | Kept |
| After `docker rm` | Lost | Lost | Kept, if named |
| Shared between containers | No | No | Yes |
| Counts against `--memory` | No | **Yes** | No |
| Good for | Almost nothing you care about | Scratch files, sensitive files, test data | Data you must keep |

"No" for the memory row leaves out the page cache, which the kernel can take back when memory is short. It cannot take back
`tmpfs` files.

You already used `--tmpfs` with [read-only containers](../../05-container-security/03-advanced/04-read-only-root-file-systems.md).
There the goal was security; here it is the life of the data and the memory it takes.

## Example

### No limit means half of the host's memory

```bash
docker run --rm --tmpfs /scratch alpine:3.25 df -h /scratch
```

```text
Filesystem                Size      Used Available Use% Mounted on
tmpfs                     7.9G         0      7.9G   0% /scratch
```

This host has 16 GB. The number is a maximum, not a reservation. Now fill it in a container with a memory limit, first
without and then with a size:

```bash
docker run --rm --memory 64m --memory-swap 64m --tmpfs /scratch alpine:3.25 \
  dd if=/dev/zero of=/scratch/big bs=1M count=100
echo "exit code: $?"
docker run --rm --memory 64m --memory-swap 64m --tmpfs /scratch:size=32m alpine:3.25 \
  dd if=/dev/zero of=/scratch/big bs=1M count=100
echo "exit code: $?"
```

```text
exit code: 137
dd: error writing '/scratch/big': No space left on device
33+0 records in
32+0 records out
33554432 bytes (32.0MB) copied, 0.020979 seconds, 1.5GB/s
exit code: 1
```

The same mistake with two outcomes. Without a size, the kernel **kills the process** (137), and the application's log says
nothing about files. With a size, the application gets an ordinary "disk full" error that it can handle. So always set
`size`, and add it to what the application needs when you choose `--memory`.

### It does not survive a restart

```bash
docker run -d --name worker --tmpfs /scratch:size=8m alpine:3.25 sleep 600
docker exec worker sh -c 'echo "half-done job" > /scratch/job.txt; ls /scratch'
docker restart -t 0 worker
docker exec worker ls /scratch
docker rm -f worker
```

The second `ls` prints nothing. With a restart policy this happens after every crash, so an application must be able to
start with the folder empty.

### Non-root users

```bash
docker run --rm --user 1000 --mount type=tmpfs,dst=/scratch,tmpfs-mode=700 alpine:3.25 touch /scratch/a
docker run --rm --user 1000 --tmpfs /scratch:size=8m,mode=700,uid=1000 alpine:3.25 \
  sh -c 'touch /scratch/a && ls -ld /scratch'
```

```text
touch: /scratch/a: Permission denied
drwx------    2 1000     root            60 Dec 27 14:29 /scratch
```

The mount belongs to `root` unless you say otherwise. `--mount type=tmpfs` knows only a size and a mode; `--tmpfs` also
accepts `uid` and `gid`. The default mode, `1777`, lets every user write, like `/tmp` on any Linux system.

### A test database in memory

Integration tests create a database, use it for a minute, and throw it away. Nobody needs those bytes on a disk:

```bash
docker run -d --name test-db --memory 1g --tmpfs /var/lib/postgresql:size=512m \
  -e POSTGRES_PASSWORD=not-a-real-password postgres:18-alpine
docker run -d --name disk-db --memory 1g -v disk-db-data:/var/lib/postgresql \
  -e POSTGRES_PASSWORD=not-a-real-password postgres:18-alpine
sleep 8
for db in test-db disk-db; do
  docker exec "$db" pgbench -U postgres -i -s 5 -q postgres 2> /dev/null
  echo "$db: $(docker exec "$db" pgbench -U postgres -c 4 -T 8 postgres 2> /dev/null | grep tps)"
done
docker rm -f test-db disk-db
docker volume rm disk-db-data
```

```text
test-db: tps = 7253.498491 (without initial connection time)
disk-db: tps = 5109.951852 (without initial connection time)
```

`pgbench` comes with PostgreSQL and runs small bank transactions; `tps` is transactions per second. On this host, with a
fast disk, memory won by about 40%. With a slow disk the gap is much larger, because PostgreSQL waits for the disk at
every commit. Measure on **your** CI machine before you give it the memory.

What such tests do not prove: how the database behaves on a slow or full disk, or that data survives a restart. Keep at
least one test with a real volume.

### `/dev/shm` is a `tmpfs` too

Every container has a small one that Docker creates:

```bash
docker run --rm alpine:3.25 df -h /dev/shm
docker run --rm --shm-size 256m alpine:3.25 df -h /dev/shm
```

```text
Filesystem                Size      Used Available Use% Mounted on
shm                      64.0M         0     64.0M   0% /dev/shm
Filesystem                Size      Used Available Use% Mounted on
shm                     256.0M         0    256.0M   0% /dev/shm
```

PostgreSQL uses it for parallel queries, and Chromium for its pages. "No space left on device" while the disk is half empty,
or a browser that crashes only in a container, often means these 64 MB are full.

> **Security from day one:** memory is not a safe. `tmpfs` content can be written to swap, and `root` on the host can read it
> while the container runs. It avoids leaving copies on disk; it does not encrypt anything.

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--temporary-data-with-tmpfs).

## Further reading

- [tmpfs mounts](https://docs.docker.com/engine/storage/tmpfs/), Docker Docs.
- [`docker container run`: `--shm-size`](https://docs.docker.com/reference/cli/docker/container/run/), Docker Docs.
- [`pgbench`](https://www.postgresql.org/docs/18/pgbench.html), PostgreSQL documentation.
