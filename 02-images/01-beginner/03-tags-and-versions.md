# Tags and versions

An image name like `lele-shop:0.1.0` has two parts: the **repository** (`lele-shop`) and the **tag** (`0.1.0`). Tags
are how people and tools decide which version to run, so they deserve the same care as version numbers in code.

## Learning objectives

- Give one image several tags and explain how tags relate to image IDs.
- Explain why a tag can move and why `latest` is a bad version.
- Refer to an image by **digest** when you need an exact, unchangeable reference.

## Explanation

```mermaid
flowchart LR
    t1["lele-shop:0.1.0"] --> i1["image b1945e44a56c"]
    t2["lele-shop:0.2.0"] --> i2["image 96327382b08c"]
    t3["lele-shop:0.2"] --> i2
    t4["lele-shop:stable"] --> i2
```

- A tag is a **pointer** to an image ID, like a Git branch pointing to a commit. One image can have many tags.
- Tags can **move**: building or tagging again with the same name points it to a new image. `python:3.15-slim` moves
  every time Python 3.15 or Debian gets a patch; that is how you get security fixes.
- `latest` is just the default tag when you write none. It is not "the newest version", it only means "whatever was
  last tagged without a version". Never depend on it: the LeLe rule is to pin every image by version tag.
- A **digest** (`sha256:...`) identifies the exact content of an image and can never point to anything else. Use it
  when you need builds to be exactly repeatable; use a version tag when you want patches.

A common scheme for your own images follows [Semantic Versioning](https://semver.org/): tag every build with the full
version (`0.2.0`) and move the shorter tags (`0.2`, and sometimes a channel like `stable`) to the newest patch.

## Example

Run these commands in a copy of [`examples/hello-web`](examples/hello-web/), so that the change below does not touch
the repository. Image IDs on your machine will be different.

Build version 0.1.0 with two tags, then add a third with `docker tag`:

```bash
docker build -t lele-shop:0.1.0 -t lele-shop:0.1 .
docker tag lele-shop:0.1.0 lele-shop:stable
docker image ls lele-shop
```

```text
IMAGE              ID             DISK USAGE   CONTENT SIZE   EXTRA
lele-shop:0.1      b1945e44a56c        183MB         44.6MB
lele-shop:0.1.0    b1945e44a56c        183MB         44.6MB
lele-shop:stable   b1945e44a56c        183MB         44.6MB
```

Three names, one image ID: the image is stored once. Now change `app.py` (add `"version": "0.2.0"` to the JSON) and
release 0.2.0, moving `stable`:

```bash
docker build -t lele-shop:0.2.0 -t lele-shop:0.2 -t lele-shop:stable .
docker image ls --format '{{.Repository}}:{{.Tag}} {{.ID}}' lele-shop
```

```text
lele-shop:0.2 96327382b08c
lele-shop:0.2.0 96327382b08c
lele-shop:stable 96327382b08c
lele-shop:0.1 b1945e44a56c
lele-shop:0.1.0 b1945e44a56c
```

`stable` moved to the new image. Anyone who runs `lele-shop:stable` from now on gets 0.2.0; anyone who pinned `0.1.0`
keeps the old version until they decide to upgrade.

Removing a tag removes the pointer, not the image, while another tag still points to it:

```bash
docker image rm lele-shop:0.1
```

```text
Untagged: lele-shop:0.1
```

### Digests

Every pulled image has a digest. Read it, and run the image by digest:

```bash
docker image inspect -f '{{index .RepoDigests 0}}' alpine:3.25
docker run --rm alpine@sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e cat /etc/alpine-release
```

```text
alpine@sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e
3.25.1
```

Your digest will differ if Alpine 3.25 got a patch since this lesson was written: that is the tag moving. In a
Dockerfile you can pin both, `FROM alpine:3.25@sha256:...`, which keeps the version readable and the content exact;
tools such as Dependabot or Renovate then update the digest for you.

Clean up:

```bash
docker image rm lele-shop:0.1.0 lele-shop:0.2.0 lele-shop:0.2 lele-shop:stable
```

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--tags-and-versions).

## Further reading

- [`docker image tag` reference](https://docs.docker.com/reference/cli/docker/image/tag/).
- [Semantic Versioning](https://semver.org/).
- [Image digests](https://docs.docker.com/reference/cli/docker/image/pull/#pull-an-image-by-digest-immutable-identifier).
