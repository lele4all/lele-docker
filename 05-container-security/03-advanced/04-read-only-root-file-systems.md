# Read-only root file systems

An attacker who gets code execution in a container usually wants to write something: a web shell, a modified
configuration, a downloaded tool. A **read-only root file system** takes that away, and it makes the container behave
exactly like its image every time it starts.

## Learning objectives

- Run a container with `--read-only` and explain what it protects against.
- Find the paths an application writes to with `docker diff`.
- Give an application writable `tmpfs` mounts only where it needs them, with a size limit.

## Explanation

`--read-only` mounts the container's root file system read-only. Only these stay writable:

- **`tmpfs` mounts** (`--tmpfs /path`): in-memory directories that disappear when the container stops. Good for
  caches, PID files, and temporary files.
- **Volumes and bind mounts** (`-v`): for data that must survive, covered in `03-networking-and-storage`.

Docker mounts each `tmpfs` with `noexec`, `nosuid`, and `nodev` by default: files written there cannot be executed,
which also stops a downloaded tool from running. Add `size=` so a runaway process cannot use up memory, because
`tmpfs` content counts against the container's memory limit.

| Option | Example | Effect |
| --- | --- | --- |
| `--read-only` | | The root file system is read-only |
| `--tmpfs PATH[:OPTIONS]` | `--tmpfs /tmp:size=16m` | A writable in-memory directory |
| `--mount type=tmpfs,...` | `--mount type=tmpfs,dst=/tmp,tmpfs-size=16m` | The same, in the longer `--mount` syntax |

### Finding what to make writable

Run the application normally, use it, and ask Docker what changed in the container's writable layer with
`docker diff`: `A` added, `C` changed, `D` deleted. Every path listed needs a `tmpfs`, a volume, or a configuration
change. Paths that only log files land in should instead log to standard output, as you saw in
[logging drivers](../../01-containers/03-advanced/03-logging-drivers.md).

Read-only is not a replacement for the other layers: a process can still read secrets, use the network, and use
memory. It removes one common attacker step and one source of configuration drift.

## Example

### What nginx writes

```bash
docker run -d --name web nginx:1.30-alpine
sleep 1
docker diff web
docker rm -f web
```

```text
C /run
A /run/nginx.pid
C /var
C /var/cache
C /var/cache/nginx
A /var/cache/nginx/proxy_temp
A /var/cache/nginx/scgi_temp
A /var/cache/nginx/uwsgi_temp
A /var/cache/nginx/client_temp
A /var/cache/nginx/fastcgi_temp
```

Two places: `/run` for the PID file and `/var/cache/nginx` for temporary request data.

### Read-only without `tmpfs` fails

```bash
docker run -d --name web --read-only nginx:1.30-alpine
sleep 1
docker logs web 2>&1 | grep emerg
docker rm -f web
```

```text
nginx: [emerg] mkdir() "/var/cache/nginx/client_temp" failed (30: Read-only file system)
```

### Read-only with `tmpfs` where needed

```bash
docker run -d --name web -p 8091:80 --read-only \
  --tmpfs /var/cache/nginx:size=16m --tmpfs /run:size=1m \
  nginx:1.30-alpine
sleep 1
curl -s http://localhost:8091 | grep -o '<title>.*</title>'
docker exec web sh -c 'echo hacked > /usr/share/nginx/html/index.html'
docker exec web df -h /var/cache/nginx /run
docker diff web
docker rm -f web
```

```text
<title>Welcome to nginx!</title>
sh: can't create /usr/share/nginx/html/index.html: Read-only file system
Filesystem                Size      Used Available Use% Mounted on
tmpfs                    16.0M         0     16.0M   0% /var/cache/nginx
tmpfs                     1.0M      4.0K   1020.0K   0% /run
```

The site works, the home page cannot be defaced, and `docker diff` prints nothing: the container is identical to its
image.

> **IPv6 hosts:** on a machine with IPv6, the nginx image's start script tries to edit
> `/etc/nginx/conf.d/default.conf` and logs that it cannot, because the file system is read-only. nginx still starts.
> Mount your own configuration file instead of letting a script change it at start.

### `tmpfs` cannot run programs

```bash
docker run --rm --read-only --tmpfs /tmp:size=16m alpine:3.25 sh -c '
  grep " /tmp " /proc/mounts
  printf "#!/bin/sh\necho hi\n" > /tmp/tool.sh && chmod +x /tmp/tool.sh
  /tmp/tool.sh'
```

```text
tmpfs /tmp tmpfs rw,nosuid,nodev,noexec,relatime,size=16384k 0 0
sh: line 3: /tmp/tool.sh: Permission denied
```

Writing worked, running did not: `noexec`.

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--read-only-root-file-systems).

## Further reading

- [`docker container run` reference](https://docs.docker.com/reference/cli/docker/container/run/): `--read-only`, `--tmpfs`, `--mount`.
- [tmpfs mounts](https://docs.docker.com/engine/storage/tmpfs/), Docker Docs.
- [`docker container diff`](https://docs.docker.com/reference/cli/docker/container/diff/), Docker Docs.
