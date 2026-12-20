# Exercises — 01 Beginner

One exercise per lesson. Try each one before you open the solution. Image IDs on your machine will differ from the
ones shown.

## Exercise 1 — First Dockerfile

Lesson: [Your first Dockerfile](../01-first-dockerfile.md)

1. Build [`examples/hello-web`](../examples/hello-web/) as `lele-shop:exercise`, run it so that it answers on port
   `9000` of your machine, and request the path `/health`.
2. In an empty folder outside the repository, create `motd.txt` with the text `Welcome to the LeLe Shop` and a
   Dockerfile based on `alpine:3.25` that prints the file when the container starts. Build it as `motd:0.1.0` and run
   it.
3. In the same folder, try `COPY ../outside.txt /outside.txt` (create the file first). What happens, and why?

<details>
<summary>Solution</summary>

```bash
cd 02-images/01-beginner/examples/hello-web
docker build -t lele-shop:exercise .
docker run -d --name ex1 -p 9000:8000 lele-shop:exercise
curl -s http://localhost:9000/health     # {"service": "lele-shop", "status": "ok", "path": "/health"}
docker rm -f ex1
```

The application still listens on `8000` inside the container; `-p 9000:8000` maps a different host port to it.

```dockerfile
FROM alpine:3.25
COPY motd.txt /motd.txt
CMD ["cat", "/motd.txt"]
```

```bash
docker build -t motd:0.1.0 .
docker run --rm motd:0.1.0               # Welcome to the LeLe Shop
```

The build fails with `"/outside.txt": not found`. `COPY` can only read files inside the build context (the folder you
passed to `docker build`). This is a safety feature: a Dockerfile cannot pull arbitrary files from your machine.

</details>

## Exercise 2 — Layers

Lesson: [Images are layers](../02-layers.md)

In an empty folder, create a 20 MB file with `head -c 20000000 /dev/urandom > data.bin` and this Dockerfile:

```dockerfile
FROM alpine:3.25
ENV SHOP_NAME="LeLe Shop"
RUN mkdir /data
COPY data.bin /data/data.bin
RUN gzip -k /data/data.bin
RUN rm /data/data.bin
LABEL org.opencontainers.image.title="ex2"
CMD ["ls", "-l", "/data"]
```

1. Before building: how many file-system layers does it add on top of `alpine:3.25`? Which instructions add none?
2. Build it as `ex2:before` and check your answer. The final image holds one 20 MB file. Why is it about 40 MB bigger
   than `alpine:3.25`?
3. Write a Dockerfile that produces the same `/data/data.bin.gz` with a single file-system layer and build it as
   `ex2:after`. Compare the sizes.

<details>
<summary>Solution</summary>

1. Four: `RUN mkdir`, `COPY`, `RUN gzip`, and `RUN rm`. `ENV`, `LABEL`, and `CMD` only change configuration.
2. Check:

   ```bash
   docker build -t ex2:before .
   docker image inspect -f '{{len .RootFS.Layers}}' ex2:before alpine:3.25    # 5 and 1
   docker history ex2:before
   ```

   The `COPY` layer holds the 20 MB `data.bin`, the `gzip` layer adds the 20 MB `data.bin.gz` (random data does not
   compress), and the `rm` layer only hides `data.bin`. Both files are in the image.
3. Compress before the build, so that the original never enters the image:

   ```bash
   gzip -k data.bin
   ```

   ```dockerfile
   FROM alpine:3.25
   ENV SHOP_NAME="LeLe Shop"
   LABEL org.opencontainers.image.title="ex2"
   COPY data.bin.gz /data/data.bin.gz
   CMD ["ls", "-l", "/data"]
   ```

   ```bash
   docker build -f Dockerfile.fixed -t ex2:after .
   docker image ls ex2
   ```

   ```text
   IMAGE        ID             DISK USAGE   CONTENT SIZE   EXTRA
   ex2:after    e28affd6b67e         53MB         23.9MB
   ex2:before   4570d82be79c       93.1MB         43.9MB
   ```

   `COPY` creates `/data` itself, so `RUN mkdir` is not needed. When a file must be processed during the build, do it
   in **one** `RUN` and delete what you do not need in the same `RUN`. Multi-stage builds (next level) are the
   general solution.

