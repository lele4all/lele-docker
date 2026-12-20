# Exercises — 02 Intermediate

One exercise per lesson. Try each one before you open the solution. Sizes and IDs on your machine will differ a little.

## Exercise 1 — Build cache

Lesson: [Build cache and instruction order](../01-build-cache.md)

Use `Dockerfile.ordered` from the lesson.

1. Predict which steps run again when you add a comment line (`# pinned versions`) to `requirements.txt`. Check with
   `--progress=plain`.
2. Why does the comment, which changes nothing for pip, still reinstall everything?
3. A Dockerfile has `RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates`. A new
   security patch for `ca-certificates` was published yesterday. Does `docker build` install it? What would?

<details>
<summary>Solution</summary>

1. `WORKDIR` is cached; `COPY requirements.txt .`, `RUN pip install ...`, and `COPY app/ app/` all run again:

   ```text
   #6 [1/5] WORKDIR /app
   #6 CACHED
   #7 [2/5] COPY requirements.txt .
   #7 DONE 0.0s
   #8 [3/5] RUN pip install --no-cache-dir -r requirements.txt
   #8 DONE 5.9s
   #9 [4/5] COPY app/ app/
   #9 DONE 0.0s
   ```

2. Docker compares the **checksum of the file**, not its meaning. Any byte that changes invalidates the `COPY` and
   everything after it.
3. No. The `RUN` text did not change, so Docker reuses the old layer, with the old package. A newer base image (the
   `FROM` tag moved, see [tags and versions](../../01-beginner/03-tags-and-versions.md)), or
   `docker build --pull --no-cache`, installs the patch. A scheduled CI build that does this keeps images patched.

</details>

## Exercise 2 — .dockerignore

Lesson: [The build context and `.dockerignore`](../02-dockerignore.md)

1. You cannot see the build context directly. Write a throwaway Dockerfile, passed on standard input with `-f-`, that
   lists every file the builder receives. Use it on the folder from the lesson.
2. A teammate's project folder contains `src/`, `tests/`, `node_modules/` (400 MB), `.git/`, `.env`, `.env.example`,
   `coverage/`, `README.md`, and `Dockerfile`. The Dockerfile copies `package.json`, `package-lock.json`, and `src/`.
   Write the `.dockerignore`.

<details>
<summary>Solution</summary>

```bash
docker build --progress=plain --no-cache -f- . <<'EOF'
FROM alpine:3.25
COPY . /context
RUN find /context -type f | sort
EOF
```

```text
#7 0.137 /context/Dockerfile.naive
#7 0.137 /context/Dockerfile.ordered
#7 0.137 /context/Dockerfile.single
#7 0.137 /context/app/__init__.py
#7 0.137 /context/app/main.py
#7 0.137 /context/requirements.txt
```

`.dockerignore`, `.env`, and `.venv/` are absent: the file works. Nothing is tagged, so the image is only in the build
cache; `docker builder prune` removes it.

```text
.git
.env
.env.*
!.env.example
node_modules/
coverage/
tests/
*.md
Dockerfile
.dockerignore
```

`node_modules/` matters most: it is large, and dependencies must be installed inside the image for the image's
platform, not copied from your laptop. `tests/` is excluded because the runtime image does not need it; a test stage
(next lesson) would need it, and then you would remove that line.

</details>

## Exercise 3 — Multi-stage builds

Lesson: [Multi-stage builds](../03-multi-stage-builds.md)

1. Build only the `build` stage of [`examples/go-hello`](../examples/go-hello/) as `go-hello:build`. How big is it,
   and how big is the binary inside?
2. Why can the final `go-hello` image use `scratch`, but the catalog API cannot?
3. Could you add `HEALTHCHECK CMD ["curl", "-f", "http://localhost:8080/"]` to the `go-hello` image? What would you do
   instead?

<details>
<summary>Solution</summary>

```bash
cd 02-images/02-intermediate/examples/go-hello
docker build --target build -t go-hello:build .
docker image ls go-hello
docker run --rm go-hello:build ls -l /out/hello
```

```text
IMAGE             ID             DISK USAGE   CONTENT SIZE   EXTRA
go-hello:build    c561f2d22970        513MB          102MB
go-hello:multi    b329f29600da       9.47MB         2.85MB
go-hello:single   c19949492133        519MB          105MB
-rwxr-xr-x    1 root     root       6615200 Dec 20 04:15 /out/hello
```

The build stage is 513 MB to produce a 6.6 MB binary. Clean up with `docker image rm go-hello:build`.

The Go binary is static (`CGO_ENABLED=0`): it needs nothing from the operating system. The catalog API needs the
Python interpreter and its standard library at runtime, so its final stage starts from `python:3.15-slim`.

No: `scratch` has no `curl`, and no shell either. Add a check mode to the program itself (for example
`/hello -health`, which requests `/` and exits `0` or `1`) and use `HEALTHCHECK CMD ["/hello", "-health"]`, or rely on
the platform's checks (Kubernetes probes run from outside the container).

</details>

## Exercise 4 — Non-root user

Lesson: [Running as a non-root user](../04-non-root-user.md)

The catalog API will save orders to `/app/data`. Without changing the example, write a Dockerfile that starts
`FROM catalog-api:0.1.0` and gives the application a folder it can write, while the rest of `/app` stays read-only for
it. Prove both.

<details>
<summary>Solution</summary>

```dockerfile
FROM catalog-api:0.1.0
USER root
RUN mkdir /app/data && chown 10001:10001 /app/data
USER 10001:10001
```

```bash
docker build -t catalog-api:data .
docker run --rm catalog-api:data sh -c 'touch /app/data/orders.json && ls -ln /app/data && id -u'
docker run --rm catalog-api:data sh -c 'touch /app/x'
```

```text
total 0
-rw-r--r-- 1 10001 10001 0 Dec 20 04:19 orders.json
10001
touch: cannot touch '/app/x': Permission denied
```

Switching to `root` for one step is fine, as long as the image ends with `USER 10001:10001`. In a real deployment
`/app/data` would be a volume (`03-networking-and-storage`), so the orders survive the container.

</details>

## Exercise 5 — HEALTHCHECK

Lesson: [`HEALTHCHECK` in the image](../05-healthcheck-instruction.md)

1. Start the catalog API with checks every 2 seconds and no start period, without rebuilding.
2. Start another container with the image's check disabled. Compare both in `docker ps`, and read the disabled
   container's health configuration.

<details>
<summary>Solution</summary>

```bash
docker run -d --name fast --health-interval 2s --health-start-period 0s catalog-api:0.1.0
docker run -d --name nocheck --no-healthcheck catalog-api:0.1.0
docker ps --format 'table {{.Names}}\t{{.Status}}'
docker inspect -f '{{json .Config.Healthcheck}}' nocheck
docker rm -f fast nocheck
```

```text
NAMES     STATUS
nocheck   Up 5 seconds
fast      Up 5 seconds (health: starting)
{"Test":["NONE"],"Interval":10000000000,"Timeout":3000000000,"StartPeriod":5000000000,"Retries":3}
```

`fast` becomes `(healthy)` within a few seconds. `nocheck` shows no health status at all: the test is replaced by
`NONE`, while the other values are still inherited from the image.

</details>
