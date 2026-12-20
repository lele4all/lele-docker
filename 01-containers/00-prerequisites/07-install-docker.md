# Install Docker

Install Docker on your machine and confirm that it runs a container. After this lesson you are ready for
[01 — Beginner](../01-beginner/README.md).

## Learning objectives

- Choose the right Docker setup for your operating system.
- Install it from the official instructions.
- Verify the installation by running a container.

**Self-check:** if `docker run --rm alpine:3.25 echo "Hello from a container"` already prints the greeting,
you are done with this level.

## Explanation

Docker has two parts:

- The **Docker Engine** (the daemon, `dockerd`) builds images and runs containers. It needs a Linux kernel.
- The **Docker CLI** (`docker`) is the command you type. It sends requests to the Engine.

**Docker Desktop** packages the Engine, the CLI, Docker Compose, and a graphical interface. On Windows and macOS it runs
the Engine inside a small Linux virtual machine for you.

Choose your setup ([ADR-0003](../../docs/adr/0003-supported-learner-environments.md) explains why these):

| Platform | Recommended setup | Cost |
| --- | --- | --- |
| Linux | Docker Engine | Free |
| Windows | Docker Engine inside WSL2, or Docker Desktop with the WSL2 backend | Engine: free. Desktop: see below |
| macOS | Docker Desktop | See below |

> **Docker Desktop license:** free for personal use, education, non-commercial open source, and small businesses.
> Larger companies need a paid subscription; read the [license terms](https://docs.docker.com/subscription/desktop-license/)
> before you install it on a work computer. Docker Engine on Linux or WSL2 is free for everyone.

## Example

Follow the section for your platform, then [verify the installation](#verify-the-installation).

### Linux

1. Install Docker Engine from Docker's own package repository, following the official guide for your distribution,
   for example [Install Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/). Use the
   *apt repository* method. Distribution packages such as `docker.io` are often older.
2. Optional: run `docker` without `sudo` by following
   [Linux post-installation steps](https://docs.docker.com/engine/install/linux-postinstall/).

> **Security:** members of the `docker` group can control the Docker Engine, which runs as root. Being in the group is
> equivalent to having root access on that machine. It is fine on your own laptop; think twice on a shared server.
> Rootless mode is covered in `05-container-security`.

### Windows

1. Install WSL2 with Ubuntu. In PowerShell **as Administrator** run `wsl --install`, restart, and create your Linux user
   when Ubuntu opens. Details: [Install WSL](https://learn.microsoft.com/windows/wsl/install).
2. Choose one:
   - **Docker Engine inside WSL2 (free for everyone):** open Ubuntu and follow the [Linux](#linux) steps.
   - **Docker Desktop:** follow [Install Docker Desktop on Windows](https://docs.docker.com/desktop/setup/install/windows-install/)
     and keep the WSL2 backend enabled.
3. Run every LeLe command in the Ubuntu terminal, and keep your project files inside the Linux file system
   (`~/...`), not under `/mnt/c/`. File access across the two systems is much slower.

### macOS

Follow [Install Docker Desktop on Mac](https://docs.docker.com/desktop/setup/install/mac-install/). Pick the download for
your chip: Apple silicon or Intel. Start Docker Desktop once and wait until it reports that the Engine is running.

### Verify the installation

```bash
docker version
docker compose version
```

Both commands must answer without errors. `docker version` shows a **Client** and a **Server** section; if the
Server part fails with `Cannot connect to the Docker daemon`, the Engine is not running (start Docker Desktop, or run
`sudo systemctl start docker` on Linux).

LeLe examples are written for Docker Engine 29 and Docker Compose v5:

```text
Docker Compose version v5.7.1
```

Now run your first container:

```bash
docker run --rm alpine:3.25 echo "Hello from a container"
```

```text
Unable to find image 'alpine:3.25' locally
3.25: Pulling from library/alpine
...
Status: Downloaded newer image for alpine:3.25
Hello from a container
```

Docker downloaded the `alpine:3.25` image, started a container from it, ran `echo` inside, printed the result, and
removed the container (`--rm`). The next lesson explains each of these steps.

## Exercise

Do [exercise 7](exercises/README.md#exercise-7--install-docker).

## Further reading

- [Docker Engine install overview](https://docs.docker.com/engine/install/).
- [Docker Desktop overview](https://docs.docker.com/desktop/).
