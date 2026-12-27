# Publish images: registries, digests, and platforms

So far your images lived on one machine. To run anywhere else they go through a **registry**, and two new questions
appear: is the image I pull the one that was tested, and does it run on this processor?

## Learning objectives

- Push an image to a registry and explain what each part of its name means.
- Show that a tag can change while a digest cannot, and deploy by digest.
- Build one image for `linux/amd64` and `linux/arm64`, without emulation.
- Describe a release process in which a version is published once.

## Explanation

### Names

```text
ghcr.io/lele4all/lele-shop-catalog:1.0.0@sha256:2fed9224c195...
└─────┘ └──────────────────────────┘└────┘└───────────────────┘
registry        repository            tag        digest
```

Without a registry, Docker uses Docker Hub (`docker.io`). A **tag** is a label that anyone with push access can move. A
**digest** is the checksum of the image's manifest: different content always has a different digest. With both, Docker
uses the digest, and the tag is there for people to read.

This is not theory. On 19 March 2026 attackers with stolen credentials moved 76 of the 77 version tags of the
`trivy-action` GitHub Action to malicious code that collected secrets from CI jobs, and days later they pushed malicious
Trivy images to Docker Hub. References pinned by commit SHA or image digest did not change
([advisory](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)).

### One name, several platforms

A program compiled for `amd64` does not run on an `arm64` processor (Apple silicon, AWS Graviton, Raspberry Pi). A
multi-platform image is an **index**: a small document that lists one manifest per platform. Each machine pulls the one
that fits.

```mermaid
flowchart LR
    tag["store-hours:1.1.0"] --> index["Index<br/>sha256:0d76..."]
    index --> amd["Manifest linux/amd64"] --> l1["Layers"]
    index --> arm["Manifest linux/arm64"] --> l2["Layers"]
```

There are three ways to build for a platform you do not have:

| Way | How | Speed |
| --- | --- | --- |
| Cross-compile | The compiler runs natively and produces code for the target | Fast; needs a language that supports it, such as Go |
| Emulate with QEMU | Every `RUN` executes in an emulated processor | Slow, but works for any Dockerfile |
| Native builders | One machine per platform | Fast; more infrastructure |

The [`store-hours` Dockerfile](examples/store-hours/Dockerfile) cross-compiles:

```dockerfile
FROM --platform=$BUILDPLATFORM golang:1.27-alpine AS build
ARG TARGETOS TARGETARCH
RUN CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build ...
```

`--platform=$BUILDPLATFORM` keeps the compiler on your own processor. BuildKit fills in `TARGETOS` and `TARGETARCH` for
each requested platform. The runtime stage has no `RUN`, so nothing needs emulation.

## Example

### A registry on your machine

A registry is an ordinary container. This one listens only on your machine, without a password, which is fine for
learning and for nothing else. (Port 5001, because macOS uses 5000.)

```bash
docker run -d --name registry -p 127.0.0.1:5001:5000 registry:3
cd ~/lele-docker/02-images/03-advanced/examples/store-hours
docker build -q --build-arg APP_VERSION=1.0.0 -t localhost:5001/store-hours:1.0.0 .
docker push localhost:5001/store-hours:1.0.0
```

```text
...
1.0.0: digest: sha256:38689c4fc11c5b1172173cb11a0ce0565d3b83ecface859eefc21cdb84241db7 size: 856
```

The registry name is part of the image name: that is how `docker push` knows where to go.

### Two platforms, one push

```bash
docker build -q --platform linux/amd64,linux/arm64 --build-arg APP_VERSION=1.1.0 \
  -t localhost:5001/store-hours:1.1.0 --push .
docker buildx imagetools inspect localhost:5001/store-hours:1.1.0 | grep -E '^Digest|Platform'
```

```text
Digest:    sha256:0d76399de07b2e3051892e4dabc0dd374daf15261d6d88fa5948453a3b7c9283
  Platform:    linux/amd64
  Platform:    linux/arm64
  Platform:    unknown/unknown
  Platform:    unknown/unknown
```

The two `unknown/unknown` entries are not platforms. They hold build information, the subject of
[lesson 3](03-sbom-and-provenance.md). Your digests will differ from the ones printed here.

> **If the build fails with "Multi-platform build is not supported for the docker driver":** your Engine still uses the
> old image store, which happens when it was upgraded from an older version. Turn on the
> [containerd image store](https://docs.docker.com/engine/storage/containerd/).

What happens if you run the wrong one?

```bash
docker run --rm --platform linux/arm64 localhost:5001/store-hours:1.1.0
```

```text
exec /store-hours: exec format error
```

That is the message to remember: **wrong processor**. Docker Desktop includes emulation, so there the container starts
(stop it with `Ctrl+C`). On an ARM machine, try `linux/amd64` instead.

### A tag moves, a digest does not

Save the digest of the release. Then someone in a hurry "fixes" version `1.1.0` and pushes it again:

```bash
digest="$(docker buildx imagetools inspect localhost:5001/store-hours:1.1.0 --format '{{.Manifest.Digest}}')"

docker build -q --platform linux/amd64,linux/arm64 --build-arg APP_VERSION=1.1.0-hotfix \
  -t localhost:5001/store-hours:1.1.0 --push .

docker run -d --name by-tag -p 8080:8080 --pull always localhost:5001/store-hours:1.1.0
docker run -d --name by-digest -p 8081:8080 "localhost:5001/store-hours@$digest"
sleep 1
curl -s localhost:8080/health
curl -s localhost:8081/health
docker rm -f by-tag by-digest
```

```text
{"arch":"amd64","status":"ok","version":"1.1.0-hotfix"}
{"arch":"amd64","status":"ok","version":"1.1.0"}
```

The same tag now runs different code, and a rollback "to 1.1.0" would not go back. The digest still gives the tested
image. Give the tag back to it, without building anything:

```bash
docker buildx imagetools create --tag localhost:5001/store-hours:1.1.0 "localhost:5001/store-hours@$digest"
docker buildx imagetools inspect localhost:5001/store-hours:1.1.0 --format '{{println .Manifest.Digest}}'
```

`imagetools create` copies the index inside the registry. It is also how you **promote** an image: test a digest, then
give that same digest its version tag.

### A real release

This repository publishes the image of its guided project in the GitHub Container Registry, which is free for public
images. You can inspect it without an account:

```bash
docker buildx imagetools inspect ghcr.io/lele4all/lele-shop-catalog:1.0.0 | grep -E '^Digest|Platform'
```

Its workflow, [`release-catalog.yml`](../../.github/workflows/release-catalog.yml), follows the order this lesson argues
for: refuse a version that exists, push both platforms **without a tag**, scan and start each one by digest, and only then
add the tag. It logs in with the short-lived `GITHUB_TOKEN`, so there is no registry password to leak.

Some registries can enforce this for you with **immutable tags** (Amazon ECR and Docker Hub have the setting). Turn it on
where it exists; pin digests either way.

Keep the registry running for the next lessons.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--publish-images).

## Further reading

- [Multi-platform builds](https://docs.docker.com/build/building/multi-platform/).
- [`docker buildx imagetools`](https://docs.docker.com/reference/cli/docker/buildx/imagetools/).
- [Working with the container registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry), GitHub Docs.
