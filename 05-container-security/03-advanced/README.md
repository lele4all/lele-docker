# 03 — Advanced

A container is only as safe as the way it is run. In this level you remove the privileges a container does not need,
one layer at a time, and add a scanner that tells you what is already wrong inside your images.

## Learning objectives

By the end of this level you will be able to:

- Explain why root in a container is root on the host, and limit it with `--user`, user namespaces, and rootless mode.
- Drop Linux capabilities to the minimum a process needs, and block privilege escalation with `no-new-privileges`.
- Explain what seccomp and AppArmor or SELinux filter, and apply a custom seccomp profile.
- Run a container with a read-only root file system and writable `tmpfs` mounts only where needed.
- Scan images for vulnerabilities and secrets with the Trivy CLI, and turn the result into a pass or fail gate for CI.

## Expected outcome

You can take an nginx container started with Docker's defaults and run it with no unneeded capabilities, no way to gain
privileges, and a read-only file system, and you can show a report of the known vulnerabilities in its image.

## Prerequisites

[01 — Containers, 03 — Advanced](../../01-containers/03-advanced/README.md). Lesson 3 of
[01 — Containers, 02 — Intermediate](../../01-containers/02-intermediate/03-resource-limits.md) (resource limits) is
part of the same defense in depth.

## Estimated time

5–6 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Users and user namespaces](01-users-and-user-namespaces.md) | 1 h 15 min |
| 2 | [Linux capabilities](02-linux-capabilities.md) | 1 h |
| 3 | [Seccomp, AppArmor, and SELinux](03-seccomp-apparmor-and-selinux.md) | 1 h |
| 4 | [Read-only root file systems](04-read-only-root-file-systems.md) | 45 min |
| 5 | [Scanning images with Trivy](05-scanning-images-with-trivy.md) | 1 h 15 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).
When you finish, try the [challenge](challenges/01-harden-the-shop-web-server.md): no solution is given.

Images used in this level: `alpine:3.25`, `debian:13-slim`, and `nginx:1.30-alpine`. Scanner: Trivy CLI 0.77.0.
Commands were run with Docker Engine 29.9 on Linux. Writing a non-root `USER` into images is covered in `02-images`.

> **Docker Desktop (Windows and macOS):** containers run inside a Linux virtual machine, so "the host" in these lessons
> is that machine, not your laptop, and host commands such as `ps` do not see container processes. The user namespace
> example in lesson 1 changes the Engine configuration: run it with Docker Engine on Linux or inside WSL2.
