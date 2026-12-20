# Graceful shutdown

Containers are stopped all the time: every deployment, scale-down, and host reboot stops some. A **graceful
shutdown** finishes in-flight work, closes connections, and exits on its own before the platform loses patience.
This lesson shows the three things that break it and how to fix each one.

## Learning objectives

- Recognize a shell wrapper that swallows `SIGTERM`, and fix it with `exec`.
- Handle `SIGTERM` in a script with `trap`, and avoid the delay caused by a blocking command.
- Tune the stop timeout and the stop signal, and send other signals with `docker kill`.

## Explanation

```mermaid
sequenceDiagram
    participant D as docker stop
    participant P as PID 1
    D->>P: SIGTERM (or the configured stop signal)
    Note over P: Stop accepting work,<br/>finish in-flight requests,<br/>close connections
    P-->>D: exit 0 (graceful)
    Note over D: If still running after the timeout (default 10 s)
    D->>P: SIGKILL: exit 137
```

Three common ways to break it:

| Problem | Symptom | Fix |
| --- | --- | --- |
| A shell script is PID 1 and starts the app as a child | `sh` gets `SIGTERM`, the app never does: 10 s, then `137` | Start the app with `exec`, so it **replaces** the shell and becomes PID 1 |
| The app has no `SIGTERM` handler and is PID 1 | Ignored: 10 s, then `137` | Add a handler in the app, or run with `--init` |
| The app needs longer than 10 s to finish | Killed in the middle of work | Raise the timeout with `--stop-timeout`, or make shutdown faster |

Some applications expect a different signal. nginx, for example, finishes open requests on `SIGQUIT` but stops at
once on `SIGTERM`, so the official image sets `STOPSIGNAL SIGQUIT`; check it with
`docker image inspect nginx:1.30-alpine --format '{{.Config.StopSignal}}'`. Set the signal per container with
`--stop-signal`, or in the image with `STOPSIGNAL` (`02-images`).

## Example

### A shell wrapper swallows the signal

Entrypoint scripts often prepare something, then start the real process. Here `sh` stays PID 1 and nginx is its child:

```bash
docker run -d --name wrapped nginx:1.30-alpine \
  sh -c 'echo "preparing config"; nginx -g "daemon off;"; echo "nginx stopped"'
docker exec wrapped ps | head -3
time docker stop wrapped
docker inspect wrapped --format '{{.State.ExitCode}}'
docker rm wrapped
```

```text
PID   USER     TIME  COMMAND
    1 root      0:00 sh -c echo "preparing config"; nginx -g "daemon off;"; echo "nginx stopped"
    8 root      0:00 nginx: master process nginx -g daemon off;
real    0m10.158s
137
```

nginx shuts down cleanly on a stop signal, but it never received one. `docker stop` sent the image's stop signal to
PID 1, which is `sh`: it has no handler and does not forward signals. `nginx stopped` was never printed either,
because everything was killed.

### Fix 1: `exec`

`exec` replaces the shell with the command, keeping PID 1:

```bash
docker run -d --name wrapped nginx:1.30-alpine \
  sh -c 'echo "preparing config"; exec nginx -g "daemon off;"'
docker exec wrapped ps | head -2
time docker stop wrapped
docker inspect wrapped --format '{{.State.ExitCode}}'
docker rm wrapped
```

```text
PID   USER     TIME  COMMAND
    1 root      0:00 nginx: master process nginx -g daemon off;
real    0m0.158s
0
```

**Rule:** the last line of every entrypoint script is `exec "$@"` or `exec <the real command>`.

### Fix 2: handle the signal with `trap`

When the script itself must clean up, handle the signal. A first attempt:

```bash
docker run -d --name worker alpine:3.25 sh -c '
  trap "echo got SIGTERM, cleaning up; exit 0" TERM
  echo ready
  while true; do sleep 1; done'
time docker stop worker
docker logs worker
docker rm worker
```

```text
real    0m1.073s
ready
got SIGTERM, cleaning up
```

It works, but took a second: the shell runs the handler only after the current foreground command, `sleep 1`, ends.
With `sleep 300` it would take until the timeout. Run the long command in the background and `wait` for it; `wait`
returns as soon as a signal arrives:

```bash
docker run -d --name worker alpine:3.25 sh -c '
  trap "echo got SIGTERM, cleaning up; exit 0" TERM
  echo ready
  sleep 300 & wait $!'
time docker stop worker
docker rm worker
```

```text
real    0m0.127s
```

### Tune the timeout and the signal

```bash
docker run -d --name slow --stop-timeout 3 alpine:3.25 sleep 300   # default timeout for this container
time docker stop slow                                              # real 0m3.1s
docker rm slow

docker run -d --name slow alpine:3.25 sleep 300
time docker stop -t 2 slow                                         # one-off timeout: real 0m2.1s
docker rm slow
```

```bash
docker run -d --name int-only --stop-signal SIGINT alpine:3.25 \
  sh -c 'trap "echo got SIGINT; exit 0" INT; sleep 300 & wait $!'
docker stop int-only
docker logs int-only                                               # got SIGINT
docker inspect int-only --format '{{.Config.StopSignal}} exit={{.State.ExitCode}}'   # SIGINT exit=0
docker rm int-only
```

`docker kill` sends any signal without stopping the container, for example to ask a service to reload:

```bash
docker run -d --name reloader alpine:3.25 \
  sh -c 'trap "echo got SIGHUP: reloading config" HUP; while true; do sleep 1; done'
docker kill --signal SIGHUP reloader
sleep 2
docker logs reloader                                               # got SIGHUP: reloading config
docker rm -f reloader
```

> **Choosing the timeout:** measure how long a real shutdown takes under load and add headroom. Kubernetes has the same
> setting, `terminationGracePeriodSeconds`, with a default of 30 seconds.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--graceful-shutdown).

## Further reading

- [`docker container stop` reference](https://docs.docker.com/reference/cli/docker/container/stop/).
- [`docker container kill` reference](https://docs.docker.com/reference/cli/docker/container/kill/).
