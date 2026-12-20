# Step 3 — A production-ready image

Fix every problem you measured in step 2. The result is the
[Dockerfile](../catalog-service/Dockerfile) of the project: read it next to this step.

Applies: [build cache](../../../../02-images/02-intermediate/01-build-cache.md),
[`.dockerignore`](../../../../02-images/02-intermediate/02-dockerignore.md),
[multi-stage builds](../../../../02-images/02-intermediate/03-multi-stage-builds.md),
[a non-root user](../../../../02-images/02-intermediate/04-non-root-user.md), and
[the `HEALTHCHECK` instruction](../../../../02-images/02-intermediate/05-healthcheck-instruction.md).

## Goal

A small runtime image that runs as an unprivileged user, contains no secret and no test code, reports its health, and
rebuilds in about a second after a code change. Plus a `test` stage that runs the unit tests.

## The three stages

```mermaid
flowchart LR
    builder["builder<br/>python:3.15-slim<br/>venv + requirements.txt"]
    test["test<br/>+ pytest, httpx2<br/>+ app/ and tests/<br/>RUN pytest tests/unit"]
    runtime["runtime<br/>python:3.15-slim, no pip<br/>/opt/venv + app/<br/>USER 10001, HEALTHCHECK"]
    builder --> test
    builder -- "COPY --from=builder /opt/venv" --> runtime
```

| Step 2 problem | Fix in the Dockerfile |
| --- | --- |
| 1.74 GB full image | `python:3.15-slim`, and only the virtual environment is copied into the runtime stage |
| Runs as root | A user with the fixed ID `10001`, and `USER 10001:10001` |
| `.env` in the image | [`.dockerignore`](../catalog-service/.dockerignore) excludes `.env` and `.env.*`; only named files are copied |
| Tests and pytest in the image | They live in the `test` stage, which the runtime stage never copies from |
| Slow rebuilds | `requirements.txt` is copied and installed **before** the code, so a code change reuses the cached dependency layer |
| No health information | `HEALTHCHECK` runs [`healthcheck.py`](../catalog-service/healthcheck.py), which calls `/health` without curl |

Two more details:

- `pip` is **uninstalled** from the runtime stage. The service never installs packages at runtime, and the scanner
  reports a HIGH vulnerability in the copy of `setuptools` that pip vendors. Removing what you do not need is the
  cheapest security fix.
- A normal `docker build` builds only the **last** stage and the stages it needs. The `test` stage is skipped unless
  you ask for it with `--target test`. That keeps runtime builds fast, and it means CI must build the test stage
  explicitly (step 5).

## Build and measure

```bash
cd ~/lele-docker/04-docker-compose/02-intermediate/guided-project/catalog-service
time docker build -q -t lele-catalog-service:dev .
docker image ls lele-catalog-service:dev
```

```text
real    0m10.048s
IMAGE                      ID             DISK USAGE   CONTENT SIZE
lele-catalog-service:dev   88643203bbf3        228MB         55.3MB
```

Look inside and at the metadata:

```bash
docker run --rm --entrypoint sh lele-catalog-service:dev -c 'id; ls -a /app'
docker inspect lele-catalog-service:dev --format '{{.Config.User}} {{json .Config.Healthcheck.Test}}'
```

```text
uid=10001(app) gid=10001(app) groups=10001(app)
.
..
app
healthcheck.py
10001:10001 ["CMD","python","healthcheck.py"]
```

No `.env`, no tests, no root. Now change the code and rebuild:

```bash
echo "# a code change" >> app/main.py
time docker build -q -t lele-catalog-service:dev .
```

```text
real    0m0.379s
```

Every layer up to `COPY app/ app/` came from the cache. Undo the change with `git restore app/main.py`.

## Run the unit tests in the build

```bash
docker build --target test -t lele-catalog-service:test .
```

```text
...
#14 1.038 9 passed in 0.37s
```

Break the code on purpose and compare the two builds:

```bash
sed -i 's/detail="product not found"/detail="no such product"/' app/main.py
docker build -q -t lele-catalog-service:dev . > /dev/null && echo "runtime build ok"
docker build --target test -t lele-catalog-service:test .
echo $?
git restore app/main.py
```

```text
runtime build ok
...
1.002 FAILED tests/unit/test_api.py::test_unknown_product_is_404 - AssertionError: ...
1.002 1 failed, 8 passed in 0.39s
...
1
```

The runtime build does not run the tests, so a pipeline must build the `test` target first and stop when it fails.

## Results

| | Step 2 (naive) | Step 3 |
| --- | --- | --- |
| Image size | 1.74 GB | 228 MB |
| User | root | `10001` |
| Secrets in the image | `.env` | none |
| Rebuild after a code change | 11 s | 0.4 s |
| Health check | none | `/health`, every 10 s |

Optional: scan both images with Trivy, as in
[05-container-security, lesson 5](../../../../05-container-security/03-advanced/05-scanning-images-with-trivy.md), and
compare the number of findings.

Next: [Step 4 — Compose the stack](04-compose-the-stack.md).
