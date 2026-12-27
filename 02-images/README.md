# 02 — Images

Write Dockerfiles, understand layers and the build cache, and build images that are small, fast to rebuild, and safe
to run. Every container you started in [01 — Containers](../01-containers/README.md) came from an image; in this topic
you build your own.

## Levels

| Level | You will be able to | Estimated time |
| --- | --- | --- |
| [00 — Prerequisites](00-prerequisites/README.md) | Check that you have what this topic needs | 15 min |
| [01 — Beginner](01-beginner/README.md) | Write a Dockerfile, build and run your image, read its layers, and tag versions | 4–5 h |
| [02 — Intermediate](02-intermediate/README.md) | Build images that rebuild fast, stay small, run as non-root, and report their health | 5–6 h |
| [03 — Advanced](03-advanced/README.md) | Choose minimal bases, publish for several platforms by digest, attach an SBOM and provenance, and sign images | 5–6 h |
| [Interview preparation](interview/README.md) | Answer common interview questions about images and Dockerfiles | 1–2 h |

Level `04-expert` (BuildKit, the OCI image specification) is planned. Scanning images is taught in
[05 — Container security](../05-container-security/03-advanced/05-scanning-images-with-trivy.md).

## How to use this topic

- The example applications live in each level's `examples/` folder. Clone the repository and build them yourself:
  `git clone https://github.com/lele4all/lele-docker.git`.
- Type the Dockerfiles instead of copying them. Each instruction is explained where it first appears.
- Each lesson ends with an exercise. Try it before you open the solution.
