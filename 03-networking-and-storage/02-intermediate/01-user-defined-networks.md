# User-defined networks

So far every container joined Docker's **default bridge** network. It works for one container, but containers on it
cannot find each other by name, and every container can talk to every other one. A **user-defined network** fixes
both: name resolution and isolation.

## Learning objectives

- List Docker's networks and explain what the default `bridge`, `host`, and `none` networks are for.
- Create a user-defined bridge network and run containers on it.
- Connect and disconnect a running container, and show that separate networks isolate containers.

## Explanation

Docker creates three networks when it starts:

| Network | Driver | What a container gets |
| --- | --- | --- |
| `bridge` | `bridge` | A private IP address on the default bridge, outbound internet access, no name resolution between containers |
| `host` | `host` | No network isolation: the container uses the host's network directly (Linux only; `-p` is ignored) |
| `none` | `null` | Only a loopback interface: no network at all |

A **bridge** is a virtual switch on the host. Each container connected to it gets a virtual network interface and an
IP address in the bridge's subnet. Containers on the **same** bridge can reach each other; containers on **different**
bridges cannot.

```mermaid
flowchart LR
    subgraph host["Docker host"]
        subgraph shopnet["shop-net (user-defined bridge)"]
            api["api"]
            tools["tools"]
        end
        subgraph othernet["other-net (user-defined bridge)"]
            other["other"]
        end
    end
    tools -- "http://api works" --> api
    other -. "no route, no name" .-> api
```

| Command | Effect |
| --- | --- |
| `docker network create <name>` | Create a user-defined bridge network |
| `docker run --network <name> ...` | Start a container on that network instead of the default bridge |
| `docker network connect <network> <container>` | Add a running container to another network |
| `docker network disconnect <network> <container>` | Remove it from that network |
| `docker network inspect <name>` | Show the subnet, the connected containers, and their addresses |
| `docker network rm <name>` | Remove a network. Refused while containers use it |

A user-defined bridge gives you, compared with the default bridge:

- **Name resolution:** containers find each other by container name (next lesson).
- **Isolation:** only the containers you attach can talk to each other.
- **Live changes:** you can connect and disconnect containers without restarting them.

Docker's documentation calls user-defined bridges "superior to the default bridge" and does not recommend the
default bridge for production.
Compose creates one for every project automatically (`04-docker-compose`).

## Example

### The default bridge: addresses, but no names

```bash
docker network ls
docker run -d --name api nginx:1.30-alpine
docker run --rm alpine:3.25 wget -qO- -T 3 http://api
```

```text
NETWORK ID     NAME      DRIVER    SCOPE
97e1c64bc3bc   bridge    bridge    local
10cf89a4ac6f   host      host      local
900c8292039b   none      null      local
c3f590bb60e3...
wget: bad address 'api'
```

The name does not resolve. The IP address works, but it changes every time the container is recreated:

```bash
docker inspect --format '{{.NetworkSettings.Networks.bridge.IPAddress}}' api
docker run --rm alpine:3.25 wget -qO- -T 3 http://172.17.0.2 | grep title
docker rm -f api
```

```text
172.17.0.2
<title>Welcome to nginx!</title>
```

Your address may differ; use the one `docker inspect` printed.

### A user-defined network

```bash
docker network create shop-net
docker run -d --name api --network shop-net nginx:1.30-alpine
docker run --rm --network shop-net alpine:3.25 wget -qO- -T 3 http://api | grep title
```

```text
180921ac8505d8469d84a87df14ef44cbaf3a04430ce0639aff87d78250c1860
346bc84e51cf...
<title>Welcome to nginx!</title>
```

### Isolation, then a deliberate connection

Start a `tools` container on a second network. It cannot see `api`:

```bash
docker network create other-net
docker run -d --name tools --network other-net alpine:3.25 sleep 600
docker exec tools wget -qO- -T 3 http://api
```

```text
wget: bad address 'api'
```

Connect it to `shop-net` as well, without a restart. It now has one address on each network:

```bash
docker network connect shop-net tools
docker exec tools wget -qO- -T 3 http://api | grep title
docker inspect --format '{{range $name, $net := .NetworkSettings.Networks}}{{$name}} {{$net.IPAddress}}{{"\n"}}{{end}}' tools
```

```text
<title>Welcome to nginx!</title>
other-net 172.19.0.2
shop-net 172.18.0.3
```

Disconnect it again, and look at the network from Docker's side:

```bash
docker network disconnect shop-net tools
docker exec tools wget -qO- -T 3 http://api
docker network inspect --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{"\n"}}{{end}}' shop-net
```

```text
wget: bad address 'api'
api 172.18.0.2/16
```

Clean up. A network can only be removed when no container uses it:

```bash
docker rm -f api tools
docker network rm shop-net other-net
```

> **Security from day one:** put each group of containers that must talk to each other on its own network, and
> nothing else. A container that only a web API needs, such as its database, should share a network with that API and
> publish no ports at all.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--user-defined-networks).

## Further reading

- [Networking overview](https://docs.docker.com/engine/network/), Docker Docs.
- [Bridge network driver](https://docs.docker.com/engine/network/drivers/bridge/), Docker Docs.
- [`docker network create` reference](https://docs.docker.com/reference/cli/docker/network/create/).
