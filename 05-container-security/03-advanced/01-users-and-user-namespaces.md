# Users and user namespaces

Most images start their process as `root`. This lesson shows what that root can do to the host, and three ways to
take that power away: run as another user, remap root with a user namespace, or run the whole Engine without root.

## Learning objectives

- Explain why user IDs inside a container are the same numbers on the host.
- Run a container as a non-root user with `--user`, and fix file ownership on bind mounts.
- Explain why access to the Docker daemon is equivalent to root on the host.
- Enable user namespace remapping, and compare it with rootless mode.

## Explanation

### Root in a container is user ID 0 on the host

Linux identifies users by number. A container has its own `/etc/passwd`, so names can differ, but the **numbers are
the host's numbers**. Without extra configuration, root in a container is user ID `0` on the host, and nginx's
`nginx` user (`101`) is whatever user `101` is on your machine.

What stops container root from taking over the host is the rest of the isolation: namespaces hide the host's files and
processes, capabilities ([next lesson](02-linux-capabilities.md)) and seccomp remove the most dangerous powers. The
moment you share something with the host, such as a bind mount or a device, root inside acts as root on it.

### Three ways to reduce root

| Approach | What changes | Who configures it |
| --- | --- | --- |
| `--user` (or `USER` in the image) | The process runs as a non-root user ID | Whoever runs or builds the container |
| User namespace remapping (`userns-remap`) | Container user IDs map to unprivileged host user IDs; root inside is a nobody outside | Host administrator, for the whole Engine |
| Rootless mode | The Docker daemon itself runs as a normal user, and so do all its containers | Host administrator, per user |

They combine: a non-root user inside a remapped or rootless Engine is the strongest of the three.

```mermaid
flowchart LR
    subgraph default["Default"]
        c1["root in container<br/>UID 0"] --> h1["UID 0 on host"]
    end
    subgraph remap["userns-remap"]
        c2["root in container<br/>UID 0"] --> h2["UID 100000 on host<br/>(unprivileged)"]
    end
```

### The `docker` group is root

Every `docker` command is executed by the Docker daemon, which runs as root. Anyone who can talk to the daemon
(members of the `docker` group, or a container with `/var/run/docker.sock` mounted) can start a container that mounts
the host's `/` and read or change any file. Treat access to the socket like `sudo` without a password, and never mount
the socket into a container you do not fully trust.

### Rootless mode

In [rootless mode](https://docs.docker.com/engine/security/rootless/) the daemon and containers run inside a user
namespace owned by a normal user. A container escape lands as that user, not as root. The trade-offs: some features
are limited (for example, binding ports below 1024 and some network and storage drivers need extra setup), and every
user has their own Engine, images, and containers. It is a good default for development machines and CI runners that
build untrusted code. This lesson does not install it; follow the official guide if you want to try it.

## Example

### What root in a container can do through a bind mount

Run these as your normal user, in a new folder:

```bash
mkdir -p ~/lele-security && cd ~/lele-security
docker run --rm -v "$PWD:/data" alpine:3.25 touch /data/by-default
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/data" alpine:3.25 touch /data/with-user
ls -l
echo edit >> by-default
```

```text
total 0
-rw-r--r-- 1 root   root   0 Dec 20 04:14 by-default
-rw-r--r-- 1 ubuntu ubuntu 0 Dec 20 04:14 with-user
-bash: by-default: Permission denied
```

The first container wrote a file owned by the host's root, which your own user cannot edit. With
`--user "$(id -u):$(id -g)"` the container runs with your user and group IDs, so the file is yours. This is the
everyday fix for "root-owned files" in development containers.

Clean up with a container, because only root can remove what root wrote:

```bash
docker run --rm -v "$PWD:/data" alpine:3.25 rm /data/by-default
```

### User IDs are shared with the host

nginx starts its master process as root and its workers as the `nginx` user. `docker top` runs `ps` on the host:

```bash
docker run -d --name web nginx:1.30-alpine
sleep 1
docker top web -o uid,pid,comm
docker exec web id nginx
docker rm -f web
```

```text
UID                 PID                 COMMAND
0                   7497                nginx
101                 7526                nginx
101                 7527                nginx
uid=101(nginx) gid=101(nginx) groups=101(nginx),101(nginx)
```

The host sees the same numbers, `0` and `101`. If your host has a user with ID `101`, the workers run as that user
there too.

### Access to Docker equals root

As a normal user, without `sudo`:

```bash
head -1 /etc/shadow
docker run --rm -v /:/host alpine:3.25 head -1 /host/etc/shadow
```

```text
head: cannot open '/etc/shadow' for reading: Permission denied
root:*:20777:0:99999:7:::
```

`/etc/shadow` holds password hashes. Your user cannot read it, but your user can ask the daemon to.

### Remap root with a user namespace

> **Warning:** this changes the Engine configuration and hides your existing images and containers until you undo it.
> Run it on a learning machine. If `/etc/docker/daemon.json` already exists, add the key to it instead of replacing it.

```bash
echo '{ "userns-remap": "default" }' | sudo tee /etc/docker/daemon.json
sudo systemctl restart docker
docker info --format '{{json .SecurityOptions}}'
grep dockremap /etc/subuid
```

```text
["name=seccomp,profile=builtin","name=userns"]
dockremap:100000:65536
```

With `default`, Docker creates a `dockremap` user and maps container IDs `0`–`65535` to host IDs `100000`–`165535`.
Images are stored per mapping, so pull again and repeat the attacks:

```bash
docker pull alpine:3.25
docker run --rm alpine:3.25 id
docker run -d --name sleeper alpine:3.25 sleep 300
ps -o uid,pid,comm -C sleep
docker run --rm -v /:/host alpine:3.25 head -1 /host/etc/shadow
docker rm -f sleeper
```

```text
uid=0(root) gid=0(root) groups=0(root),0(root),1(bin),2(daemon),3(sys),4(adm),6(disk),10(wheel),11(floppy),20(dialout),26(tape),27(video)
  UID   PID COMMAND
100000 5320 sleep
head: /host/etc/shadow: Permission denied
```

Inside, the process still believes it is root. On the host it is user `100000`, which owns nothing, so the host's
files are protected even through a bind mount. A single container can opt out with `--userns host`, so review that
flag like `--privileged`.

Undo the change:

```bash
sudo rm /etc/docker/daemon.json
sudo systemctl restart docker
```

User namespace remapping is off by default because it has costs: bind-mounted files need matching ownership, some
options (`--pid host`, `--network host`) need `--userns host`, and existing images must be pulled again.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--users-and-user-namespaces).

## Further reading

- [Isolate containers with a user namespace](https://docs.docker.com/engine/security/userns-remap/), Docker Docs.
- [Rootless mode](https://docs.docker.com/engine/security/rootless/), Docker Docs.
- [Docker Engine security](https://docs.docker.com/engine/security/), including the Docker daemon attack surface.
