# Multi-stage builds

Building software needs tools (compilers, package managers, headers) that running it does not. A **multi-stage
build** uses one image to build and another, smaller one to run, and copies only the result between them.

## Learning objectives

- Write a Dockerfile with several `FROM` stages and copy files between them with `COPY --from`.
- Measure how much a multi-stage build saves for a compiled language and for Python.
- Build a single stage with `--target`.

## Explanation

```mermaid
flowchart LR
    subgraph build["Stage: build (golang:1.27-alpine, 519 MB)"]
        src["main.go"] --> compiler["go build"] --> bin["/out/hello"]
    end
    subgraph runtime["Stage: runtime (scratch, empty)"]
        final["/hello"]
    end
    bin -- "COPY --from=build" --> final
```

- Each `FROM` starts a new stage. Name it with `AS <name>`.
- `COPY --from=<stage> <src> <dest>` copies files from an earlier stage.
- **Only the last stage becomes the image.** Everything else (the compiler, caches, temporary files) is left behind,
  no matter how many layers it took.
- `docker build --target <stage>` stops at a named stage. That is useful for a `test` stage that runs the tests with
  the build tools, which the guided project in `04-docker-compose` uses.

How much you save depends on the language. A Go or Java build needs a large toolchain and produces a small artifact,
so the saving is dramatic. An interpreted language like Python needs the interpreter at runtime anyway, so the saving
is smaller; it grows when packages must be compiled with `gcc` and system headers.

## Example

### Go: from 519 MB to 9.5 MB

[`examples/go-hello`](examples/go-hello/) is a small Go web service. First, a single-stage Dockerfile that builds and
runs in the Go image (write it in an empty folder with a copy of `main.go` and `go.mod`):

```dockerfile
FROM golang:1.27-alpine
WORKDIR /src
COPY go.mod main.go ./
RUN go build -o /out/hello .
EXPOSE 8080
CMD ["/out/hello"]
```

The example's [multi-stage Dockerfile](examples/go-hello/Dockerfile):

```dockerfile
# ---- Stage 1: build ----
FROM golang:1.27-alpine AS build
WORKDIR /src
COPY go.mod main.go ./
# CGO_ENABLED=0 produces a static binary that needs no C library at runtime.
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/hello .

# ---- Stage 2: runtime ----
# scratch is an empty image: no shell, no package manager, nothing but our binary.
FROM scratch
COPY --from=build /out/hello /hello
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["/hello"]
```

```bash
docker build -t go-hello:single .                      # in the single-stage folder
docker build -t go-hello:multi .                       # in examples/go-hello
docker image ls go-hello
```

```text
IMAGE             ID             DISK USAGE   CONTENT SIZE   EXTRA
go-hello:multi    b329f29600da       9.47MB         2.85MB
go-hello:single   c19949492133        519MB          105MB
```

Both serve the same responses:

```bash
docker run -d --name gh -p 8080:8080 go-hello:multi
curl -s http://localhost:8080/
docker exec gh sh -c 'echo hi'
docker rm -f gh
```

```text
{"service":"lele-shop-go","status":"ok"}
OCI runtime exec failed: exec failed: unable to start container process: exec: "sh": executable file not found in $PATH
```

There is no shell to exec into. That is a feature (an attacker who breaks into the process finds no tools) and a
trade-off (you debug with logs, metrics, and tools such as `docker debug` instead of a shell).

### Python: leaving build leftovers behind

The [catalog API Dockerfile](examples/catalog-api/Dockerfile) installs the dependencies into a virtual environment in
a `builder` stage and copies only that environment into the `runtime` stage:

```dockerfile
FROM python:3.15-slim AS builder
WORKDIR /app
# A virtual environment without its own copy of pip: the base image's pip installs into it.
RUN python -m venv --without-pip /opt/venv
COPY requirements.txt .
RUN pip --python /opt/venv/bin/python install --no-cache-dir -r requirements.txt

FROM python:3.15-slim AS runtime
# ... user, labels, and environment (next lessons) ...
ENV PATH="/opt/venv/bin:$PATH"
WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY healthcheck.py .
COPY app/ app/
```

Putting `/opt/venv/bin` first in `PATH` makes `python` and `uvicorn` come from the virtual environment. Compare the
dependency layers with the single-stage `catalog-api:ordered` image from lesson 1:

```bash
docker history catalog-api:ordered | grep pip
docker history catalog-api:0.1.0 | grep venv
```

```text
<missing>      4 minutes ago    RUN /bin/sh -c pip install --no-cache-dir -r…   32MB      buildkit.dockerfile.v0
<missing>      2 minutes ago    COPY /opt/venv /opt/venv # buildkit             20.4MB    buildkit.dockerfile.v0
<missing>      5 minutes ago    ENV PATH=/opt/venv/bin:/usr/local/bin:/usr/l…   0B        buildkit.dockerfile.v0
```

The same packages cost 32 MB in one stage and 20.4 MB with two. Running pip also writes files outside the packages,
for example its own compiled bytecode (`*.pyc`): the slim base image ships pip without them, and after one
`pip install` they take 6 MB. In the multi-stage build those leftovers stay in the builder. The whole images:

| Image | Disk usage | Content size |
| --- | --- | --- |
| `catalog-api:ordered` (one stage) | 225 MB | 54.6 MB |
| `catalog-api:0.1.0` (two stages, the example) | 210 MB | 50.6 MB |

Most of both images is the shared `python:3.15-slim` base (185 MB). Shrinking it further means a different base,
such as a [distroless image](../03-advanced/01-minimal-and-distroless-bases.md), which is a topic of level 03.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--multi-stage-builds).

## Further reading

- [Multi-stage builds](https://docs.docker.com/build/building/multi-stage/).
- [`docker debug`](https://docs.docker.com/reference/cli/docker/debug/).
