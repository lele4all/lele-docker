# Logging drivers and log rotation

`docker logs` reads what a container wrote to standard output and standard error. Where those lines go, and how much
disk they may use, is decided by the **logging driver**. The default keeps everything forever, which is a classic way
to fill a server's disk.

## Learning objectives

- Explain what a logging driver is and compare `json-file`, `local`, and `none`.
- Configure log rotation for one container and as the Engine default.
- Read logs efficiently with timestamps and time filters.

## Explanation

| Driver | Stores logs | `docker logs` works | Notes |
| --- | --- | --- | --- |
| `json-file` | JSON lines in a file per container | Yes | The default. **No rotation unless you configure it** |
| `local` | Compressed, efficient format | Yes | Rotates by default (5 files of 20 MB per container). Docker suggests it to prevent disk exhaustion |
| `none` | Nowhere | No | For containers whose output you never need |
| `syslog`, `journald`, `fluentd`, `awslogs`, `gcplogs`, ... | An external system | Yes, through dual logging | Ship logs to a central place |

Rotation options for `json-file` and `local`:

| Option | Meaning |
| --- | --- |
| `max-size` | Rotate the file when it reaches this size, for example `10m` |
| `max-file` | Keep at most this many files, the current one included |
| `compress` | Compress rotated files (`json-file` only) |

Options are set per container with `--log-driver` and `--log-opt`, or as the default for **new** containers in the
Engine's `daemon.json`. Existing containers keep the configuration they were created with.

In production, logs usually leave the host: a log shipper or a driver sends them to a central system where they are
searchable after the container is gone. On a single host, rotation is the minimum.

> **Docker Desktop:** the log files live inside Docker Desktop's virtual machine, and `daemon.json` is edited in
> **Settings → Docker Engine**.

## Example

### The default keeps everything

Start a container that writes about 100 bytes per line as fast as it can, and look at its log file after 3 seconds:

```bash
docker info --format '{{.LoggingDriver}}'                                  # json-file
docker run -d --name chatty alpine:3.25 sh -c \
  'i=0; while true; do i=$((i+1)); echo "line $i: $(head -c 100 /dev/zero | tr "\0" x)"; done'
sleep 3
sudo ls -l "$(dirname "$(docker inspect chatty --format '{{.LogPath}}')")"
docker inspect chatty --format '{{.HostConfig.LogConfig.Type}} {{json .HostConfig.LogConfig.Config}}'
docker rm -f chatty
```

```text
-rw------- 1 root root    3384 Dec 20 03:52 config.v2.json
-rw-r----- 1 root root 1054394 Dec 20 03:52 dd7389853ebb...-json.log
-rw------- 1 root root    1479 Dec 20 03:52 hostconfig.json
json-file {}
```

One megabyte in three seconds, and no limit (`{}`). A chatty service at this rate fills a 100 GB disk in about
three and a half days. Each line is stored as JSON:

```text
{"log":"hello\n","stream":"stdout","time":"2026-12-20T03:52:27.151534239Z"}
```

### Rotation for one container

```bash
docker run -d --name chatty --log-opt max-size=1m --log-opt max-file=3 alpine:3.25 sh -c \
  'i=0; while true; do i=$((i+1)); echo "line $i: $(head -c 100 /dev/zero | tr "\0" x)"; done'
sleep 8
sudo ls -l "$(dirname "$(docker inspect chatty --format '{{.LogPath}}')")" | grep json.log
docker rm -f chatty
```

```text
-rw-r----- 1 root root  669778 Dec 20 03:52 1445312284fa...-json.log
-rw-r----- 1 root root 1000132 Dec 20 03:52 1445312284fa...-json.log.1
-rw-r----- 1 root root 1000030 Dec 20 03:52 1445312284fa...-json.log.2
```

At most three files of about 1 MB: the oldest lines are deleted as new ones arrive. `docker logs` still reads all
three files.

### Other drivers

```bash
docker run -d --name local-logs --log-driver local --log-opt max-size=10m alpine:3.25 \
  sh -c 'echo hello from the local driver; sleep 300'
docker logs local-logs                     # hello from the local driver
docker rm -f local-logs

docker run -d --name silent --log-driver none alpine:3.25 sh -c 'echo you will not see this; sleep 300'
docker logs silent
docker rm -f silent
```

```text
Error response from daemon: configured logging driver does not support reading
```

### The Engine default

On Linux, create or edit `/etc/docker/daemon.json` (on Docker Desktop: **Settings → Docker Engine**):

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

Restart the Engine (`sudo systemctl restart docker`; this stops running containers that have no restart policy),
then check a new container:

```bash
docker run -d --name check alpine:3.25 sleep 30
docker inspect check --format '{{.HostConfig.LogConfig.Type}} {{json .HostConfig.LogConfig.Config}}'
docker rm -f check
```

```text
json-file {"max-file":"3","max-size":"10m"}
```

### Reading logs efficiently

```bash
docker run -d --name ts alpine:3.25 sh -c 'echo first; sleep 2; echo second; sleep 300'
sleep 3
docker logs --timestamps ts
docker logs --since 2s ts
docker rm -f ts
```

```text
2026-12-20T03:52:17.696655457Z first
2026-12-20T03:52:19.697465325Z second
second
```

`--since` and `--until` accept durations (`10m`) or timestamps. Combined with `--tail` and `grep`, they keep you from
scrolling through gigabytes during an incident.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--logging-drivers).

## Further reading

- [Configure logging drivers](https://docs.docker.com/engine/logging/configure/), Docker Docs.
- [Local file logging driver](https://docs.docker.com/engine/logging/drivers/local/), Docker Docs.
- [JSON File logging driver](https://docs.docker.com/engine/logging/drivers/json-file/), Docker Docs.
