# Interview preparation — Containers

Thirteen questions interviewers ask about containers, from junior to senior roles. For each one: the reasoning a good
answer shows, a common wrong answer, and the follow-up you are likely to get.

Try to answer out loud before you read. Interviewers care more about **why** than about command flags.

| # | Question | Level |
| --- | --- | --- |
| 1 | [Containers versus virtual machines](#1-what-is-the-difference-between-a-container-and-a-virtual-machine) | 01 |
| 2 | [Image versus container](#2-what-is-the-difference-between-an-image-and-a-container) | 01 |
| 3 | [A container exits right after it starts](#3-a-container-exits-immediately-after-it-starts-how-do-you-debug-it) | 01 |
| 4 | [Why not `latest`](#4-why-should-you-avoid-the-latest-tag) | 01 |
| 5 | [Slow `docker stop`](#5-docker-stop-takes-10-seconds-and-the-container-exits-with-137-why) | 01 |
| 6 | [Exit code 137](#6-a-container-keeps-dying-with-exit-code-137-what-do-you-check) | 02 |
| 7 | [Configuration and secrets](#7-how-do-you-pass-configuration-and-secrets-to-a-container) | 02 |
| 8 | [Restart policies](#8-which-restart-policy-would-you-use-and-is-it-enough-for-production) | 02 |
| 9 | [Data in a container](#9-what-happens-to-data-written-inside-a-container) | 02 |
| 10 | [Are containers secure?](#10-are-containers-a-security-boundary) | 02 |
| 11 | [Zombies and `--init`](#11-what-is-a-zombie-process-and-why-do-containers-get-them) | 03 |
| 12 | [A full disk from logs](#12-a-docker-host-ran-out-of-disk-and-varlibdocker-is-huge-what-happened) | 03 |
| 13 | [Running but broken](#13-docker-ps-says-up-but-users-get-errors-how-do-you-detect-and-handle-that) | 03 |

## 1. What is the difference between a container and a virtual machine?

**A good answer:** a virtual machine virtualizes hardware and runs its own kernel; a container is an isolated process
that **shares the host kernel**. Linux namespaces give it its own view of files, processes, network, and host name;
cgroups limit its resources. So containers start in milliseconds and weigh megabytes, while VMs offer a stronger
isolation boundary. Mention the trade-off, not just the speed.

**Common wrong answer:** "A container is a lightweight VM." It has no kernel of its own, which is exactly why it is
light, and why a kernel vulnerability can affect every container on the host.

**Follow-ups:** How does Docker run Linux containers on macOS or Windows? (Inside a Linux VM.) When would you still
choose a VM? (Different kernels or operating systems, strong multi-tenant isolation, or sandboxed runtimes such as
gVisor and Kata Containers in between.)

## 2. What is the difference between an image and a container?

**A good answer:** an image is a read-only, layered template: a file system plus metadata such as the default command.
A container is a runtime instance of an image with its own writable layer, process, and configuration. One image
can start many containers, and changes inside a container never change the image.

**Common wrong answer:** "A container is a running image, and when you stop it, it is gone." A stopped container still
exists, with its writable layer and logs, until it is removed.

**Follow-ups:** Where does a file written inside the container go? (The writable layer, deleted with the container.)
How do you keep data? (Volumes, in `03-networking-and-storage`.)

## 3. A container exits immediately after it starts. How do you debug it?

**A good answer** follows evidence, in order:

1. `docker ps -a`: read the status and **exit code**. `0` means the command simply finished; `1` an application error;
   `127` command not found; `137` killed.
2. `docker logs <name>`: works on stopped containers and usually names the problem (a missing variable, for example).
3. `docker inspect`: check the command, environment, and `OOMKilled`.
4. Reproduce interactively: `docker run -it --rm --entrypoint sh <image>` and run the command by hand.

The key insight: a container lives as long as its main process. A web server keeps it alive; a command that finishes,
or a process that goes to the background, ends it.

**Common wrong answer:** "Add a restart policy." That hides the problem in a restart loop.

**Follow-ups:** The logs are empty, what next? (Check the exit code, the entrypoint, and whether the process writes to
a file instead of standard output.)

## 4. Why should you avoid the `latest` tag?

**A good answer:** a tag is a movable pointer, and `latest` is just the default tag, not "the newest stable". Builds
become non-reproducible, a new major version can break you silently, and you cannot tell which version runs in
production. Pin a version tag for readability and a digest where immutability matters, such as CI and production,
and let a tool such as Dependabot propose updates.

**Common wrong answer:** "`latest` is always the most recent release." The publisher decides where it points, and some
images do not publish it at all.

**Follow-ups:** What is a digest? (A content hash that never changes.) What is the downside of pinning digests?
(You must update them actively, or you miss security fixes.)

## 5. `docker stop` takes 10 seconds and the container exits with 137. Why?

**A good answer:** `docker stop` sends `SIGTERM`, waits 10 seconds, then sends `SIGKILL` (128 + 9 = 137). The main
process ignored `SIGTERM`. Common reasons: the application does not handle the signal, or it runs as PID 1, which the
kernel does not give default signal handlers, or a shell wrapper is PID 1 and does not forward the signal. Fixes:
handle `SIGTERM` in the application, use `exec` in entrypoint scripts, or run a small init with `--init`.

**Common wrong answer:** "The container crashed." It was killed by Docker after the grace period.

**Follow-ups:** Why does graceful shutdown matter? (In-flight requests and transactions are lost, and every deployment
waits for the timeout.) Topic `01-containers` level `03` covers PID 1 in depth.

## 6. A container keeps dying with exit code 137. What do you check?

**A good answer:** 137 means `SIGKILL`. Check `docker inspect --format '{{.State.OOMKilled}}'`: if `true`, the memory
limit was hit. Then measure real usage with `docker stats` under load and decide whether the limit is too low or the
application leaks memory. If `OOMKilled` is `false`, something else sent `SIGKILL`: a `docker stop` timeout,
`docker kill`, or the host's own out-of-memory killer.

**Common wrong answer:** "Remove the memory limit." Then one leaking container can take the whole host down with it.

**Follow-ups:** What happens when a container exceeds its CPU limit? (It is throttled, not killed: CPU is compressible,
memory is not.) How does this map to Kubernetes? (Requests and limits, and the `OOMKilled` reason on a pod.)

## 7. How do you pass configuration and secrets to a container?

**A good answer:** configuration goes in at runtime, not into the image, so one image is promoted unchanged across
environments (Twelve-Factor). Environment variables and env files are fine for configuration. For secrets they are
weak: `docker inspect` and every process in the container can read them, and they leak into logs and crash reports.
Use file-based secrets (Compose or Kubernetes secrets) or a secret manager, and never bake secrets into an image or
commit `.env` files; commit an `.env.example` instead.

**Common wrong answer:** "Put them in the Dockerfile with `ENV`." Anyone who can pull the image can read them, forever.

**Follow-ups:** A secret was committed to Git. What now? (Rotate it first; cleaning history comes after.)

## 8. Which restart policy would you use, and is it enough for production?

**A good answer:** `unless-stopped` for long-running services on a single host, `on-failure:N` for jobs that should retry
a few times, none for one-off commands. It is not enough for production: a restart policy only reacts to the process
exiting, not to a process that hangs, and it cannot move work to another machine. Health checks detect hangs, and an
orchestrator such as Kubernetes reschedules across nodes.

**Common wrong answer:** "`always` everywhere." It also restarts containers you stopped on purpose after a daemon restart,
and it can hide a crash loop.

**Follow-ups:** How would you notice a crash loop? (Restart count in `docker inspect`, alerts on restarts.)

## 9. What happens to data written inside a container?

**A good answer:** it goes to the container's writable layer. It survives `stop` and `start`, but is deleted with the
container, cannot be shared with other containers easily, and writing there is slower than a volume. Data that
matters belongs in a volume. Some images, such as `postgres`, declare an anonymous volume for their data, which is
why removed containers can leave volumes behind.

**Common wrong answer:** "Data is lost when the container stops." It is lost when the container is **removed**.

**Follow-ups:** Volume or bind mount? (Covered in `03-networking-and-storage`.)

## 10. Are containers a security boundary?

**A good answer:** partly. Namespaces and cgroups isolate processes well enough for most applications from the same
owner, but containers share the kernel, and a container running as root shares user ID 0 with the host unless
user namespaces are used. Defense in depth: trusted and pinned images, non-root users, minimal images, resource
limits, no secrets in images, dropping capabilities, and rootless Docker. For untrusted multi-tenant code, add a
stronger boundary such as a VM or a sandboxed runtime. Also remember that access to the Docker daemon (the `docker`
group) is equivalent to root on the host.

**Common wrong answer:** "Yes, containers are isolated like VMs."

**Follow-ups:** How do you run a container as non-root? (`USER` in the Dockerfile, covered in `02-images`.) What does
`--privileged` do? (Removes most isolation. Avoid it.)

## 11. What is a zombie process, and why do containers get them?

**A good answer:** a zombie is a process that has exited but whose parent has not yet collected its exit status with
`wait`. Orphaned processes are adopted by PID 1, which must reap them. In a container, PID 1 is usually the
application, which was not written to reap adopted children, so zombies from short-lived subprocesses (health checks,
shell-outs, child workers) accumulate. They use no CPU or memory but fill the process table and count against
`--pids-limit`. Fix: run a minimal init as PID 1 (`--init`, `tini` in the image, `init: true` in Compose) that reaps
them and forwards signals.

**Common wrong answer:** "A zombie is a process that hangs and uses CPU." That is a stuck process, not a zombie;
`kill` does nothing to a zombie because it has already exited.

**Follow-ups:** Why not just run `systemd` in the container? (Heavy, needs privileges, and goes against one main process
per container.) How do you see zombies? (`ps -o pid,ppid,stat,comm` shows state `Z`.)

## 12. A Docker host ran out of disk, and `/var/lib/docker` is huge. What happened?

**A good answer:** check what grew with `docker system df`, then the usual suspects: container logs (the default
`json-file` driver has no rotation), unused images and build cache, stopped containers, and anonymous volumes. For logs:
find the large `*-json.log` files, set rotation (`max-size`, `max-file`) or switch to the `local` driver in
`daemon.json`, and recreate the containers, because the setting applies only to new ones. Long term: ship logs off the
host, monitor disk usage, and schedule pruning with filters.

**Common wrong answer:** "Delete the log file." The Engine keeps the file open; deleting it may not free space until the
container restarts, and truncating it under a running Engine can corrupt `docker logs`. Fix the configuration and
recreate.

**Follow-ups:** How do logs work in Kubernetes? (The kubelet rotates container logs, and a node agent ships them.)
Why do 12-factor apps log to standard output? (The platform, not the app, decides where logs go.)

## 13. `docker ps` says `Up`, but users get errors. How do you detect and handle that?

**A good answer:** `Up` only means the process is alive. Add a health check that exercises what users depend on (an
HTTP endpoint), cheap and limited to the container itself. Then something must **act** on it: the Docker Engine alone
does not restart unhealthy containers. Compose uses health for startup order, Swarm replaces unhealthy tasks,
Kubernetes uses its own liveness and readiness probes, and on a single host you need monitoring or an external watcher.
Distinguish "not ready yet" (do not send traffic) from "broken" (restart).

**Common wrong answer:** "Add `--restart always`." Restart policies only react to the process exiting.

**Follow-ups:** What is the risk of a health check that also checks the database? (Cascading failures: every service
turns unhealthy when one dependency fails.) Liveness versus readiness? (Covered in `lele-kubernetes`.)

## Further reading

- [Docker security](https://docs.docker.com/engine/security/), Docker Docs.
- [The Twelve-Factor App](https://12factor.net/).
