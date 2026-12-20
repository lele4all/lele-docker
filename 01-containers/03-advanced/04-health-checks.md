# Health checks at runtime

`Up 3 hours` only means the main process is alive. A web server can be up and answer every request with an error.
A **health check** is a command Docker runs inside the container on a schedule to ask "are you actually working?".

## Learning objectives

- Add a health check to a container at runtime and tune its timing.
- Read the health status and the last check results.
- Explain what reacts to `unhealthy`, and what does not.

## Explanation

| Option | Default | Meaning |
| --- | --- | --- |
| `--health-cmd` | none | Command run inside the container. Exit code `0` is healthy, `1` unhealthy |
| `--health-interval` | 30s | Time between checks |
| `--health-timeout` | 30s | A check that takes longer counts as failed |
| `--health-retries` | 3 | Consecutive failures before the container becomes `unhealthy` |
| `--health-start-period` | 0s | Grace time for slow starts: failures do not count, a success ends it early |
| `--no-healthcheck` | | Disable a health check defined by the image |

The status goes from `starting` to `healthy`, and to `unhealthy` after the configured number of consecutive failures.

A good check:

- Tests what users depend on (an HTTP endpoint), not just that the process exists.
- Is cheap and fast: it runs every few seconds, forever.
- Uses only tools that exist in the image. Minimal images may have no `curl` or `wget`.
- Checks this container only. If the database is down, failing the web container's check makes every container
  unhealthy at once and hides the real cause.

### Who acts on `unhealthy`

**The Docker Engine does not restart an unhealthy container.** Restart policies react only to the process exiting.
The health status is a signal for others:

- Docker Compose waits for `healthy` before starting dependent services (`depends_on` with `condition: service_healthy`,
  in `04-docker-compose`).
- Docker Swarm replaces unhealthy tasks.
- Load balancers, monitoring, and your own scripts can filter on it.
- Kubernetes ignores Docker health checks and uses its own probes, which `lele-kubernetes` covers.

## Example

Start nginx with a check that requests the home page every 5 seconds:

```bash
docker run -d --name web \
  --health-cmd 'wget -q --spider http://localhost/ || exit 1' \
  --health-interval 5s --health-timeout 2s --health-retries 3 --health-start-period 5s \
  nginx:1.30-alpine
docker ps --format '{{.Names}} {{.Status}}'
sleep 7
docker ps --format '{{.Names}} {{.Status}}'
```

```text
web Up Less than a second (health: starting)
web Up 7 seconds (healthy)
```

`wget --spider` requests the page without saving it, and `|| exit 1` turns any failure into exit code `1`.

Now break the site while the process keeps running: delete the home page, so nginx answers `403 Forbidden`.

```bash
docker exec web rm /usr/share/nginx/html/index.html
sleep 17
docker ps --format '{{.Names}} {{.Status}}'
docker inspect web --format '{{.State.Health.Status}} failing={{.State.Health.FailingStreak}}'
docker inspect web --format '{{range .State.Health.Log}}{{.ExitCode}} {{.Output}}{{end}}' | tail -2
```

```text
web Up 24 seconds (unhealthy)
unhealthy failing=3
1 wget: server returned error: HTTP/1.1 403 Forbidden
```

The health log keeps the last five results with their output, which usually tells you what is wrong.
Find unhealthy containers and the moment their status changed:

```bash
docker ps --filter health=unhealthy --format '{{.Names}}'
docker events --since 1m --until 0s --filter event=health_status --format '{{.Action}} {{.Actor.Attributes.name}}'
docker inspect web --format 'restarts={{.RestartCount}} status={{.State.Status}}'
docker rm -f web
```

```text
web
health_status: healthy web
health_status: unhealthy web
restarts=0 status=running
```

The last line is the important one: the container is unhealthy and still running, with no restart.

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--health-checks).

## Further reading

- [`docker container run` reference](https://docs.docker.com/reference/cli/docker/container/run/): the `--health-*` options.
- [Dockerfile `HEALTHCHECK` reference](https://docs.docker.com/reference/dockerfile/#healthcheck).
