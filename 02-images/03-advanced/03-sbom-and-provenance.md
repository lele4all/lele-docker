# SBOM and provenance

A new vulnerability is announced in Go. Which of your 40 images contain that version, and which commit do you rebuild
them from? Answering from memory does not scale. Two documents, created during the build and stored next to the image,
answer it.

## Learning objectives

- Attach an SBOM and a provenance attestation to an image, and read both from the registry.
- Search an SBOM for a package.
- Explain two limits: an SBOM lists only what its tool recognizes, and provenance can leak build arguments.

## Explanation

| Document | Question it answers | Created by |
| --- | --- | --- |
| **SBOM** (software bill of materials) | What is inside? Packages and versions | A scanner that BuildKit runs on the finished file system |
| **Provenance** | How was it built? Source commit, base image digests, parameters | BuildKit itself |

BuildKit stores both as **attestations**: extra manifests in the image's index. Those were the `unknown/unknown` entries
in lesson 2. They travel with the image and do not change what runs.

```mermaid
flowchart LR
    index["Index"] --> amd["linux/amd64 image"]
    index --> arm["linux/arm64 image"]
    index --> a1["Attestations for amd64<br/>SBOM + provenance"]
    index --> a2["Attestations for arm64<br/>SBOM + provenance"]
```

Provenance has two levels of detail. `mode=min`, the default, records the build without its arguments. `mode=max` adds
the arguments and every build step, which is better evidence, and more to leak.

Neither document **proves** anything yet: whoever can push to the registry can also push a false SBOM. Lesson 4 adds the
signature.

## Example

You need the registry of [lesson 2](02-publish-images.md#a-registry-on-your-machine).

### Attach both

```bash
cd ~/lele-docker/02-images/03-advanced/examples/store-hours
docker build -q --platform linux/amd64,linux/arm64 --build-arg APP_VERSION=1.2.0 \
  --sbom=true --provenance=mode=max -t localhost:5001/store-hours:1.2.0 --push .
```

### Read the SBOM

```bash
docker buildx imagetools inspect localhost:5001/store-hours:1.2.0 --format \
  '{{range (index .SBOM "linux/amd64").SPDX.packages}}{{println .name .versionInfo}}{{end}}'
```

```text
base-files 13.8+deb13u8
ca-certificates 20250419+deb13u1
github.com/lele4all/lele-docker/store-hours UNKNOWN
media-types 13.0.0
netbase 6.5
stdlib go1.27.5
tzdata 2026f-0+deb13u1
tzdata-legacy 2026f-0+deb13u1
sbom <nil>
```

This is the whole image, and the benefit of a minimal base: you can read it. (`sbom` is the document's own entry.) `stdlib`
is the Go standard library, compiled into the binary. A question such as "which images contain Go 1.27.5?" is now a
`grep` over stored files, not a new build or scan.

### Read the provenance

```bash
docker buildx imagetools inspect localhost:5001/store-hours:1.2.0 --format \
  '{{range (index .Provenance "linux/amd64").SLSA.buildDefinition.resolvedDependencies}}{{println .uri}}{{end}}'
docker buildx imagetools inspect localhost:5001/store-hours:1.2.0 --format \
  '{{json (index .Provenance "linux/amd64").SLSA.buildDefinition.externalParameters.request.root.request.args}}'
```

```text
pkg:docker/docker/buildkit-syft-scanner@stable-1?platform=linux%2Famd64
pkg:docker/golang@1.27-alpine?platform=linux%2Famd64
pkg:docker/gcr.io/distroless/static-debian13@nonroot?digest=sha256:8ce6dd87e982...
{
  "build-arg:APP_VERSION": "1.2.0",
  "vcs:localdir:context": "02-images/03-advanced/examples/store-hours",
  "vcs:localdir:dockerfile": "02-images/03-advanced/examples/store-hours",
  "vcs:revision": "69c54dce8201d4e697d367894e5d5e38924c19cb",
  "vcs:source": "https://github.com/lele4all/lele-docker"
}
```

From the image alone you know its commit, repository, and base images. Each dependency also carries the digest that the
tag had on the day of the build.

### Limit 1: build arguments become public

The Dockerfile does not even use `API_TOKEN`, but somebody passes it:

```bash
docker build -q --build-arg API_TOKEN=not-a-real-token --provenance=mode=max -t localhost:5001/leak:1 --push .
docker buildx imagetools inspect localhost:5001/leak:1 --format '{{json .Provenance}}' | grep not-a-real-token
```

```text
                "build-arg:API_TOKEN": "not-a-real-token"
...
```

The token is in the registry for everyone who can pull the image. With `mode=min` it is not in the provenance, but an
`ARG` that a step uses still shows in the image history. Build arguments are for versions, never for secrets.

### Limit 2: a scanner can skip what it does not understand

Scan the stored SBOM instead of the image:

```bash
docker buildx imagetools inspect localhost:5001/store-hours:1.2.0 \
  --format '{{json (index .SBOM "linux/amd64").SPDX}}' > store-hours.spdx.json
trivy sbom --debug store-hours.spdx.json 2>&1 | grep -i 'os is not\|unsupported os'
rm store-hours.spdx.json
```

```text
2026-12-27T13:53:57Z  DEBUG  OS is not detected.
2026-12-27T13:53:57Z  WARN   Unsupported os  family="none"
```

BuildKit's SBOM lists the Debian packages, but not in the way Trivy needs to recognize the distribution. Trivy then checks
**only** the Go binary and reports zero findings. On the distroless catalog API of lesson 1, the image scan finds 294
problems and the scan of this kind of SBOM finds 0.

A clean report is only as good as its input. If you scan stored SBOMs with Trivy, create them with Trivy as well
([`trivy image --format cyclonedx`](../../05-container-security/03-advanced/05-scanning-images-with-trivy.md)), and test
the process once on an image that you know has findings.

And remember lesson 1: software compiled from source, or copied in as a plain file, may be in no SBOM at all.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--sbom-and-provenance).

## Further reading

- [Build attestations](https://docs.docker.com/build/metadata/attestations/), Docker Docs.
- [SLSA](https://slsa.dev/), the framework that defines the provenance format.
- [SPDX](https://spdx.dev/), the SBOM format BuildKit uses.