</details>

## Exercise 3 — Tags and versions

Lesson: [Tags and versions](../03-tags-and-versions.md)

Use [`examples/greeter`](../examples/greeter/), which takes its version from `--build-arg APP_VERSION=...`.

1. Run `docker build -t greeter .`. Which tag did the image get?
2. Release version `1.0.0` so that users can choose `1.0.0`, `1.0`, or `1`.
3. Release `1.1.0` the same way. Predict what `docker run --rm greeter:1` and `docker run --rm greeter:1.0` print, then
   check.
4. Which tag would you put in a production deployment, and why?

<details>
<summary>Solution</summary>

1. `latest`, the default when no tag is given: `docker image ls greeter` shows `greeter:latest`.
2. Release 1.0.0 (first command), then 1.1.0 for step 3 (second command), and check:

   ```bash
   docker build --build-arg APP_VERSION=1.0.0 -t greeter:1.0.0 -t greeter:1.0 -t greeter:1 .
   docker build --build-arg APP_VERSION=1.1.0 -t greeter:1.1.0 -t greeter:1.1 -t greeter:1 .
   ```

   ```bash
   docker run --rm greeter:1        # Hello, World! (image version 1.1.0)
   docker run --rm greeter:1.0      # Hello, World! (image version 1.0.0)
   docker image ls --format '{{.Repository}}:{{.Tag}} {{.ID}}' greeter
   ```

3. `greeter:1` moved to 1.1.0; `greeter:1.0` stayed on 1.0.0 because no new 1.0.x was released.
4. The full version (`1.1.0`), or a digest if you need the exact content. A deployment must be repeatable and must
   change only when you decide to change it; `1`, `stable`, and `latest` can change under you.

Clean up: `docker image rm greeter:latest greeter:1.0.0 greeter:1.0 greeter:1 greeter:1.1.0 greeter:1.1`.

</details>

## Exercise 4 — Dockerfile instructions

Lesson: [Dockerfile instructions you will use every day](../04-dockerfile-instructions.md)

Build [`examples/greeter`](../examples/greeter/) as `greeter:0.1.0`.

1. Greet `Grace` in Spanish without rebuilding the image.
2. Predict, then check, what `docker run --rm greeter:0.1.0 --version` prints. How do you really get the Python
   version?
3. Print the values of `APP_VERSION` and `GREETING_LANGUAGE` inside a container, without changing the image.
4. A teammate changes the entrypoint to the shell form, `ENTRYPOINT python greet.py`. What does
   `docker run --rm greeter:shell Ada` print now? Why?

<details>
<summary>Solution</summary>

```bash
docker run --rm -e GREETING_LANGUAGE=es greeter:0.1.0 Grace           # Hola, Grace! (image version 0.1.0)
docker run --rm greeter:0.1.0 --version                               # Hello, --version! (image version 0.1.0)
docker run --rm --entrypoint python greeter:0.1.0 --version           # Python 3.15.3
docker run --rm --entrypoint printenv greeter:0.1.0 APP_VERSION GREETING_LANGUAGE
```

```text
0.1.0
en
```

`--version` replaces `CMD`, so it becomes an argument of `greet.py`, which treats it as a name. To run another program,
replace the `ENTRYPOINT`.

With the shell form, the result is `Hello, World! (image version 0.1.0)`: `Ada` is ignored. A shell-form
`ENTRYPOINT` runs `/bin/sh -c "python greet.py"` and ignores both `CMD` and the `docker run` arguments. It also makes
the shell PID 1. hadolint reports `DL3025` for that line. Use the exec form.

</details>
