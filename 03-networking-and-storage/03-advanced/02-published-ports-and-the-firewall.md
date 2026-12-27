# Published ports and the firewall

You block port 8080 in the server's firewall, and the container behind it still answers the whole internet. This is not a
bug, and it surprises experienced administrators. In this lesson you reproduce it safely and then filter the traffic in the
place that works.

## Learning objectives

- Follow a packet from the network to a container, and name the points where it can be filtered.
- Show why rules in the `INPUT` chain, which `ufw` uses, do not apply to published ports.
- Restrict a published port to known clients with the `DOCKER-USER` chain.

## Explanation

On Linux, Docker publishes a port with **NAT**: it rewrites the destination of the packet from the host's address to the
container's. That happens **before** the kernel decides if the packet is for the host or must be forwarded:

```mermaid
flowchart LR
    client["Client<br>to host:8080"] --> nat["NAT (PREROUTING)<br>host:8080 becomes 172.17.0.2:80"]
    nat --> decision{"For the host<br>itself?"}
    decision -- "yes" --> input["INPUT chain<br>ufw rules live here"] --> process["SSH, host services"]
    decision -- "no, forward it" --> user["DOCKER-USER chain<br>your rules"] --> docker["Docker's own rules"] --> web["Container"]
```

After NAT, the packet is addressed to a container, so it is **forwarded** and never enters `INPUT`. Rules for containers
belong in `DOCKER-USER`, a chain that Docker creates empty, runs before its own rules, and never changes.

From the best defense to the last one:

1. **Do not publish** the port. Containers on the same network do not need it.
2. **Publish on one address:** `-p 127.0.0.1:8080:80` for local tools, or the address of a private interface.
3. **Filter outside the host,** with a cloud security group or a network firewall, which Docker cannot bypass.
4. **Filter in `DOCKER-USER`** when the port must be reachable by some clients only.

## Example

You need Docker Engine on Linux or in WSL2. The rules below affect only port 8080 of your machine and are removed at the
end. A container on a separate network plays "another computer", and `iptables` runs from the `netshoot` image, so you
install nothing:

```bash
docker network create office
docker run -d --name web -p 8080:80 nginx:1.30-alpine
docker run -d --name admin -p 127.0.0.1:8081:80 nginx:1.30-alpine
sleep 1

host_ip="$(hostname -I | awk '{print $1}')"
from_office() { docker run --rm --network office alpine:3.25 nc -zv -w 3 "$host_ip" "$1" || echo "port $1: no connection"; }
firewall() { docker run --rm --network host --cap-add NET_ADMIN nicolaka/netshoot:v0.15 iptables "$@"; }

from_office 8080
from_office 8081
```

```text
192.0.2.2 (192.0.2.2:8080) open
port 8081: no connection
```

Port 8081 is published on `127.0.0.1` only, so the other computer cannot use it: defense 2 already works. (BusyBox `nc` stays
silent when a connection is refused, so the function adds a line.)

`--cap-add NET_ADMIN` with `--network host` lets that container change the **host's** firewall. That is exactly why you
should never give both to an application.

### The rule that looks right

Block port 8080 the way `ufw deny 8080` does, in `INPUT`:

```bash
firewall -I INPUT -p tcp --dport 8080 -j DROP
from_office 8080
firewall -L INPUT -n -v
firewall -D INPUT -p tcp --dport 8080 -j DROP
```

```text
192.0.2.2 (192.0.2.2:8080) open
Chain INPUT (policy ACCEPT 273 packets, 314K bytes)
 pkts bytes target     prot opt in     out     source               destination
    0     0 DROP       tcp  --  *      *       0.0.0.0/0            0.0.0.0/0            tcp dpt:8080
```

Still open, and the rule counted **0 packets**. Packet counters are the quickest proof that a rule is in the wrong place.

### Why the port number changes

See what Docker added to the NAT table:

```bash
firewall -t nat -S DOCKER
```

```text
-N DOCKER
-A DOCKER ! -i docker0 -p tcp -m tcp --dport 8080 -j DNAT --to-destination 172.17.0.2:80
-A DOCKER -d 127.0.0.1/32 ! -i docker0 -p tcp -m tcp --dport 8081 -j DNAT --to-destination 172.17.0.3:80
```

By the time a packet reaches `DOCKER-USER`, its destination port is **80**. A rule with `--dport 8080` never matches there
either. Ask the connection tracker for the **original** port instead:

```bash
subnet="$(docker network inspect office --format '{{(index .IPAM.Config 0).Subnet}}')"
firewall -I DOCKER-USER -s "$subnet" -p tcp -m conntrack --ctorigdstport 8080 --ctdir ORIGINAL -j DROP
from_office 8080
firewall -L DOCKER-USER -n -v
docker run --rm alpine:3.25 nc -zv -w 3 "$host_ip" 8080
```

```text
nc: 192.0.2.2 (192.0.2.2:8080): Operation timed out
port 8080: no connection
Chain DOCKER-USER (1 references)
 pkts bytes target     prot opt in     out     source               destination
    3   180 DROP       tcp  --  *      *       172.18.0.0/16        0.0.0.0/0            ctorigdstport 8080 ctdir ORIGINAL
192.0.2.2 (192.0.2.2:8080) open
```

The office is blocked, the counter moved, and a client from another network still gets in. `--ctdir ORIGINAL` matches only
the packets from the client, not the container's answers.

On a real server you usually want the opposite, an allowlist: drop everything that arrives on the external interface unless
it comes from a known range. Exercise 2 builds one.

Clean up. Delete the rule you added rather than flushing the chain, because on a shared server others may have rules there:

```bash
firewall -D DOCKER-USER -s "$subnet" -p tcp -m conntrack --ctorigdstport 8080 --ctdir ORIGINAL -j DROP
firewall -S DOCKER-USER
docker rm -f web admin
docker network rm office
```

```text
-N DOCKER-USER
```

### Before you use this in production

- **Rules disappear at reboot.** Save them with your distribution's tool or your configuration management, and test after a
  restart.
- **IPv6 has its own rules.** Repeat them with `ip6tables` if the host has an IPv6 address.
- **`DOCKER-USER` belongs to the `iptables` backend.** Engine 29 also has an experimental `nftables` backend without this
  chain: there you create your own table and chain. Check `docker info --format '{{.FirewallBackend.Driver}}'`.
- **Do not turn Docker's rules off** with `"iptables": false`. Published ports, internet access, and isolation depend on them.
- **Test from another machine,** not with `curl localhost`, which takes a different path.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--published-ports-and-the-firewall).

## Further reading

- [Packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/), Docker Docs,
  including Docker and `ufw`.
- [Docker with iptables](https://docs.docker.com/engine/network/firewall-iptables/), Docker Docs: the `DOCKER-USER` chain.
- [Docker with nftables](https://docs.docker.com/engine/network/firewall-nftables/), Docker Docs.
