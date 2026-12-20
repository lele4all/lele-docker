# Resource limits

By default a container can use all the memory and CPU of the machine. One leaking or busy container can then slow
down or crash everything else. Limits keep each container within its budget.

## Learning objectives

- Limit memory, CPU, and the number of processes of a container.
- Watch resource usage with `docker stats`.
- Recognize an out-of-memory kill and explain what happened.

## Explanation

Docker sets limits with Linux **cgroups**.

| Option | Example | Effect |
| --- | --- | --- |
| `--memory` | `--memory 256m` | Hard memory limit. Above it, the kernel kills a process in the container |
| `--memory-swap` | `--memory-swap 256m` | Memory plus swap. Equal to `--memory` means no swap |
| `--cpus` | `--cpus 0.5` | At most half of one CPU core on average. The process is slowed down, never killed |
| `--pids-limit` | `--pids-limit 100` | Maximum number of processes. Protects against fork bombs |

The difference matters: **CPU is compressible** (too much use means the process runs slower) and **memory is not**
(too much use means the process is killed). An out-of-memory kill shows as exit code `137` and `OOMKilled: true`.

How to choose values: measure the real usage with `docker stats` under a realistic load, then set the memory limit
with headroom above the peak. The same thinking applies to Kubernetes requests and limits later.

> **Docker Desktop:** the containers share the memory and CPUs of Docker Desktop's virtual machine, set in
> **Settings → Resources**. A container cannot use more than the virtual machine has.

## Example

Start nginx with limits and look at its usage:

```bash
docker run -d --name limited --memory 128m --cpus 0.5 nginx:1.30-alpine
docker stats --no-stream limited
```

```text
CONTAINER ID   NAME      CPU %     MEM USAGE / LIMIT   MEM %     NET I/O     BLOCK I/O   PIDS
5023af431dd8   limited   0.00%     5.234MiB / 128MiB   4.09%     0B / 126B   0B / 0B     5
```

Without `--no-stream`, `docker stats` refreshes live until you press `Ctrl+C`. Limits can be changed on a running
container:

```bash
docker update --memory 256m --memory-swap 256m limited
docker rm -f limited
```

### An out-of-memory kill

This container tries to hold 200 MB in a 64 MB limit:

```bash
docker run --name hungry --memory 64m --memory-swap 64m \
  alpine:3.25 sh -c 'echo "allocating..."; head -c 200m /dev/zero | tail > /dev/null'
echo $?
docker inspect hungry --format 'exit={{.State.ExitCode}} oom={{.State.OOMKilled}}'
```

```text
allocating...
Killed
137
exit=137 oom=true
```

`tail` keeps the last line in memory, and `/dev/zero` has no line breaks, so it keeps growing until the kernel kills it.
In real life the cause is a memory leak or a limit set too low; the symptom is the same.

```bash
docker rm hungry
```

### CPU is slowed down, not killed

```bash
docker run --rm --cpus 0.5 alpine:3.25 \
  sh -c 'time sh -c "i=0; while [ \$i -lt 300000 ]; do i=\$((i+1)); done"'
```

```text
real    0m 0.76s
user    0m 0.40s
```

The same loop without `--cpus` takes about `0.40s` of real time: the CPU work (`user`) is the same, but with half a
CPU it took twice as long to finish. Your numbers depend on your machine.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--resource-limits).

## Further reading

- [Resource constraints](https://docs.docker.com/engine/containers/resource_constraints/), Docker Docs.
- [`docker container stats` reference](https://docs.docker.com/reference/cli/docker/container/stats/).
