# Publishing ports

A container has its own network stack, so a server inside it is not reachable from your machine by default. This
lesson shows how to **publish** a port, how to choose who can reach it, and how to debug the two most common mistakes.

## Learning objectives

- Publish a container port on a host port with `-p`, and read the result with `docker port`.
- Restrict a published port to your own machine with `127.0.0.1`.
- Explain the difference between `EXPOSE` and publishing, and debug a port that does not answer.

## Explanation

Each container gets its own network namespace: its own interfaces, its own IP address, and its own `localhost`.
nginx listening on port 80 inside a container listens on the **container's** port 80, not on yours.

Publishing tells Docker to forward traffic from a port on your machine (the host) to a port in the container:

```text
-p [HOST_IP:]HOST_PORT:CONTAINER_PORT[/PROTOCOL]
```

| Option | Meaning |
| --- | --- |
| `-p 8080:80` | Host port 8080, on **every** network interface of the host, to container port 80 |
| `-p 127.0.0.1:8080:80` | Host port 8080, **only** on the loopback interface: only your machine can connect |
| `-p 80` | Container port 80 to a random free host port |
| `-P` | Every port the image declares with `EXPOSE` to random host ports |
| `-p 5353:53/udp` | UDP instead of TCP (the default) |

The **order** matters: the host port comes first, the container port second. The container port is fixed by the
application inside; the host port is your choice.

### `EXPOSE` does not publish

An image can declare `EXPOSE 80` in its Dockerfile. That is documentation: it tells you which port the application
uses, and it is what `-P` publishes. On its own, `EXPOSE` opens nothing on your machine.

```mermaid
flowchart LR
    browser["Browser on the host"] -- "localhost:8080" --> hostport["Host port 8080"]
    hostport -- "forwarded by Docker" --> cport["Container port 80"]
    cport --> nginx["nginx in the container"]
```

## Example

### Publish and check

```bash
docker run -d --name web -p 8080:80 nginx:1.30-alpine
docker port web
```

```text
80/tcp -> 0.0.0.0:8080
```

`0.0.0.0` means every interface: anyone who can reach your machine on port 8080 reaches nginx. On a host with IPv6
you also see a line with `[::]:8080`.

```bash
curl -I http://localhost:8080
docker rm -f web
```

```text
HTTP/1.1 200 OK
Server: nginx/1.30.9
```

### Only for your machine

```bash
docker run -d --name web -p 127.0.0.1:8080:80 nginx:1.30-alpine
docker port web
docker rm -f web
```

```text
80/tcp -> 127.0.0.1:8080
```

Use this form for anything you run for yourself, such as a development database.

### A random host port

```bash
docker run -d --name web -P nginx:1.30-alpine
docker port web
docker inspect --format '{{json .Config.ExposedPorts}}' web
docker rm -f web
```

```text
80/tcp -> 0.0.0.0:32769
{"80/tcp":{}}
```

Your port number will differ. Random ports avoid conflicts when you run many copies, for example in tests.

### Not published: nothing answers

```bash
docker run -d --name web nginx:1.30-alpine
docker ps --format '{{.Names}}  {{.Ports}}'
curl http://localhost:80
docker rm -f web
```

```text
web  80/tcp
curl: (7) Failed to connect to localhost port 80 after 0 ms: Couldn't connect to server
```

`80/tcp` without an arrow means "the image exposes port 80", not "port 80 is published".

### Wrong container port: the connection is reset

```bash
docker run -d --name web -p 8080:8080 nginx:1.30-alpine
curl http://localhost:8080
docker rm -f web
```

```text
curl: (56) Recv failure: Connection reset by peer
```

The host port is open, so the connection starts, but nothing listens on port 8080 **inside** the container, so it is
reset. The same error appears when the application inside listens only on its own `127.0.0.1` instead of `0.0.0.0`.
As a rule of thumb, "connection refused" usually points at the host side (nothing published), and "connection reset"
at the container side (wrong port, or the application listens on the wrong address).

> **Security from day one:** publish only what must be reachable, and bind to `127.0.0.1` unless other machines need
> the port. On Linux, Docker writes its own firewall rules for published ports, so a port published on `0.0.0.0` can be
> reachable from your network even when a host firewall such as `ufw` seems to block it. See
> [Packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/).

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--publishing-ports).

## Further reading

- [Port publishing and mapping](https://docs.docker.com/engine/network/port-publishing/), Docker Docs.
- [`docker container port` reference](https://docs.docker.com/reference/cli/docker/container/port/).
