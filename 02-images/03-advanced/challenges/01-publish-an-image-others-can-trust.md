# Challenge: publish an image others can trust

A partner company wants to run the LeLe Shop catalog API in its own data center. Its security team will not accept "it is on
our registry, just pull it". Its servers are a mix of `amd64` and `arm64`.

## Requirements

Start from a copy of [`examples/catalog-api`](../../02-intermediate/examples/catalog-api/) in `~/lele-practice`, and use a
local registry.

1. **Base image.** Choose slim or distroless and defend the choice. Every base image is pinned by tag **and** digest.
2. **Platforms.** One reference works on `linux/amd64` and `linux/arm64`. Choose between emulation and another way, and
   measure how long the build takes.
3. **Release script.** `release.sh VERSION` refuses a version that already exists, pushes without the version tag, starts and scans
   the image by digest, attaches an SBOM and provenance, signs, and adds the tag as the **last** step.
4. **Verification script.** `verify.sh IMAGE:VERSION` is the only file, together with the public key, that the partner
   receives. It prints the digest to deploy, or fails.
5. **Update plan.** A pinned digest never gets patches by itself. Describe who or what updates it, and how fast a critical
   fix reaches the partner.

## Acceptance criteria

- `release.sh` run twice with the same version fails the second time and changes nothing in the registry.
- If the application does not become healthy, or the scan finds a `CRITICAL` or `HIGH` vulnerability with a fix, no version
  tag exists afterwards.
- `verify.sh` fails for an unsigned image, for an image signed with another key, and for a tag that was moved after signing.
- The SBOM contains FastAPI with its version. You can name one component of the image that the SBOM does **not** contain.
- You have read the complete provenance, and it contains nothing you would not show the partner.
- `hadolint` reports no warnings with this repository's [`.hadolint.yaml`](../../../.hadolint.yaml).

## Deliverables

- The Dockerfile, both scripts, and the public key. Never commit the private key.
- An **Engineering Decisions** table with at least: base image, how you build for two platforms, key pair or keyless, and
  which scan findings block a release.
- A short answer for the partner's security team: which attacks does this process stop, and which one would still succeed?

No solution is provided. Share your design in
[Discussions](https://github.com/lele4all/lele-playground/discussions) if you want feedback.
