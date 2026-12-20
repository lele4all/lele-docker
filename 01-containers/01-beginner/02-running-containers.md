# Running containers

`docker run` is the command you will use most. This lesson takes it apart: what each part means, and the options
you need every day.

## Learning objectives

- Read and write a `docker run` command: options, image, and command.
- Run a container in the foreground, in the background (`-d`), and interactively (`-it`).
- Name a container, remove it automatically, and publish a port to reach it from your browser.

## Explanation

```text
docker run [OPTIONS] IMAGE [COMMAND] [ARG...]
```

- **Options** configure the container: name, ports, environment, limits.
- **Image** is the template to start from, such as `nginx:1.30-alpine`.
- **Command** is optional. It replaces the image's default command.

`docker run` is a shortcut: it pulls the image if it is missing, **creates** a container, and **starts** it.

| Option | Meaning |
| --- | --- |
| `--rm` | Remove the container when it stops. Use it for one-off commands |
| `-d`, `--detach` | Run in the background and print the container ID |
| `--name <name>` | Give the container a name. Without it Docker picks a random one, such as `adoring_booth` |
| `-i`, `-t` (`-it`) | Keep input open and attach a terminal: needed for an interactive shell |
| `-p <host>:<container>` | Publish a container port on a host port |

A container runs as long as its main process runs. When the command finishes, the container stops.
A web server never finishes on its own, so it keeps the container running; `echo` finishes at once.

## Example

### One-off command in the foreground

```bash
docker run --rm alpine:3.25 echo hi there
```

```text
hi there
```

### Interactive shell

```bash
docker run -it --rm alpine:3.25 sh
```

You get a prompt **inside** the container:

```text
/ # cat /etc/alpine-release
3.25.1
/ # exit
```

`exit` ends the shell, which is the main process, so the container stops and `--rm` removes it.

### A web server in the background

```bash
docker run -d --name web -p 8080:80 nginx:1.30-alpine
```

```text
300b6a3235e579525eadedf05bd44a17f0657a4c5cadbeb0c1f10d06055bb4e2
```

The long value is the container ID. nginx listens on port 80 inside the container; `-p 8080:80` makes it reachable
on port 8080 of your machine. Open <http://localhost:8080> in your browser, or:

```bash
curl -I http://localhost:8080
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.9
```

Ports and networks are covered in depth in `03-networking-and-storage`.

### Names must be unique

```bash
docker run -d --name web nginx:1.30-alpine
```

```text
docker: Error response from daemon: Conflict. The container name "/web" is already in use by container "300b6a3235e5...".
You have to remove (or rename) that container to be able to reuse that name.
```

Remove the first one before you continue:

```bash
docker rm -f web
```

> **Security from day one:** only run images you trust. An image is software from someone else, running on your
> machine. Prefer [Docker Official Images](https://docs.docker.com/trusted-content/official-images/) such as
> `alpine` and `nginx`, and pin a version tag as these examples do.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--running-containers).

## Further reading

- [`docker container run` reference](https://docs.docker.com/reference/cli/docker/container/run/).
