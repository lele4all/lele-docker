# Pulling images: registries, tags, and digests

Every container starts from an image. This lesson explains where images come from, how they are named, and how to
pick a version you can trust to stay the same.

## Learning objectives

- Read a full image reference: registry, repository, tag, and digest.
- Pull, list, and remove images.
- Explain why LeLe pins versions and never uses `latest`.

## Explanation

Images are stored in **registries**. [Docker Hub](https://hub.docker.com/) is the default; others include the GitHub
Container Registry (`ghcr.io`) and cloud registries.

A full image reference has four parts:

```text
docker.io/library/alpine:3.25@sha256:deacde40...
└───┬───┘ └──────┬─────┘ └┬─┘ └───────┬───────┘
registry     repository   tag       digest
```

- **Registry:** omitted means `docker.io`.
- **Repository:** Docker Official Images live under `library/`, which you can omit. So `alpine` means
  `docker.io/library/alpine`.
- **Tag:** a human-readable label such as `3.25` or `1.30-alpine`. Omitted means `latest`.
- **Digest:** a hash of the image's content. It never changes.

### Tags move, digests do not

A tag is a pointer that the publisher can move. `alpine:3.25` moves from `3.25.0` to `3.25.1` when a patch is released;
`latest` can jump to a new major version overnight and break your application.

| Reference | Stability | Use it for |
| --- | --- | --- |
| `alpine` or `alpine:latest` | Can change to anything | Never in LeLe |
| `alpine:3.25` | Gets patch and security updates within 3.25 | Lessons and most applications |
| `alpine:3.25.1` | Changes only if republished | When you need a specific patch |
| `alpine@sha256:...` | Never changes | CI, production, supply-chain safety |

LeLe pins at least the minor version in every example so lessons keep working, and pins digests in CI.

### Multi-platform images

One tag usually points to an **index** with an image for each platform (`linux/amd64`, `linux/arm64`, ...).
Docker pulls the one that matches your machine, so the same command works on an Intel laptop and an Apple silicon Mac.

## Example

```bash
docker pull alpine:3.25
```

```text
3.25: Pulling from library/alpine
Digest: sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e
Status: Image is up to date for alpine:3.25
docker.io/library/alpine:3.25
```

The last line is the full reference. The digest you see will differ if a newer 3.25 patch has been released.

List local images:

```bash
docker pull alpine:3.24
docker image ls alpine
```

```text
IMAGE         ID             DISK USAGE   CONTENT SIZE   EXTRA
alpine:3.24   f59abe656b69         13MB         3.94MB
alpine:3.25   deacde40308b       13.1MB         3.97MB
```

Pull by digest. Copy the digest from your own `docker pull` output:

```bash
docker pull alpine@sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e
```

See which platforms a tag provides:

```bash
docker buildx imagetools inspect alpine:3.25
```

```text
Name:      docker.io/library/alpine:3.25
MediaType: application/vnd.oci.image.index.v1+json
Digest:    sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e

Manifests:
  Name:        docker.io/library/alpine:3.25@sha256:4982316723c1...
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    linux/amd64
  ...
```

The full output lists every platform: `linux/arm64/v8`, `linux/arm/v7`, and more. Entries marked `unknown/unknown`
are attestations, such as build provenance, not images you can run. Remove an image you no longer need:

```bash
docker image rm alpine:3.24
```

```text
Untagged: alpine:3.24
Deleted: sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
```

Docker refuses to remove an image that a container, even a stopped one, still uses. Remove the container first.

> **Security:** a pinned tag protects you from surprise upgrades, not from a malicious image. Choose trusted
> publishers (Docker Official Images, Verified Publishers, or your company's registry). Scanning and signing images is
> covered in `02-images` and `05-container-security`.

## Exercise

Do [exercise 5](exercises/README.md#exercise-5--pulling-images).

## Further reading

- [`docker image pull` reference](https://docs.docker.com/reference/cli/docker/image/pull/).
- [Docker Official Images](https://docs.docker.com/trusted-content/official-images/).
