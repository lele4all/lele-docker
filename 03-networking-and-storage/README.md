# 03 — Networking and storage

Connect containers to the outside world and to each other, and keep their data safe when containers come and go.
Every real application needs both: a web server is useless if nobody can reach it, and a database is useless if its
data disappears with the container.

## Levels

| Level | You will be able to | Estimated time |
| --- | --- | --- |
| [00 — Prerequisites](00-prerequisites/README.md) | Check that you have what this topic needs | 15 min |
| [01 — Beginner](01-beginner/README.md) | Publish ports, keep data in volumes, and share files with bind mounts | 3–4 h |
| [02 — Intermediate](02-intermediate/README.md) | Connect containers on private networks by name, and back up and restore their data | 3–4 h |
| [03 — Advanced](03-advanced/README.md) | Isolate network zones, filter published ports, debug connections, and use `tmpfs` and shared volumes safely | 5–6 h |
| [Interview preparation](interview/README.md) | Answer common interview questions about container networking and storage | 1–2 h |

Level `04-expert` (virtual Ethernet pairs and bridges, overlay file systems) is planned. Read-only root file systems are in
[`05-container-security`](../05-container-security/03-advanced/04-read-only-root-file-systems.md). This topic has no `05-real-world-projects`
level: the first project is in `04-docker-compose`.

## How to use this topic

- Do the levels in order. Level `02` builds on the volumes and ports from level `01`.
- Type the commands yourself instead of copying them. Mistakes are part of learning.
- Each lesson ends with an exercise. Try it before you open the solution.
- Most examples use a folder in `~/lele-practice`, as in [`01-containers`](../01-containers/README.md).
