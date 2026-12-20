# `HEALTHCHECK` in the image

In [health checks at runtime](../../01-containers/03-advanced/04-health-checks.md) you added a check with
`docker run --health-cmd`. The person who builds the image knows best how to tell if the application works, so the
check usually belongs in the image, with the `HEALTHCHECK` instruction. Every container started from the image then
gets it for free.

## Learning objectives

- Add a `HEALTHCHECK` instruction with suitable timing.
- Write a check that uses only what the image already contains.
- Read the health status and override or disable the check at runtime.

## Explanation

```dockerfile
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD ["python", "healthcheck.py"]
```

The options are the same as the `--health-*` options of `docker run`, and the exit code means the same: `0` healthy,
`1` unhealthy. The `docker run` options override the image's values, and `--no-healthcheck` disables the check.

Slim images often have no `curl` or `wget`. Installing one only for the health check adds size and attack surface.
Use what the image already has: here, a 10-line Python script with the standard library's `urllib`. For images without
any runtime (such as `scratch`), the application binary itself can offer a check mode, for example `/hello -health`.

Keep the check about **this** container: the catalog API's `/health` endpoint answers without calling the database.
Dependencies are checked elsewhere (Compose `depends_on`, in `04-docker-compose`).

## Example

[`examples/catalog-api/healthcheck.py`](examples/catalog-api/healthcheck.py):

```python
"""Exit 0 when the API answers on /health, 1 otherwise. Used by the image's HEALTHCHECK."""

import sys
import urllib.request

try:
    with urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=2) as response:
        sys.exit(0 if response.status == 200 else 1)
except OSError:
    sys.exit(1)
```

The [Dockerfile](examples/catalog-api/Dockerfile) copies it and declares the check shown above. Inspect it and watch
two containers: one normal, and one where the application listens on the wrong port (arguments after the image name
replace `CMD`), so the check fails:

```bash
docker image inspect -f '{{json .Config.Healthcheck}}' catalog-api:0.1.0
docker run -d --name catalog -p 8000:8000 catalog-api:0.1.0
docker run -d --name broken catalog-api:0.1.0 uvicorn app.main:app --host 0.0.0.0 --port 9000
```

```text
{"Test":["CMD","python","healthcheck.py"],"Interval":10000000000,"Timeout":3000000000,"StartPeriod":5000000000,"Retries":3}
```

The durations are in nanoseconds. During the first seconds both containers show `(health: starting)`. After about 40
seconds:

```bash
docker ps --format 'table {{.Names}}\t{{.Status}}'
docker inspect -f '{{.State.Health.Status}} failing={{.State.Health.FailingStreak}}' broken
```

```text
NAMES     STATUS
broken    Up 42 seconds (unhealthy)
catalog   Up 42 seconds (healthy)
unhealthy failing=4
```

`broken` is running, and `docker ps` without a health check would have shown only `Up`. Each check also leaves a line
in the logs of the healthy container, because the check is a real HTTP request:

```bash
docker logs catalog | tail -1
docker rm -f catalog broken
```

```text
INFO:     127.0.0.1:58574 - "GET /health HTTP/1.1" 200 OK
```

## Exercise

Do [exercise 5](exercises/README.md#exercise-5--healthcheck).

## Further reading

- [Dockerfile reference: HEALTHCHECK](https://docs.docker.com/reference/dockerfile/#healthcheck).
