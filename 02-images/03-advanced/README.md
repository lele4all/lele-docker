# 03 — Advanced

An image that works on your laptop still has to survive production: other people pull it, run it on other processors, and
trust it. In this level you shrink the runtime to what the application needs, publish it so that a version cannot
change under your feet, record what is inside and how it was built, and sign it.

## Learning objectives

By the end of this level you will be able to:

- Choose between slim, distroless, and `scratch` bases, and explain why a smaller image is not automatically a safer one.
- Publish an image for several platforms, and deploy it by digest.
- Attach an SBOM and a provenance attestation to an image, read them, and know what they miss.
- Sign an image with `cosign`, verify it before you run it, and say what a signature does **not** prove.

## Expected outcome

You have a small Go service, published in a registry on your own machine for `linux/amd64` and `linux/arm64`, with an
SBOM, provenance, and a signature, and you can explain which attack or accident each of them stops.

## Prerequisites

[02 — Intermediate](../02-intermediate/README.md), and a clone of this repository in `~/lele-docker`. Lessons 1 and 3 use
the Trivy CLI: install it as shown in
[scanning images with Trivy](../../05-container-security/03-advanced/05-scanning-images-with-trivy.md#install-the-trivy-cli),
which also teaches how to read a scan. This level does not repeat it.

## Estimated time

5–6 hours, plus 2–3 hours for the challenge.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Minimal and distroless bases](01-minimal-and-distroless-bases.md) | 75 min |
| 2 | [Publish images: registries, digests, and platforms](02-publish-images.md) | 75 min |
| 3 | [SBOM and provenance](03-sbom-and-provenance.md) | 60 min |
| 4 | [Sign and verify images](04-sign-and-verify-images.md) | 75 min |

Do the lessons in order: lessons 2 to 4 use the same local registry. Exercises for every lesson, with solutions, are in
[exercises/](exercises/README.md). When you finish, try the [challenge](challenges/01-publish-an-image-others-can-trust.md):
no solution is given.

Example application: [`examples/store-hours`](examples/store-hours/), a Go service with no dependencies that says if a
LeLe Shop store is open in its own time zone.

Images used in this level: `golang:1.27-alpine`, `python:3.13-slim-trixie`, `python:3.15-slim`, `registry:3`, and the
distroless images `static-debian13` and `python3-debian13`. Tools: Trivy CLI 0.77.0 and cosign 3.1.7. Commands were run
with Docker Engine 29.10 and Buildx 0.39 on Linux. Everything runs locally, at no cost.
