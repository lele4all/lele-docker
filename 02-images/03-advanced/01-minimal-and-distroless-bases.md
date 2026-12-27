# Minimal and distroless bases

In [multi-stage builds](../02-intermediate/03-multi-stage-builds.md) the final stage was `scratch` for Go and
`python:3.15-slim` for Python. This lesson looks at what lies between them, and at a surprise: the smaller Python image
gets **more** scanner findings.

## Learning objectives

- Explain what a distroless image contains, and what `scratch` lacks.
- Move a Go and a Python service to a distroless base.
- Compare two bases by content, patching, and debugging, not only by size and number of findings.

## Explanation

**Distroless** images contain a language runtime and its libraries, but no shell and no package manager. Google publishes
them, built from Debian packages.

| Base | Contains | Good for | Price you pay |
| --- | --- | --- | --- |
| `python:3.15-slim` | Debian with `apt`, a shell, and Python | Most applications; easy to debug | More packages to patch |
| Alpine | musl, BusyBox, `apk` | Small images that still need a shell | musl instead of glibc: some prebuilt packages do not work |
| `distroless/python3-debian13` | glibc, Debian's Python, certificates | Python without a shell | You get the Python version that Debian ships |
| `distroless/static-debian13` | Certificates, time zones, a `nonroot` user, `/tmp` | Static binaries (Go, Rust) | No shell |
| `scratch` | Nothing | Static binaries that need no files at all | You must add every file yourself |

What removing the shell and `apt` gives you: fewer packages to track, and less for an attacker to use after breaking in.
What it does not do: fix a bug in your application or in the runtime it still ships.

Two practical rules:

- **Pin the digest.** Distroless has no version tags. `nonroot` moves with every rebuild, so
  `nonroot@sha256:...` is the only exact reference. Someone, or a bot, must then update it, or you never get patches.
- **Use the exec form** (`["..."]`) for `ENTRYPOINT`, `CMD`, and `HEALTHCHECK`. The shell form needs `/bin/sh`.

## Example

### Go: what `scratch` lacks

[`store-hours`](examples/store-hours/main.go) answers whether a store is open in its own time zone. Its
[Dockerfile](examples/store-hours/Dockerfile) ends in `distroless/static`. Build it, and build a second image that ends in
`scratch`:

```bash
cd ~/lele-docker/02-images/03-advanced/examples/store-hours
docker build -q --build-arg APP_VERSION=1.0.0 -t store-hours:1.0.0 .
sed 's/^FROM gcr.io.*/FROM scratch/' Dockerfile | docker build -q -t store-hours:scratch -f - .
docker image ls store-hours
```

```text
IMAGE                 ID             DISK USAGE   CONTENT SIZE   EXTRA
store-hours:1.0.0     38689c4fc11c       16.1MB         3.72MB
store-hours:scratch   68b8db92a9f6       9.48MB         2.85MB
```

`scratch` is smaller, and both start. Now ask for a real time zone:

```bash
docker run -d --name hours -p 8080:8080 store-hours:1.0.0
docker run -d --name hours-scratch -p 8081:8080 store-hours:scratch
sleep 1
curl -s "localhost:8080/open?zone=America/Sao_Paulo"
curl -s "localhost:8081/open?zone=America/Sao_Paulo"
docker rm -f hours hours-scratch
```

```text
{"open":true,"time":"10:54","zone":"America/Sao_Paulo"}
{"error":"unknown time zone America/Sao_Paulo"}
```

The time zone database is a set of files, and `scratch` has none. The same happens with HTTPS calls, which need the
certificates. Such an image passes a health check and fails on the first real request. You could copy the files from the
build stage; for less than 1 MB of download, `distroless/static` does it and keeps them patched.

### Python: the version comes from Debian

Copy the catalog API of level 02 and give it a distroless runtime:

