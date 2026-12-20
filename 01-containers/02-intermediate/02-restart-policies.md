# Restart policies

Processes crash, and machines reboot. A **restart policy** tells Docker what to do when a container's main process
stops, so a service comes back without anyone typing `docker start`.

## Learning objectives

- Choose between the four restart policies.
- Watch Docker restart a failing container and read its restart count.
- Explain why restart policies are not a substitute for health checks or an orchestrator.

## Explanation

| Policy | Restarts when the process exits... | After the Docker daemon restarts (for example a reboot) |
| --- | --- | --- |
| `no` (default) | Never | Stays stopped |
| `on-failure[:N]` | With a non-zero exit code, at most `N` times if given | Starts again if it was running |
| `always` | Always, with any exit code | Starts again, even if you had stopped it manually |
| `unless-stopped` | Always, with any exit code | Starts again, unless you had stopped it manually |

- A manual `docker stop` is always respected: Docker does not restart a container you stopped.
- Docker waits longer between each restart (starting at 100 ms and doubling) so a crashing container does not
  overload the machine.
- `--rm` and a restart policy cannot be used together.
- `unless-stopped` is a good default for long-running local services. `on-failure` fits jobs that should retry
  a few times and then give up.

A restart policy only reacts to the process **exiting**. A process that hangs but stays alive is not restarted.
Health checks (`02-images`) detect that, and orchestrators such as Kubernetes act on it.

## Example

A job that always fails, with at most 3 retries:

```bash
docker run -d --name flaky --restart on-failure:3 \
  alpine:3.25 sh -c 'echo "starting at $(date +%T)"; sleep 1; exit 1'
```

Wait about 10 seconds, then look:

```bash
docker ps -a --format '{{.Names}} {{.Status}}'
docker inspect flaky --format 'restarts={{.RestartCount}} exit={{.State.ExitCode}}'
docker logs flaky
```

```text
flaky Exited (1) 7 seconds ago
restarts=3 exit=1
starting at 02:47:06
starting at 02:47:08
starting at 02:47:09
starting at 02:47:10
```

One start plus three restarts, then Docker gave up. The logs of every run are kept together.

A web server that should stay up:

```bash
docker rm flaky
docker run -d --name web --restart unless-stopped nginx:1.30-alpine
docker exec web kill 1                       # simulate a crash: stop the main process
sleep 2
docker ps --format '{{.Names}} {{.Status}}'
docker inspect web --format 'restarts={{.RestartCount}}'
```

```text
web Up 1 second
restarts=1
```

A manual stop is respected, and you can change the policy of an existing container with `docker update`:

```bash
docker stop web
docker ps -a --format '{{.Names}} {{.Status}}'     # web Exited (0) ...: not restarted
docker update --restart no web
docker rm web
```

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--restart-policies).

## Further reading

- [Start containers automatically](https://docs.docker.com/engine/containers/start-containers-automatically/), Docker Docs.
