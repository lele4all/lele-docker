# Interview preparation — Networking and storage

Ten questions interviewers ask about container networking and storage, from junior to senior roles. For each one: the
reasoning a good answer shows, a common wrong answer, and the follow-up you are likely to get.

Try to answer out loud before you read. Interviewers care more about **why** than about command flags.

| # | Question | Level |
| --- | --- | --- |
| 1 | [`EXPOSE` versus `-p`](#1-what-is-the-difference-between-expose-and--p) | 01 |
| 2 | [Published, but connection reset](#2-a-port-is-published-but-curl-says-connection-reset-by-peer-why) | 01 |
| 3 | [Volumes versus bind mounts](#3-volumes-versus-bind-mounts-when-do-you-use-each) | 01 |
| 4 | [What deletes a volume](#4-when-is-the-data-in-a-volume-deleted) | 01 |
| 5 | [Files owned by `root`](#5-a-container-writes-files-into-a-bind-mount-and-you-cannot-edit-them-why) | 01 |
| 6 | [Default bridge versus user-defined](#6-why-use-a-user-defined-network-instead-of-the-default-bridge) | 02 |
| 7 | [How containers find each other](#7-how-does-one-container-find-another-and-does-it-need--p) | 02 |
| 8 | [`localhost` in a container](#8-the-application-in-a-container-cannot-reach-localhost5432-why) | 02 |
| 9 | [Backing up a containerized database](#9-how-do-you-back-up-a-database-that-runs-in-a-container) | 02 |
| 10 | [Publishing a database port](#10-what-is-wrong-with-publishing-a-database-on--p-54325432) | 02 |

## 1. What is the difference between `EXPOSE` and `-p`?

**A good answer:** `EXPOSE` in a Dockerfile is metadata: it documents which port the application listens on, and it
is what `-P` publishes. It opens nothing. `-p host:container` publishes a port: Docker forwards traffic from the host
port to the container port. Containers on the same network reach each other on the container port whether or not it
is exposed or published.

**Common wrong answer:** "`EXPOSE` makes the port reachable." Run an image that exposes 80 without `-p` and nothing
on the host answers.

**Follow-ups:** What does `-p 8080:80` bind to? (Every host interface, `0.0.0.0`.) How do you restrict it?
(`-p 127.0.0.1:8080:80`.)

## 2. A port is published, but `curl` says "connection reset by peer". Why?

**A good answer:** the host side works, because the connection starts; the problem is inside the container. Either the
container port in `-p` is wrong (the application listens on another port), or the application listens only on its
own `127.0.0.1`, which traffic from outside the container cannot reach. Check with `docker port`, the application's
logs, and `docker exec <name> netstat -tln` or the application's configuration. Fix it by listening on `0.0.0.0`
inside the container.

**Common wrong answer:** "The firewall is blocking it." A firewall usually drops packets (a timeout) or refuses them;
a reset after connecting points at the container.

**Follow-ups:** And "connection refused"? (Usually nothing published on that host port.) Why do many frameworks listen
on `127.0.0.1` by default? (Safe defaults for development on a laptop; in a container they must be changed.)

## 3. Volumes versus bind mounts: when do you use each?

**A good answer:** a **volume** is managed by Docker, pre-filled from the image when empty, portable, and fast on every
platform: use it for data the application owns, such as a database. A **bind mount** maps a path you choose: use it
when **you** need the files, such as source code during development, a configuration file (read-only), or reports
a container writes for you. Bind mounts depend on the host's folder layout, so they do not belong in production
images or most production deployments.

**Common wrong answer:** "They are the same thing with different syntax." They differ in who manages them, pre-filling,
portability, and performance on Docker Desktop.

**Follow-ups:** What is a `tmpfs` mount? (Memory-only storage for temporary or sensitive files; level `03`.) How do
volumes work across several hosts? (Volume drivers, or the orchestrator's storage, such as Kubernetes persistent
volumes in `lele-kubernetes`.)

## 4. When is the data in a volume deleted?

**A good answer:** a named volume is deleted only when someone removes it on purpose: `docker volume rm`, or
`docker volume prune -a`. `docker rm -v` and `--rm` delete only **anonymous** volumes. Removing, replacing, or
upgrading the container keeps the named volume, which is the whole point. Docker refuses to remove a volume that a
container, even a stopped one, still uses.

**Common wrong answer:** "When the container is removed." That is the writable layer, not a volume.

**Follow-ups:** Is a volume a backup? (No: it lives on the same disk; see question 9.) Why does `postgres` create a
volume even when you mount nothing? (Its image declares `VOLUME`, which creates an anonymous volume.)

## 5. A container writes files into a bind mount, and you cannot edit them. Why?

**A good answer:** the process in the container runs as `root` (user ID 0) unless told otherwise. A bind mount shares
the host's file system, and user IDs mean the same thing on both sides, so the files belong to `root` on the host.
Run the container with `--user "$(id -u):$(id -g)"`, or build the image with a non-root user whose ID matches.
Docker Desktop on macOS maps ownership to your user, which hides the problem until the code runs on Linux.

**Common wrong answer:** "Run `chmod 777`." It hides the symptom and gives everyone write access.

**Follow-ups:** Why should images not run as `root` anyway? (A process that escapes the container would be `root` on
the host, unless user namespaces remap it; `02-images` and `05-container-security`.)

## 6. Why use a user-defined network instead of the default bridge?

**A good answer:** on a user-defined bridge, containers resolve each other **by name** through Docker's embedded DNS;
on the default bridge they only have IP addresses, which change when containers are recreated. User-defined networks
also **isolate**: only containers you attach can talk to each other, and you can connect and disconnect containers
while they run. Docker's documentation treats the default bridge as legacy. Compose creates a user-defined network
for every project.

**Common wrong answer:** "Use `--link`." It is a legacy feature that user-defined networks replaced.

**Follow-ups:** When would you use `--network host`? (Rarely: maximum network performance or many ports on Linux, at
the cost of isolation.) What about containers on several hosts? (Overlay networks or an orchestrator.)

## 7. How does one container find another, and does it need `-p`?

**A good answer:** on a user-defined network, each container's resolver points at Docker's embedded DNS server,
`127.0.0.11`, which answers with the IP address for a container name or network alias. The client then connects
directly on the **container** port. No `-p` is needed: publishing is only for traffic from outside Docker. Several
containers can share an alias, and DNS returns all their addresses in a random order.

**Common wrong answer:** "Through the published port on the host." That works by accident in some setups, but it
sends internal traffic out through the host and forces you to publish ports you should not.

**Follow-ups:** Is DNS round-robin load balancing? (A basic form: no health checks, and clients may cache answers.
Real load balancers or Kubernetes Services do more.)

## 8. The application in a container cannot reach `localhost:5432`. Why?

**A good answer:** each container has its own network namespace, so `localhost` is the container itself. The database
runs in another container or on the host. Use the database container's name on a shared network, or, for a service
on the host, `host.docker.internal` (built into Docker Desktop; on Linux add
`--add-host host.docker.internal:host-gateway`). This is why the database host must be configuration, not code.

**Common wrong answer:** "Use `--network host`." It works on Linux but removes network isolation, and it behaves
differently on Docker Desktop.

**Follow-ups:** How do you pass the database host? (An environment variable, as in `01-containers`.) What happens to
`localhost` in a Kubernetes pod? (Containers in one pod share it; `lele-kubernetes`.)

## 9. How do you back up a database that runs in a container?

**A good answer:** with the database's own tool, such as `pg_dump`, run through `docker exec` or from a client
container, because it produces a consistent snapshot while the database runs and can be restored into newer
versions. A file-level copy of the volume (a temporary container running `tar`) is also possible, but only with the
database stopped, and it restores only into the same version. Either way, store backups away from the host, encrypt
them, and **test restores** regularly into a fresh container: an untested backup is not a backup.

**Common wrong answer:** "The data is in a volume, so it is safe." A volume survives container removal, not disk
failure, deletion, or corruption.

**Follow-ups:** What about large databases? (Physical backups with point-in-time recovery, such as `pg_basebackup` and
write-ahead log archiving, or managed database services.) How do you know a backup works? (Automated restore tests
with a row-count or checksum check.)

## 10. What is wrong with publishing a database on `-p 5432:5432`?

**A good answer:** it binds to every interface, so anyone who can reach the host can try to log in, and on Linux
Docker's own firewall rules can bypass host firewalls such as `ufw`. Other containers do not need the port published
at all: they connect over a private network by name. If you need the database from your own tools, publish it on
`127.0.0.1` only. In production, databases sit on private networks with no published ports, behind authentication
and network policies.

**Common wrong answer:** "It is fine because the database has a password." Exposed databases are scanned and attacked
constantly; weak or default passwords and unpatched versions are found fast.

**Follow-ups:** How would you check what a host exposes? (`docker ps` ports column, `ss -tln`, and a scan from another
machine.) How does Docker publish ports on Linux? (NAT rules in the host firewall; see
[Packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/).)

## Further reading

- [Networking overview](https://docs.docker.com/engine/network/), Docker Docs.
- [Storage overview](https://docs.docker.com/engine/storage/), Docker Docs.
- [OWASP Docker Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html).
