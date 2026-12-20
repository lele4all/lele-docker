# PID 1 and signals

In [exercise 4 of level 01](../01-beginner/exercises/README.md#exercise-4--container-lifecycle), `docker stop` took
10 seconds on `sleep` and less than one on nginx. This lesson explains why, and why it matters for every service you
put in a container.

## Learning objectives

- Explain what signals are and which ones Docker sends.
- Explain the two jobs of PID 1 in Linux, and why most applications are not written to do them.
- Use `--init` to get signal forwarding and zombie reaping without changing the image.

## Explanation

### Signals

A **signal** is a short message the kernel delivers to a process. The ones you meet with containers:

| Signal | Number | Sent by | Usual meaning |
| --- | --- | --- | --- |
| `SIGTERM` | 15 | `docker stop`, Kubernetes, systemd | Please finish your work and exit |
| `SIGINT` | 2 | `Ctrl+C` in a terminal | Interrupt |
| `SIGHUP` | 1 | `docker kill --signal SIGHUP` | Often: reload the configuration |
| `SIGKILL` | 9 | `docker kill`, `docker stop` after the timeout | Die now. Cannot be caught or ignored |

A process can **handle** a signal (run its own code), **ignore** it, or let the kernel apply the **default action**,
which for `SIGTERM` and `SIGINT` is to terminate.

### PID 1 is special

The first process in a container gets process ID 1, the same role `init` or `systemd` has on a Linux machine.
The kernel treats PID 1 differently in two ways:

1. **No default signal actions.** A signal that PID 1 has no handler for is simply ignored. `sleep` has no handler
   for `SIGTERM`: as a normal process it would die, as PID 1 it ignores the signal. Docker waits 10 seconds and sends
   `SIGKILL`: exit code `137`.
2. **Orphans are adopted by PID 1.** When a process's parent exits, the process is re-parented to PID 1. When an adopted
   process ends, PID 1 must **reap** it (collect its exit status with `wait`). Otherwise it stays in the process table
   as a **zombie**. A few zombies are harmless; thousands exhaust the process table, and `--pids-limit` counts them.

Real init systems do both jobs. Most applications (a Java, Python, or Node.js server) were written to be a normal
process, not PID 1. Some handle `SIGTERM` themselves; very few reap orphans.

### `--init`

`docker run --init` starts a tiny init process, [tini](https://github.com/krallin/tini) (shipped with Docker as
`docker-init`), as PID 1. It runs your command as its child, forwards signals to it, and reaps zombies.

```mermaid
flowchart LR
    subgraph without["Without --init"]
        s1["docker stop"] -- SIGTERM --> a1["PID 1: your app<br/>(no handler: ignored)"]
    end
    subgraph with["With --init"]
        s2["docker stop"] -- SIGTERM --> i2["PID 1: docker-init"]
        i2 -- "forwards SIGTERM" --> a2["PID 7: your app<br/>(default action: exit)"]
    end
```

`--init` fixes processes that do not handle signals at all. It does not make an application shut down *gracefully*:
that is the application's job, covered in the [next lesson](02-graceful-shutdown.md).

## Example

### `sleep` as PID 1 ignores `SIGTERM`

```bash
docker run -d --name sleeper alpine:3.25 sleep 300
docker exec sleeper ps
time docker stop sleeper
docker inspect sleeper --format '{{.State.ExitCode}}'
docker rm sleeper
```

```text
PID   USER     TIME  COMMAND
    1 root      0:00 sleep 300
    7 root      0:00 ps
real    0m10.119s
137
```

### The same command with `--init`

```bash
docker run -d --init --name sleeper alpine:3.25 sleep 300
docker exec sleeper ps
time docker stop sleeper
docker inspect sleeper --format '{{.State.ExitCode}}'
docker rm sleeper
```

```text
PID   USER     TIME  COMMAND
    1 root      0:00 /sbin/docker-init -- sleep 300
    7 root      0:00 sleep 300
    8 root      0:00 ps
real    0m0.125s
143
```

`docker-init` is PID 1 and `sleep` is a normal process again, so the default action applies: it dies on `SIGTERM`
(128 + 15 = `143`) right away.

### A zombie, and how `--init` reaps it

The subshell `( ... &)` starts `sleep 1` and exits at once, so `sleep 1` is orphaned and adopted by PID 1.
PID 1 is `sleep 300` (thanks to `exec`), which never calls `wait`:

```bash
docker run -d --name zombies alpine:3.25 sh -c '(sleep 1 &); exec sleep 300'
sleep 3
docker exec zombies ps -o pid,ppid,stat,comm
docker rm -f zombies
```

```text
PID   PPID  STAT COMMAND
    1     0 S    sleep
    8     1 Z    sleep
    9     0 R    ps
```

`Z` is a zombie: the process finished two seconds ago but was never reaped. With `--init`:

```bash
docker run -d --init --name zombies alpine:3.25 sh -c '(sleep 1 &); exec sleep 300'
sleep 3
docker exec zombies ps -o pid,ppid,stat,comm
docker rm -f zombies
```

```text
PID   PPID  STAT COMMAND
    1     0 S    docker-init
    8     1 S    sleep
   11     0 R    ps
```

No zombie: `docker-init` reaped it.

> **In images:** `--init` is a runtime option, so whoever runs the container must remember it. Images can install
> `tini` and use it in their `ENTRYPOINT` instead (`02-images`). Docker Compose has `init: true`, and Kubernetes
> solves the same problem differently, which `lele-kubernetes` covers.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--pid-1-and-signals).

## Further reading

- [`docker container run` reference](https://docs.docker.com/reference/cli/docker/container/run/): `--init`, `--stop-signal`, `--stop-timeout`.
- [tini](https://github.com/krallin/tini): what it does and why.
- `man 7 signal`: the list of signals and their default actions.
