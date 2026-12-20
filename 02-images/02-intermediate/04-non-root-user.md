# Running as a non-root user

Unless the image says otherwise, the process in a container runs as **root** (user ID 0). Containers isolate it, but
it is the same user ID the host kernel knows as root. If an attacker breaks into the application, or breaks out of the
container through a kernel or runtime bug, root makes everything worse. The fix is one instruction: `USER`.

## Learning objectives

- Check which user an image runs as.
- Create a dedicated user in a Dockerfile and switch to it with `USER`.
- Give the user write access only where the application needs it.

## Explanation

What root inside a container can do that a normal user cannot:

- Change any file in the image, for example replace the application code after a break-in.
- Read and write files in mounted folders and volumes that belong to root on the host.
- Use the capabilities Docker grants by default, which make container escapes easier when a bug exists.

The pattern for your own images:

1. Create a system user and group with a **fixed numeric ID** (for example `10001`), so that file ownership is
   predictable across images and hosts.
2. Copy the application as root. The files stay owned by root, so the application can read but not change its own
   code.
3. If the application must write somewhere, create that folder and give it to the user (`chown`, or
   `COPY --chown=10001:10001`).
4. Switch with `USER 10001:10001` near the end. Numeric IDs let Kubernetes check `runAsNonRoot` without reading the
   image's `/etc/passwd`.

Ports below 1024 are not a reason to stay root: Docker sets `net.ipv4.ip_unprivileged_port_start` to `0` inside
containers, so any user can listen on port 80.

## Example

The single-stage image from [lesson 1](01-build-cache.md) has no `USER` instruction:

```bash
docker run --rm catalog-api:ordered id
```

```text
uid=0(root) gid=0(root) groups=0(root)
```

The [catalog API Dockerfile](examples/catalog-api/Dockerfile) adds a user in the runtime stage:

```dockerfile
# An unprivileged user with a fixed ID. The application never needs root.
RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY healthcheck.py .
COPY app/ app/

# Numeric IDs let Kubernetes verify "runAsNonRoot" without reading /etc/passwd.
USER 10001:10001
```

Build it from [`examples/catalog-api`](examples/catalog-api/) and check:

```bash
docker build -t catalog-api:0.1.0 .
docker image inspect -f '{{.Config.User}}' catalog-api:0.1.0
docker run -d --name catalog -p 8000:8000 catalog-api:0.1.0
docker exec catalog id
docker exec catalog touch /app/new-file
docker exec catalog ls -ln /app
```

```text
10001:10001
uid=10001(app) gid=10001(app) groups=10001(app)
touch: cannot touch '/app/new-file': Permission denied
total 8
drwxr-xr-x 2 0 0 4096 Dec 20 04:13 app
-rw-r--r-- 1 0 0  305 Dec 20 04:13 healthcheck.py
```

The application runs as `app` and cannot modify its own code, which is owned by user `0`. The API still works:

```bash
curl -s http://localhost:8000/products/2
docker rm -f catalog
```

```text
{"id":2,"name":"LeLe t-shirt","price":20.0}
```

Anyone who runs the image can still choose another user with `docker run --user` (`--user 0` gives root back). The
image sets a safe default; platforms like Kubernetes can then **enforce** non-root.

```bash
docker run --rm --user 0 catalog-api:0.1.0 id
```

```text
uid=0(root) gid=0(root) groups=0(root)
```

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--non-root-user).

## Further reading

- [Dockerfile reference: USER](https://docs.docker.com/reference/dockerfile/#user).
- [Docker security: Linux kernel capabilities](https://docs.docker.com/engine/security/#linux-kernel-capabilities).
- [OWASP Docker Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html).
