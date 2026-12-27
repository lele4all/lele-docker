# Interview preparation — Images

Thirteen questions interviewers ask about images and Dockerfiles, from junior to senior roles. For each one: the reasoning a
good answer shows, a common wrong answer, and the follow-up you are likely to get.

Try to answer out loud before you read. Many of these questions start with "how would you improve this Dockerfile?":
practice by reviewing the Dockerfile in the [challenge](../02-intermediate/challenges/01-optimize-a-dockerfile.md).

| # | Question | Level |
| --- | --- | --- |
| 1 | [Image layers](#1-what-is-an-image-layer-and-why-does-it-matter) | 01 |
| 2 | [A deleted file still makes the image big](#2-you-delete-a-large-file-in-a-later-run-why-is-the-image-still-large) | 01 |
| 3 | [`CMD` versus `ENTRYPOINT`](#3-what-is-the-difference-between-cmd-and-entrypoint) | 01 |
| 4 | [`ARG` versus `ENV`](#4-what-is-the-difference-between-arg-and-env) | 01 |
| 5 | [Tags versus digests](#5-what-is-the-difference-between-a-tag-and-a-digest-and-which-do-you-deploy) | 01 |
| 6 | [Slow builds](#6-every-code-change-reinstalls-all-dependencies-how-do-you-fix-it) | 02 |
| 7 | [Shrinking a 1 GB image](#7-how-would-you-make-a-1-gb-image-smaller) | 02 |
| 8 | [Secrets in images](#8-how-do-secrets-end-up-in-images-and-how-do-you-prevent-it) | 02 |
| 9 | [Running as root](#9-why-should-a-container-not-run-as-root-and-how-do-you-change-it) | 02 |
| 10 | [`HEALTHCHECK` without `curl`](#10-how-do-you-add-a-health-check-to-a-minimal-image) | 02 |
| 11 | [Choosing a base image](#11-how-do-you-choose-between-slim-alpine-distroless-and-scratch) | 03 |
| 12 | [Releasing an image](#12-how-do-you-make-sure-production-runs-exactly-the-image-you-tested) | 03 |
| 13 | [SBOM, provenance, and signatures](#13-what-do-an-sbom-provenance-and-a-signature-each-give-you) | 03 |

## 1. What is an image layer, and why does it matter?

**A good answer:** an image is a stack of read-only layers. Each instruction that changes files (`RUN`, `COPY`, `ADD`)
adds one; instructions like `ENV` and `CMD` only change metadata. Layers are content-addressed and shared, so images
built on the same base store and download it once. The build cache works per layer, and a container adds one thin
writable layer on top. Layers explain build speed, image size, and why deleted files can still be in an image.

**Common wrong answer:** "Each layer is a full copy of the file system." A layer holds only the differences from the
one below.

**Follow-ups:** How do you see an image's layers? (`docker history`, `docker image inspect`.) What happens to files a
container writes? (They go to its writable layer and disappear with the container; use volumes for data.)

## 2. You delete a large file in a later `RUN`. Why is the image still large?

**A good answer:** layers only add. The file is stored in the layer that created it; the later layer only records a
"deleted" marker that hides it. Create and remove temporary files **in the same `RUN`**, keep them out of the build
context, or use a multi-stage build so they never reach the final stage. The same mechanism makes a "deleted" secret
recoverable from the image.

**Common wrong answer:** "Docker removes the file, so the space is freed." Not in earlier layers, which are immutable.

**Follow-ups:** How would you find which layer is big? (`docker history`, or tools such as `dive`.) Why does
`apt-get install` usually end with `rm -rf /var/lib/apt/lists/*` in the same `RUN`?

## 3. What is the difference between `CMD` and `ENTRYPOINT`?

**A good answer:** `ENTRYPOINT` is the executable the container always runs; `CMD` provides default arguments (or the
whole default command when there is no `ENTRYPOINT`). Arguments after the image name in `docker run` replace `CMD`;
`--entrypoint` replaces `ENTRYPOINT`. Use the **exec form** (JSON array) for both: the shell form runs
`/bin/sh -c`, which becomes PID 1, does not forward `SIGTERM`, and makes a shell-form `ENTRYPOINT` ignore `CMD` and
the run arguments.

**Common wrong answer:** "They are the same; `ENTRYPOINT` just cannot be overridden." It can, with `--entrypoint`,
and the two are designed to work together.

**Follow-ups:** Why does `docker stop` take 10 seconds for an image with `CMD python app.py`? (The shell is PID 1 and
ignores `SIGTERM`.) When is an entrypoint script useful, and what must it end with? (`exec "$@"`.)

## 4. What is the difference between `ARG` and `ENV`?

**A good answer:** `ARG` exists only during the build and is set with `--build-arg`; `ENV` is set during the build
**and** in every container, and can be overridden with `docker run -e`. A common pattern copies a build argument into
an environment variable (`ENV APP_VERSION=${APP_VERSION}`) when the application needs it. Neither is safe for
secrets: their values are visible in the image history or configuration.

**Common wrong answer:** "`ARG` is safe for passwords because it disappears after the build." Its value is recorded in
the build history of the layers that use it.

**Follow-ups:** How do you pass a secret to a build step, then? (BuildKit secret mounts, `RUN --mount=type=secret`.)
What does a changed `ARG` do to the cache? (It invalidates the `RUN` steps that use it.)

## 5. What is the difference between a tag and a digest, and which do you deploy?

**A good answer:** a tag is a movable pointer, like a Git branch; a digest (`sha256:...`) identifies exact content and
never changes. Tags give readable versions and let patches flow in (`python:3.15-slim` moves with every patch);
digests give repeatable builds and deployments. A good practice is full version tags for your own images, and base
images pinned by version tag, often with a digest (`FROM python:3.15-slim@sha256:...`) kept current by a bot such as
Dependabot or Renovate.

**Common wrong answer:** "Tags are immutable." Any tag can be pushed again, unless the registry enforces immutability.

**Follow-ups:** What does `latest` mean? (Only "the tag used when none is given".) How do you roll back a deployment?
(Deploy the previous version tag or digest; never rebuild it.)

## 6. Every code change reinstalls all dependencies. How do you fix it?

**A good answer:** the Dockerfile copies the code before installing dependencies, so any code change invalidates the
install step and everything after it. Copy the dependency manifest first (`requirements.txt`, `package.json` and its
lock file, `go.mod`), install, then copy the code. Add a `.dockerignore` so that unrelated files do not invalidate the
cache. In CI, reuse the cache between runs (registry or GitHub Actions cache backends) and consider BuildKit cache
mounts for package managers.

**Common wrong answer:** "Use `--no-cache`." That makes every build slow, not faster.

**Follow-ups:** What does Docker compare to decide whether a `COPY` is cached? (File checksums.) And a `RUN`? (Only
the command text, so `apt-get update` can be stale.)

## 7. How would you make a 1 GB image smaller?

**A good answer:** measure first (`docker history`), then work from the biggest win: a smaller base (`slim`, Alpine
with its musl trade-offs, distroless, or `scratch` for static binaries); a multi-stage build so compilers and build
tools stay out of the final image; no package caches (`--no-cache-dir`, `--no-install-recommends`, clean apt lists in
the same `RUN`); a `.dockerignore`. Explain why it matters: faster pulls and scaling, and fewer packages to patch and
scan.

**Common wrong answer:** "Squash all layers into one." It can remove hidden files, but it breaks layer sharing and
caching, and it does not address the real causes.

**Follow-ups:** Trade-offs of Alpine for Python or Java? (musl compatibility, fewer prebuilt wheels.) How do you
debug a container with no shell? (Logs, `docker debug`, ephemeral debug containers in Kubernetes.)

## 8. How do secrets end up in images, and how do you prevent it?

**A good answer:** through `COPY . .` with a `.env` or key in the build context, through `ENV` or `ARG` values, or
through a file deleted in a later layer. Prevent it with explicit `COPY` instructions and a `.dockerignore`, runtime
configuration (`-e`, env files, orchestrator secrets), BuildKit secret mounts for build-time credentials, and secret
scanning in CI. If a secret was pushed in an image, **rotate it**: deleting the tag does not remove copies others
pulled.

**Common wrong answer:** "Our registry is private, so it is fine." Images get copied to laptops, CI caches, and other
registries.

**Follow-ups:** How would you check an existing image? (`docker history`, `docker image inspect`, a secret scanner such
as Trivy, covered in `05-container-security`.)

## 9. Why should a container not run as root, and how do you change it?

**A good answer:** root in a container is user ID 0 on the host kernel. After a break-in, root can modify the
application, read root-owned mounted files, and use default capabilities that make escapes easier if a kernel or
runtime bug exists. Create a system user with a fixed numeric ID, keep the code owned by root (read-only for the app),
give it write access only where needed, and end the Dockerfile with `USER 10001:10001`. Platforms can enforce it
(Kubernetes `runAsNonRoot`).

**Common wrong answer:** "We need root to listen on port 80." Docker allows any user to bind low ports inside
containers, and you can listen on 8080 and map the port anyway.

**Follow-ups:** Why a numeric ID? (Kubernetes can verify it without reading `/etc/passwd`.) What are rootless Docker
and user namespaces? (They map container root to an unprivileged host user.)

## 10. How do you add a health check to a minimal image?

**A good answer:** put the check in the image with `HEALTHCHECK`, using what the image already has: a small script in
the application's language (Python's `urllib`), or a check mode in the binary for `scratch` or distroless images. Do
not install `curl` just for the check. Keep it cheap and about this container only, tune interval, timeout, start
period, and retries, and remember that the Docker Engine does not restart unhealthy containers: Compose, Swarm, or an
orchestrator acts on the status. Kubernetes ignores `HEALTHCHECK` and uses its own probes.

**Common wrong answer:** "`apt-get install curl` and `curl -f localhost`." It works, but adds size and attack surface
to every container.

**Follow-ups:** How do the image's settings interact with `docker run --health-*`? (Runtime options override them;
`--no-healthcheck` disables the check.)

## 11. How do you choose between slim, Alpine, distroless, and `scratch`?

**A good answer:** start from what the application needs at runtime. A static binary fits `scratch`, or
`distroless/static` when it needs certificates or time zones. An interpreted language usually starts on `slim`: glibc, a
current language version, and a shell for debugging. Distroless removes the shell and package manager, but ties you to the
runtime version its distribution ships. Alpine is small, but musl breaks some prebuilt packages. Then compare who patches
the base, how fast, and how your team debugs it.

**Common wrong answer:** "The smallest one, because it has the fewest vulnerabilities." A distroless Python image can show
**more** findings than slim: Debian's Python is a package the scanner knows, while the official image compiles Python from
source, where the scanner sees nothing.

**Follow-ups:** An image on `scratch` starts, but HTTPS calls fail. Why? (No CA certificates.) How do you pin distroless?
(By digest, because it has no version tags, with a bot that updates it.)

## 12. How do you make sure production runs exactly the image you tested?

**A good answer:** build once, test that image by **digest**, then promote the same digest by adding the version tag, with
no second build. Deploy `name:version@sha256:...`: the tag is for people, and the digest is what runs. Refuse to overwrite
a published version, and turn on immutable tags where the registry has them. For several platforms, the digest is the one
of the index, so it covers all of them. The March 2026 `trivy-action` incident is a good example: attackers moved 76
version tags, and references pinned by commit SHA or digest were not affected.

**Common wrong answer:** "We use version tags instead of `latest`." A version tag can be moved as easily as `latest`.

**Follow-ups:** What does `exec format error` mean? (The image is for another processor.) How do you build for ARM on an
x86 machine? (Cross-compile if the language can, otherwise QEMU emulation or a native builder.)

## 13. What do an SBOM, provenance, and a signature each give you?

**A good answer:** the SBOM says **what** is inside, so you can answer "are we affected?" without pulling every image.
Provenance says **how** it was built: source commit, base image digests, and parameters. A signature says **who** vouches
for it, and because it covers the digest of the index, it protects the other two from being swapped. A senior answer names
the limits: an SBOM misses what its tool does not recognize, detailed provenance records build arguments, and a signature
does not mean "safe". None of it helps unless something verifies the signature before deployment.

**Common wrong answer:** "The image is signed, so it has no vulnerabilities." It only proves the origin. A compromised
build job signs malware with a valid signature.

**Follow-ups:** Key pair or keyless signing? (Keyless ties the signature to an identity such as a CI workflow and leaves no
long-lived key to steal, but needs Sigstore's services and writes to a public log.) What do you do if the signing key leaks?
(Replace the trusted public key first, then sign the current images again.)

## Further reading

- [Dockerfile best practices](https://docs.docker.com/build/building/best-practices/), Docker Docs.
- [OWASP Docker Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html).
