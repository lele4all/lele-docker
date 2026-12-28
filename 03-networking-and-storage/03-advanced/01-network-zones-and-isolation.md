# Network zones and isolation

In [user-defined networks](../02-intermediate/01-user-defined-networks.md) you separated containers that have nothing to do
with each other. This lesson separates the parts of **one** application, so that breaking into the web server does not open
the database, and a compromised database has no direct way to send its data out.

## Learning objectives

- Split an application into zones, with only the needed containers in each.
- Remove outbound access with `--internal`, and explain what stays reachable.
- Choose subnets that do not collide with your office network or VPN.

## Explanation

Every normal bridge network gives its containers a **default route**, so they can open connections to anywhere. Most
databases never need that. An attacker does: to download tools, and to send data out.

`docker network create --internal` creates a network with no default route. A container that needs both sides joins both
networks:

```mermaid
flowchart LR
    internet((Internet))
    subgraph front["shop-front"]
        api["api"]
    end
    subgraph back["shop-back (internal)"]
        db["db"]
    end
    api <--> internet
    api -- "db:5432" --> db
    db -. "no route" .-x internet
```

| Setting on `docker network create` | Containers reach each other | Containers reach the internet | Containers reach the host |
| --- | :-: | :-: | :-: |
| None | Yes | Yes | Yes |
| `--internal` | Yes | No | **Yes**, through the network's gateway address |
| `--internal` with gateway mode `isolated` | Yes | No | No |
| `-o com.docker.network.bridge.enable_icc=false` | **No** | Yes | Yes |

The third column surprises people: "internal" removes the way out, not the way to services that listen on the host itself.

## Example

### Two zones

`nginx` plays the API here, because only the network matters:

```bash
docker network create shop-front
docker network create --internal shop-back
docker run -d --name db --network shop-back -e POSTGRES_PASSWORD=not-a-real-password postgres:18-alpine
docker run -d --name api --network shop-front --network shop-back nginx:1.30-alpine
sleep 5
docker exec api nc -zv -w 3 db 5432
docker exec api nc -zv -w 3 1.1.1.1 443
docker exec db nc -zv -w 3 1.1.1.1 443
```

```text
db (172.19.0.2:5432) open
1.1.1.1 (1.1.1.1:443) open
nc: 1.1.1.1 (1.1.1.1:443): Network unreachable
```

`docker run` accepts `--network` more than once. Compare the routes to see why the last command failed:

```bash
docker exec api ip route
docker exec db ip route
```

```text
default via 172.18.0.1 dev eth1
172.18.0.0/16 dev eth1 scope link  src 172.18.0.2
172.19.0.0/16 dev eth0 scope link  src 172.19.0.3
172.19.0.0/16 dev eth0 scope link  src 172.19.0.2
```

`db` has a single route, to its own network. No firewall rule to get wrong: there is simply no way out. Your interface
names may be in the other order.

`-p` on a container that is **only** on an internal network does not work, and Docker does not warn you:

```bash
docker run -d --name admin --network shop-back -p 8088:80 nginx:1.30-alpine
docker port admin
curl -sS -m 3 localhost:8088
docker rm -f admin
```

`docker port` prints nothing, and `curl` cannot connect. Publish from a container that is also on a normal network.

### What "internal" does not block

Start a service on the host, as a monitoring agent or a development server would be, and call it from `db`:

```bash
docker run -d --name host-service --network host python:3.15-slim python -m http.server 9000
sleep 2
gateway="$(docker network inspect shop-back --format '{{(index .IPAM.Config 0).Gateway}}')"
docker exec db nc -zv -w 3 "$gateway" 9000
```

```text
172.19.0.1 (172.19.0.1:9000) open
```

The bridge has an address on the host, and everything that listens on `0.0.0.0` answers there. The `isolated` gateway mode
leaves the bridge without an address:

```bash
docker network create --internal -o com.docker.network.bridge.gateway_mode_ipv4=isolated shop-vault
docker run --rm --network shop-vault alpine:3.25 nc -zv -w 3 "$gateway" 9000
docker network inspect shop-vault --format '{{json .IPAM.Config}}'
```

```text
nc: 172.19.0.1 (172.19.0.1:9000): Network unreachable
[{"Subnet":"172.20.0.0/16"}]
```

No `Gateway` in the second line. Containers on `shop-vault` still reach each other.

### Neighbors that must not talk

Sometimes containers share a network only to be published, for example one site per customer. Turn off
**inter-container communication**:

```bash
docker network create -o com.docker.network.bridge.enable_icc=false customers
docker run -d --name customer-a --network customers -p 8089:80 nginx:1.30-alpine
sleep 1
docker run --rm --network customers alpine:3.25 nc -zv -w 3 customer-a 80
curl -s -o /dev/null -w '%{http_code}\n' localhost:8089
```

```text
nc: customer-a (172.21.0.2:80): Operation timed out
200
```

The name resolves, the packets are dropped, and the published port still works. One network per customer is usually clearer;
this option helps when you have many.

### Choosing addresses

Docker picks a free private subnet for each network. It does not know about networks your machine reaches later, such as a
VPN. If both use `172.20.0.0/16`, the host sends traffic for the office to a bridge, and an internal website stops
answering "since I installed Docker". Reserve a range with whoever runs your network, and set it:

```bash
docker network create --subnet 10.80.0.0/24 shop-fixed
docker network create --subnet 10.80.0.128/25 shop-clash
```

```text
70ed5e4c0c13...
Error response from daemon: invalid pool request: Pool overlaps with other one on this address space
```

Docker refuses overlaps between its own networks only. To change what it picks for every new network, set
`default-address-pools` in the daemon configuration.

### The same in Compose

```yaml
networks:
  front:
  back:
    internal: true
    driver_opts:
      com.docker.network.bridge.gateway_mode_ipv4: isolated
```

The [guided project](../../04-docker-compose/02-intermediate/guided-project/README.md) uses `internal: true` for its
database.

Clean up:

```bash
docker rm -f -v db api host-service customer-a
docker network rm shop-front shop-back shop-vault customers shop-fixed
```

### Trade-offs

- `api` is on both networks, so it is the bridge an attacker needs. Zones reduce what a break-in reaches; they do not
  replace passwords on the database.
- A container without internet cannot send mail, call a payment provider, or download updates at start. List those needs
  before you choose the zone.
- Bridge networks filter by network, not by port or direction. "`api` may call `db` on 5432 and nothing else" needs firewall
  rules, or network policies in Kubernetes (`lele-kubernetes`).

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--network-zones-and-isolation).

## Further reading

- [Bridge network driver: options](https://docs.docker.com/engine/network/drivers/bridge/), Docker Docs.
- [Port publishing: gateway modes](https://docs.docker.com/engine/network/port-publishing/), Docker Docs.
- [`docker network create`: internal mode](https://docs.docker.com/reference/cli/docker/network/create/), Docker Docs.
