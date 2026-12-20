# Your first Dockerfile

A **Dockerfile** is a text file with the instructions to build an image. In this lesson you containerize a small web
service for the LeLe Shop and run it.

## Learning objectives

- Write a Dockerfile with `FROM`, `WORKDIR`, `COPY`, `EXPOSE`, and `CMD`.
- Build an image with `docker build` and explain the build context.
- Run a container from your own image.

## Explanation

```mermaid
flowchart LR
    df["Dockerfile<br/>+ build context<br/>(your files)"] -- "docker build" --> img["Image<br/>lele-shop:0.1.0"]
    img -- "docker run" --> c["Container"]
```

| Instruction | What it does |
| --- | --- |
| `FROM <image>` | The base image to start from. Every Dockerfile begins with it |
| `WORKDIR <path>` | Sets the working folder for the following instructions and for the container. Creates it if needed |
| `COPY <src> <dest>` | Copies files from the build context into the image |
| `RUN <command>` | Runs a command at build time, for example to install packages (next lessons) |
| `EXPOSE <port>` | Documents the port the application listens on. It does **not** publish it: `-p` does |
| `CMD [...]` | The default command a container runs |

The **build context** is the folder you pass to `docker build` (usually `.`). Docker sends it to the builder, and
`COPY` can only read files inside it.

The base image is a choice with consequences: `python:3.15-slim` is Debian with Python and little else, about 45 MB
compressed. The full `python:3.15` image adds compilers and tools you rarely need at runtime and is several times larger.

## Example

The application is [`examples/hello-web/app.py`](examples/hello-web/app.py): a web server that uses only the Python
standard library and answers every request with JSON. It also handles `SIGTERM`, so `docker stop` is instant
([why](../../01-containers/03-advanced/01-pid-1-and-signals.md)).

The [Dockerfile](examples/hello-web/Dockerfile):

```dockerfile
# Start from the official Python image, pinned to a minor version.
FROM python:3.15-slim

# All following instructions run in /app inside the image.
WORKDIR /app

# Copy the application from the build context into the image.
COPY app.py .

# Document the port the application listens on.
EXPOSE 8000

# The command a container runs when it starts.
CMD ["python", "app.py"]
```

Build it from the example folder. `-t` gives the image a name and a tag:

```bash
cd 02-images/01-beginner/examples/hello-web
docker build -t lele-shop:0.1.0 .
```

```text
#1 [internal] load build definition from Dockerfile
...
#5 [1/3] FROM docker.io/library/python:3.15-slim@sha256:614f36057c9e...
#6 [2/3] WORKDIR /app
#7 [3/3] COPY app.py .
#8 exporting to image
#8 naming to docker.io/library/lele-shop:0.1.0 done
```

Each `[n/3]` line is one instruction. In an interactive terminal the output is more compact and updates in place.

Run it, send a request, and read the logs:

```bash
docker run -d --name shop -p 8000:8000 lele-shop:0.1.0
curl -s http://localhost:8000/products
docker logs shop
```

```text
{"service": "lele-shop", "status": "ok", "path": "/products"}
listening on port 8000
172.17.0.1 - - [20/Dec/2026 04:06:56] "GET /products HTTP/1.1" 200 -
```

Stop it. The application's `SIGTERM` handler makes this immediate and clean:

```bash
docker stop shop
docker logs shop | tail -1        # received SIGTERM, shutting down
docker rm shop
docker image ls lele-shop
```

```text
IMAGE             ID             DISK USAGE   CONTENT SIZE   EXTRA
lele-shop:0.1.0   1df29b963788        183MB         44.6MB
```

**Content size** is the compressed size you would download; **disk usage** is the unpacked size. Most of it is the
base image, which is shared with every other image built on `python:3.15-slim`.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--first-dockerfile).

## Further reading

- [Dockerfile reference](https://docs.docker.com/reference/dockerfile/).
- [`docker build` reference](https://docs.docker.com/reference/cli/docker/buildx/build/).