```bash
mkdir -p ~/lele-practice
cp -r ~/lele-docker/02-images/02-intermediate/examples/catalog-api ~/lele-practice/catalog-distroless
cd ~/lele-practice/catalog-distroless
docker build -q -t catalog-api:slim .

cat > Dockerfile <<'DOCKERFILE'
# The builder must match the runtime: same Python minor version, same Debian release.
FROM python:3.13-slim-trixie AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --target /opt/packages -r requirements.txt

FROM gcr.io/distroless/python3-debian13:nonroot@sha256:ea9e345788506e3b546f48ac256f461ab4c98bd08360878ae27fb1ec500304f0
WORKDIR /app
ENV PYTHONPATH=/opt/packages PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY --from=builder /opt/packages /opt/packages
COPY healthcheck.py .
COPY app/ app/
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD ["/usr/bin/python3", "healthcheck.py"]
ENTRYPOINT ["/usr/bin/python3", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
DOCKERFILE

docker build -q -t catalog-api:distroless .
docker run -d --name catalog -p 8000:8000 catalog-api:distroless
sleep 12
curl -s localhost:8000/products/2; echo
docker ps --filter name=catalog --format '{{.Status}}'
docker exec catalog sh
docker rm -f catalog
```

```text
{"id":2,"name":"LeLe t-shirt","price":20.0}
Up 12 seconds (healthy)
OCI runtime exec failed: exec failed: unable to start container process: exec: "sh": executable file not found in $PATH
```

The health check works without a shell because it uses the exec form. The builder is Python **3.13**, not 3.15:
the catalog API has a dependency with compiled code (`pydantic-core`), and a file compiled for 3.15 does not load in 3.13.

### Smaller, but with more findings

```bash
docker image ls catalog-api
trivy image --quiet catalog-api:slim | grep Total
trivy image --quiet catalog-api:distroless | grep Total
```

Trivy prints one total for the Debian packages and, when it finds something, one for the Python packages. The results on
2026-12-27, added up:

| | `catalog-api:slim` | `catalog-api:distroless` |
| --- | --- | --- |
| Disk usage | 210 MB | 115 MB |
| Debian packages | 88 | 38 |
| Findings | 236 | 294 |
| `HIGH` and `CRITICAL` | 54 | 51 |
| Findings with a fix available | 3 | 0 |

Fewer than half the packages, but more findings. Look at which packages they belong to:

```bash
trivy image --quiet --format template --template \
  '{{ range . }}{{ range .Vulnerabilities }}{{ println .PkgName }}{{ end }}{{ end }}' catalog-api:distroless \
  | sort | uniq -c | sort -rn | head -5
```

```text
     50 libsqlite3-0
     27 python3.13-venv
     27 python3.13-minimal
     27 libpython3.13-stdlib
     27 libpython3.13-minimal
```

Two effects, neither about safety:

- **One problem, counted four times.** Debian splits Python into four packages, so 27 CVEs become 108 findings.
- **The scanner cannot see everything.** The official `python` image compiles Python from source into `/usr/local`. No
  package list mentions it, so the scan of `catalog-api:slim` says nothing about the Python interpreter. "No finding"
  there means "not checked".

So compare images by the questions that matter: which packages are really needed, who patches them and how fast, and
whether a finding has a fix and is reachable. The size is a benefit for pull time, not a security measure.

### Which one would you choose?

- **`store-hours`: distroless.** No runtime to install, and it needs certificates and time zones.
- **The catalog API: probably slim.** Distroless would hold it at Python 3.13 until Debian moves, and the builder has to
  follow. That can be worth it when a policy forbids shells in production.

### Debugging without a shell

Logs and metrics come first. For a live look, start a second container that **shares** the process and network
namespaces, and bring the tools with it:

```bash
docker run -d --name hours store-hours:1.0.0
docker run --rm --pid container:hours --network container:hours alpine:3.25 \
  sh -c 'ps; wget -qO- localhost:8080/health'
docker rm -f hours
```

```text
PID   USER     TIME  COMMAND
    1 65532     0:00 /store-hours
   13 root      0:00 sh -c ps; wget -qO- localhost:8080/health
   19 root      0:00 ps
{"arch":"amd64","status":"ok","version":"1.0.0"}
```

Kubernetes has the same idea, called ephemeral containers. Distroless also publishes `debug` tags with a BusyBox shell:
use them on your machine, not in production.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--minimal-and-distroless-bases).

## Further reading

- [Distroless images](https://github.com/GoogleContainerTools/distroless), with the list of images and tags.
- [Base images](https://docs.docker.com/build/building/base-images/), Docker Docs.
- [Ephemeral containers](https://kubernetes.io/docs/concepts/workloads/pods/ephemeral-containers/), Kubernetes documentation.
