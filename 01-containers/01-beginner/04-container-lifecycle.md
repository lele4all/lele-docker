# The container lifecycle

Containers are created, started, stopped, and removed. Knowing the states and the exit codes tells you whether a
container finished its job or crashed.

## Learning objectives

- Name the states of a container and the commands that move it between them.
- Stop, start, restart, and remove containers safely.
- Read exit codes and use them to debug a container that stopped.

## Explanation

```mermaid
stateDiagram-v2
    [*] --> Created: docker create
    Created --> Running: docker start
    Running --> Exited: main process ends, or docker stop
    Exited --> Running: docker start
    Running --> Running: docker restart
    Exited --> [*]: docker rm
    Created --> [*]: docker rm
```

| Command | What it does |
| --- | --- |
| `docker create` | Create a container without starting it |
| `docker start <name>` | Start a created or exited container. Add `-a` to attach to its output |
| `docker stop <name>` | Ask the main process to stop (signal `SIGTERM`), and kill it (`SIGKILL`) after 10 seconds |
| `docker restart <name>` | Stop, then start |
| `docker rm <name>` | Remove a stopped container. `-f` stops and removes a running one |

A stopped container still exists: its writable layer and logs are kept until you remove it. That is why
`docker ps -a` can fill up with old containers, and why `--rm` is useful for one-off commands.

### Exit codes

When the main process ends, its exit code becomes the container's exit code, shown as `Exited (<code>)`.

| Code | Usual meaning |
| --- | --- |
| `0` | Success: the process finished its job |
| Other non-zero codes, often `1` | The application reported an error |
| `125` | Docker itself failed, for example a name conflict |
| `126` | The command exists but cannot be executed |
| `127` | The command was not found in the image |
| `137` | Killed with `SIGKILL` (128 + 9): `docker stop` timed out, `docker kill`, or out of memory |
| `143` | Stopped with `SIGTERM` (128 + 15) and the process did not handle it |

## Example

Follow one container through its lifecycle:

```bash
docker run -d --name web nginx:1.30-alpine
docker stop web
docker ps -a --format '{{.Names}} {{.Status}}'
```

```text
web Exited (0) Less than a second ago
```

nginx handled the stop signal and exited cleanly with `0`. The container still exists, so you can start it again:

```bash
docker start web
docker restart web
docker rm web
```

```text
web
web
Error response from daemon: cannot remove container "web": container is running: stop the container before removing or force remove
```

Docker protects running containers from `docker rm`. Use `docker rm -f web`, or stop it first.

```bash
docker rm -f web
```

Create and start as two steps, which is what `docker run` does for you:

```bash
docker create --name once alpine:3.25 echo "created, then started"
docker ps -a --format '{{.Names}} {{.Status}}'     # once Created
docker start -a once                                # created, then started
docker ps -a --format '{{.Names}} {{.Status}}'     # once Exited (0) ...
```

### Debugging a container that stopped

```bash
docker run --name fails alpine:3.25 sh -c 'echo "something went wrong" >&2; exit 3'
docker ps -a --format '{{.Names}} {{.Status}}'
docker logs fails
```

```text
something went wrong
fails Exited (3) Less than a second ago
something went wrong
```

The status shows the exit code, and `docker logs` still works on a stopped container: read it first when a
container stops unexpectedly. A command that does not exist gives `127`:

```bash
docker run --rm alpine:3.25 does-not-exist
echo $?
```

```text
docker: Error response from daemon: failed to create task for container: ... exec: "does-not-exist": executable file not found in $PATH
127
```

Clean up:

```bash
docker rm once fails
```

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--container-lifecycle).

## Further reading

- [`docker container stop` reference](https://docs.docker.com/reference/cli/docker/container/stop/).
- [`docker container rm` reference](https://docs.docker.com/reference/cli/docker/container/rm/).
