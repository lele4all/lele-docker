# 03 — Advanced

Containers that find each other and keep their data are enough for a laptop. A server needs more: limits on who can talk
to whom, a firewall that really applies to your containers, a method to find out why a connection fails, and storage that
matches how long the data must live.

## Learning objectives

By the end of this level you will be able to:

- Split an application into network zones, and remove internet access from the containers that do not need it.
- Explain why a host firewall such as `ufw` does not protect published ports, and filter them in the right place.
- Diagnose a failing connection from its error message, without installing tools in the container.
- Choose between the writable layer, `tmpfs`, and a volume, and limit how much memory a `tmpfs` can take.
- Share a volume between containers with different users, and give each one only the folder it needs.

## Expected outcome

You can take a small application, draw which connections it needs, block every other one, and prove both with commands.

## Prerequisites

[02 — Intermediate](../02-intermediate/README.md). The [read-only root file systems](../../05-container-security/03-advanced/04-read-only-root-file-systems.md)
lesson in `05-container-security` covers `--read-only` and the security side of `tmpfs`; this level does not repeat it.

## Estimated time

5–6 hours, plus 2–3 hours for the challenge.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Network zones and isolation](01-network-zones-and-isolation.md) | 60 min |
| 2 | [Published ports and the firewall](02-published-ports-and-the-firewall.md) | 75 min |
| 3 | [Debugging container networks](03-debugging-container-networks.md) | 75 min |
| 4 | [Temporary data with `tmpfs`](04-temporary-data-with-tmpfs.md) | 45 min |
| 5 | [Sharing volumes safely](05-sharing-volumes-safely.md) | 60 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).
When you finish, try the [challenge](challenges/01-segment-the-shop-and-prove-it.md): no solution is given.

Images used in this level: `alpine:3.25`, `nginx:1.30-alpine`, `postgres:18-alpine`, `python:3.15-slim`, and
`nicolaka/netshoot:v0.15`, a toolbox of network programs (a 213 MB download). Commands were run with Docker Engine 29.10
on Linux, with its default `iptables` firewall backend. Everything runs locally, at no cost.

> **Docker Desktop (Windows and macOS):** "the host" in these lessons is the Linux virtual machine that Docker Desktop
> runs, not your laptop. Lesson 2 changes firewall rules on the host: do it with Docker Engine on Linux or inside WSL2.
