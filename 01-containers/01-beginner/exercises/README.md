# Exercises — 01 Beginner

One exercise per lesson. Try each one before you open the solution. Clean up the containers you create at the end
of each exercise.

## Exercise 1 — What is a container?

Lesson: [What is a container?](../01-what-is-a-container.md)

1. Run `hostname` in two containers from `alpine:3.25`, one after the other. Are the host names the same?
2. Run `ls /` in a container. Compare it with `ls /` on your machine. Where do the container's files come from?
3. In your own words: if containers share the host kernel, why can an Alpine container run on an Ubuntu host?

<details>
<summary>Solution</summary>

```bash
docker run --rm alpine:3.25 hostname     # for example 911810f343a5
docker run --rm alpine:3.25 hostname     # a different value, for example f76306718bb7
docker run --rm alpine:3.25 ls /
```

1. Different: each `docker run` creates a new container, and each container gets its own host name (by default,
   the start of its ID). This is the UTS namespace at work.
2. The container's files come from the `alpine:3.25` image, not from your disk.
3. A Linux distribution is mostly user-space files: a shell, libraries, a package manager. The image provides those.
   They all talk to the same Linux kernel through the same system calls, so any Linux image runs on any Linux kernel
   that is new enough. A Windows image cannot run on a Linux kernel for the same reason.

</details>

## Exercise 2 — Running containers

Lesson: [Running containers](../02-running-containers.md)

1. Run nginx in the background, named `shop-web`, reachable on host port `8090`. Check it with `curl -I` or your browser.
2. Try to start a second nginx on host port `8090`. What happens and why?
3. Start it on port `8091` instead, named `shop-web-2`.
4. Open an interactive shell in a new `alpine:3.25` container and print the file `/etc/os-release`. Leave the shell.
5. Remove both nginx containers with one command.

<details>
<summary>Solution</summary>

```bash
docker run -d --name shop-web -p 8090:80 nginx:1.30-alpine
curl -I http://localhost:8090                     # HTTP/1.1 200 OK

docker run -d --name shop-web-2 -p 8090:80 nginx:1.30-alpine
```

The second command fails with an error that ends in `Bind for 0.0.0.0:8090 failed: port is already allocated`.
Only one process can listen on a host port. The container was created but not started, so remove it before you reuse
its name:

```bash
docker rm shop-web-2
docker run -d --name shop-web-2 -p 8091:80 nginx:1.30-alpine

docker run -it --rm alpine:3.25 sh
/ # cat /etc/os-release
/ # exit

docker rm -f shop-web shop-web-2
```

</details>

## Exercise 3 — `ps`, `logs`, and `exec`

Lesson: [Looking inside: `ps`, `logs`, and `exec`](../03-ps-logs-and-exec.md)

1. Start nginx in the background as `shop-web` on port `8090`.
2. Send three requests, one of them to a page that does not exist: `curl -s http://localhost:8090/missing`.
3. Show only the log lines that contain ` 404 `.
4. Without leaving your terminal's shell, print the nginx home page file from inside the container:
   `/usr/share/nginx/html/index.html`. Show only its `<title>` line.
5. List running containers showing only names and ports.

<details>
<summary>Solution</summary>

```bash
docker run -d --name shop-web -p 8090:80 nginx:1.30-alpine
curl -s http://localhost:8090 > /dev/null
curl -s http://localhost:8090 > /dev/null
curl -s http://localhost:8090/missing > /dev/null

docker logs shop-web 2>&1 | grep " 404 "
```

```text
172.17.0.1 - - [20/Dec/2026:02:46:38 +0000] "GET /missing HTTP/1.1" 404 153 "-" "curl/8.5.0" "-"
```

`2>&1` sends standard error into the pipe too: nginx writes errors there, and `docker logs` keeps both streams.

```bash
docker exec shop-web grep "<title>" /usr/share/nginx/html/index.html    # <title>Welcome to nginx!</title>
docker ps --format '{{.Names}}  {{.Ports}}'                             # shop-web  0.0.0.0:8090->80/tcp
docker rm -f shop-web
```

</details>

## Exercise 4 — Container lifecycle

Lesson: [The container lifecycle](../04-container-lifecycle.md)

1. Run `docker run -d --name sleeper alpine:3.25 sleep 300`, then `time docker stop sleeper`.
   How long did it take, and what exit code does `docker ps -a` show?
2. Do the same with nginx (`docker run -d --name web nginx:1.30-alpine`). Compare the time and the exit code.
3. Explain the difference.
4. Remove both containers.

<details>
<summary>Solution</summary>

```bash
docker run -d --name sleeper alpine:3.25 sleep 300
time docker stop sleeper                         # real 0m10.1s
docker ps -a --format '{{.Names}} {{.Status}}'   # sleeper Exited (137) ...

docker run -d --name web nginx:1.30-alpine
time docker stop web                             # real 0m0.2s
docker ps -a --format '{{.Names}} {{.Status}}'   # web Exited (0) ...

docker rm sleeper web
```

`docker stop` sends a stop signal and waits 10 seconds. nginx handles it and exits at once with `0` (its image uses
`SIGQUIT` as the stop signal, see [level 03](../../03-advanced/02-graceful-shutdown.md)). `sleep` gets `SIGTERM`.
`sleep` runs as process 1 in the container, and Linux does not apply default signal actions to process 1, so `sleep`
ignores `SIGTERM`. After 10 seconds Docker sends `SIGKILL`, and 128 + 9 = `137`.

This is why applications in containers must handle `SIGTERM`: otherwise every deployment waits for the timeout and
kills them in the middle of their work. Level `03-advanced` covers PID 1 and signals in depth.

</details>

## Exercise 5 — Pulling images

Lesson: [Pulling images: registries, tags, and digests](../05-pulling-images.md)

1. Pull `nginx:1.30-alpine` and write down its digest.
2. Write the full reference of that image, with registry, repository, tag, and digest.
3. A teammate's Dockerfile starts with `FROM python`. List two problems this can cause and propose a better line.
4. Run a container from the image **by digest** and print the nginx version.

<details>
<summary>Solution</summary>

```bash
docker pull nginx:1.30-alpine
```

```text
1.30-alpine: Pulling from library/nginx
Digest: sha256:83cc137be6094da4a311e2882a048eb15d463ff06250f4c05dd611d27468bdce
Status: Image is up to date for nginx:1.30-alpine
docker.io/library/nginx:1.30-alpine
```

Full reference (your digest may be newer):
`docker.io/library/nginx:1.30-alpine@sha256:83cc137be6094da4a311e2882a048eb15d463ff06250f4c05dd611d27468bdce`.

`FROM python` means `python:latest`:

- Builds are not reproducible: the same Dockerfile gives a different image when a new Python version is released.
- A new major version can break the application without any change in your code, and you will not know why.
- `latest` is also a large image with many packages you do not need.

Better: `FROM python:3.15-slim`, a pinned minor version and a smaller variant, or the same with a digest in CI.

```bash
docker run --rm nginx@sha256:83cc137be6094da4a311e2882a048eb15d463ff06250f4c05dd611d27468bdce nginx -v
```

The image's entrypoint script prints a few configuration lines first; the last line is `nginx version: nginx/1.30.9`.

</details>
