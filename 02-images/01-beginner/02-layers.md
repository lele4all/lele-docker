# Images are layers

An image is not one big file. It is a stack of read-only **layers**, and most Dockerfile instructions add one. Knowing
this explains why builds are fast or slow, why images are big or small, and why deleting a file does not always
make an image smaller.

## Learning objectives

- Explain how Dockerfile instructions become layers.
- Read an image's layers with `docker history`.
- Explain the build cache and when a step runs again.
- Avoid layers that keep deleted files.

## Explanation

```mermaid
flowchart TB
    rw["Container: thin writable layer<br/>(lost when the container is removed)"]
    l4["COPY app.py . (12.3 kB)"]
    l3["WORKDIR /app"]
    base["python:3.15-slim layers<br/>(shared with every image built on it)"]
    rw --- l4 --- l3 --- base
```

- `RUN`, `COPY`, and `ADD` change files, so each one creates a layer with those changes.
- `CMD`, `EXPOSE`, `ENV`, `LABEL`, and similar instructions only change the image's **configuration**. They appear in
  the history with size `0B`.
- Layers are **shared**: ten images built on `python:3.15-slim` store its layers once on disk and download them once.
- A container adds one **writable layer** on top. Files the application writes go there, and they disappear with the
  container (that is why databases use volumes, a later topic).
- Layers only ever add. If one layer creates a file and a later layer deletes it, the later layer only hides it:
  the bytes are still in the image.

**The build cache.** Docker reuses a step's previous result when the instruction and its inputs did not change. For
`COPY`, the input is the content of the copied files. When a step runs again, **every step after it runs again too**,
because each layer is built on top of the previous one.
[Lesson 1 of the next level](../02-intermediate/01-build-cache.md) uses this to order instructions.

## Example

### Read the layers of your image

Using `lele-shop:0.1.0` from [lesson 1](01-first-dockerfile.md):

```bash
docker history lele-shop:0.1.0
```

```text
IMAGE          CREATED         CREATED BY                                      SIZE      COMMENT
89cf40c16a0c   2 minutes ago   CMD ["python" "app.py"]                         0B        buildkit.dockerfile.v0
<missing>      2 minutes ago   EXPOSE [8000/tcp]                               0B        buildkit.dockerfile.v0
<missing>      2 minutes ago   COPY app.py . # buildkit                        12.3kB    buildkit.dockerfile.v0
<missing>      2 minutes ago   WORKDIR /app                                    8.19kB    buildkit.dockerfile.v0
<missing>      25 hours ago    CMD ["python3"]                                 0B        buildkit.dockerfile.v0
...
```

The newest instruction is at the top. Below `CMD ["python3"]` are the layers of `python:3.15-slim`. `<missing>` only
means those steps were not built on your machine. Count the file-system layers:

```bash
docker image inspect -f '{{len .RootFS.Layers}}' lele-shop:0.1.0 python:3.15-slim
```

```text
6
4
```

Your two instructions that change files (`WORKDIR` creates `/app`, `COPY` adds `app.py`) added two layers.

### Watch the cache

Build the same image again without changes:

```bash
docker build --progress=plain -t lele-shop:0.1.0 .
```

```text
#6 [2/3] WORKDIR /app
#6 CACHED
#7 [3/3] COPY app.py .
#7 CACHED
```

Now change anything in `app.py` (for example, add `"version": "0.2.1"` to the JSON) and build again:

```text
#6 [2/3] WORKDIR /app
#6 CACHED
#7 [3/3] COPY app.py .
#7 DONE 0.0s
```

`WORKDIR` is reused; `COPY` runs again because its input changed. Undo the change before you continue
(`git checkout -- app.py`).

### Deleted files still cost space

Create an empty folder outside the repository with two Dockerfiles. Both download 50 MB, compute a checksum, and delete
the download:

```dockerfile
# Dockerfile.wasteful: one RUN per step
FROM alpine:3.25
RUN head -c 50000000 /dev/urandom > /tmp/download.bin
RUN sha256sum /tmp/download.bin > /checksum.txt
RUN rm /tmp/download.bin
```

```dockerfile
# Dockerfile.single: the same steps in one RUN
FROM alpine:3.25
RUN head -c 50000000 /dev/urandom > /tmp/download.bin \
 && sha256sum /tmp/download.bin > /checksum.txt \
 && rm /tmp/download.bin
```

`-f` chooses the Dockerfile to build:

```bash
docker build -f Dockerfile.wasteful -t layers-demo:wasteful .
docker build -f Dockerfile.single -t layers-demo:single .
docker image ls layers-demo
```

```text
IMAGE                  ID             DISK USAGE   CONTENT SIZE   EXTRA
layers-demo:single     7dda984e0d46         13MB         3.88MB
layers-demo:wasteful   a9f5cb6cf9b7        113MB         53.9MB
```

The final files are the same, but the wasteful image is 50 MB bigger. Its history shows why:

```bash
docker history layers-demo:wasteful
```

```text
IMAGE          CREATED         CREATED BY                                      SIZE      COMMENT
a9f5cb6cf9b7   2 minutes ago   RUN /bin/sh -c rm /tmp/download.bin # buildk…   8.19kB    buildkit.dockerfile.v0
<missing>      2 minutes ago   RUN /bin/sh -c sha256sum /tmp/download.bin >…   8.19kB    buildkit.dockerfile.v0
<missing>      2 minutes ago   RUN /bin/sh -c head -c 50000000 /dev/urandom…   50MB      buildkit.dockerfile.v0
<missing>      4 days ago      CMD ["/bin/sh"]                                 0B        buildkit.dockerfile.v0
<missing>      4 days ago      ADD alpine-minirootfs-3.25.1-x86_64.tar.gz /…   9.12MB    buildkit.dockerfile.v0
```

The 50 MB layer is still there; the `rm` layer only hides the file. Rule: **clean up in the same `RUN` that created
the mess** (package caches, downloads, build tools). The same rule makes secrets dangerous: a secret copied in one layer
and deleted in the next can still be extracted from the image.

Clean up:

```bash
docker image rm layers-demo:wasteful layers-demo:single
```

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--layers).

## Further reading

- [Understanding image layers](https://docs.docker.com/get-started/docker-concepts/building-images/understanding-image-layers/).
- [Build cache](https://docs.docker.com/build/cache/).
