# Debugging container networks

"It cannot connect" is not a diagnosis. The exact error already tells you which layer failed, if you know how to read it.
This lesson breaks a network in four ways and finds each cause without installing anything in the application's container.

## Learning objectives

- Map an error message to the layer that failed: name, network path, port, or application.
- Inspect a container's network from outside with a toolbox container.
- Read a short packet capture and see who answered, and who did not.

## Explanation

A request passes four steps, always in this order. Each one fails with its own message:

| Step | Question | Typical error | Usual cause |
| --- | --- | --- | --- |
| 1. Name | Does the name resolve? | `Could not resolve host`, `bad address` | Different networks, the default bridge, a typo, a stopped container |
| 2. Path | Do packets arrive? | Timeout while **connecting** | A firewall, `enable_icc=false`, an address that no longer exists |
| 3. Port | Is a process listening? | `Connection refused` | Wrong port, listening on `127.0.0.1`, not started yet |
| 4. Application | Does it answer? | Timeout **after** connecting, `connection reset`, HTTP 5xx | A blocked process, a crash, an overload |

**Refused is good news:** a machine answered "nobody listens here", so name and path work. A timeout means silence.

Most application images have no `ping`, `ss`, or `tcpdump`, and installing them at 3 a.m. changes the container you are
investigating. Start a toolbox that **joins its network namespace** instead:

```text
docker run --rm --network container:NAME nicolaka/netshoot:v0.15 COMMAND
```

The toolbox sees the same interfaces, addresses, and open ports as the container, while its programs come from its own
image.

## Example

### Four services, three problems

```bash
docker network create shop
docker run -d --name catalog --network shop nginx:1.30-alpine
docker run -d --name orders --network shop python:3.15-slim python -m http.server 8000 --bind 127.0.0.1
docker run -d --name payments --network shop nginx:1.30-alpine
docker run -d --name stock nginx:1.30-alpine
sleep 2
docker pause payments

docker run --rm --network shop nicolaka/netshoot:v0.15 sh -c '
  for url in catalog orders:8000 payments stock; do
    echo "== $url"; curl -sS -m 3 -o /dev/null -w "HTTP %{http_code}\n" "http://$url"
  done'
```

```text
== catalog
HTTP 200
== orders:8000
curl: (7) Failed to connect to orders port 8000 after 0 ms: Could not connect to server
HTTP 000
== payments
curl: (28) Operation timed out after 3002 milliseconds with 0 bytes received
HTTP 000
== stock
curl: (6) Could not resolve host: stock (Domain name not found)
HTTP 000
```

Three failures, three layers: port, application, and name.

### Name: `stock`

```bash
docker inspect stock --format '{{range $name, $_ := .NetworkSettings.Networks}}{{println $name}}{{end}}'
```

```text
bridge
```

It is on the default bridge, because someone forgot `--network shop`. Fix it with `docker network connect shop stock`.

### Port: `orders`

`orders` failed after **0 ms**, so something answered immediately. Look at the listening sockets:

```bash
docker run --rm --network container:orders nicolaka/netshoot:v0.15 ss -tln
```

```text
State  Recv-Q Send-Q Local Address:Port  Peer Address:Port
LISTEN 0      4096       127.0.0.1:8000       0.0.0.0:*
LISTEN 0      4096      127.0.0.11:41349      0.0.0.0:*
```

The process listens on `127.0.0.1`, so only the container itself can connect. It must listen on `0.0.0.0`. The second
line is Docker's DNS server, present in every container on a user-defined network.

See the refusal on the wire. `tcpdump` runs beside `orders` and stops after two packets:

```bash
docker run -d --name capture --network container:orders nicolaka/netshoot:v0.15 tcpdump -nn -i eth0 -c 2 port 8000
sleep 2
docker run --rm --network shop nicolaka/netshoot:v0.15 curl -s -m 3 http://orders:8000
sleep 1
docker logs capture 2>/dev/null
docker rm -f capture
```

```text
14:30:40.167125 IP 172.18.0.5.33242 > 172.18.0.3.8000: Flags [S], seq 4008342637, win 64240, options [...], length 0
14:30:40.167138 IP 172.18.0.3.8000 > 172.18.0.5.33242: Flags [R.], seq 0, ack 4008342638, win 0, length 0
```

| Flags | Meaning |
| --- | --- |
| `[S]` | "I want to connect" (SYN) |
| `[S.]` | "Accepted" (SYN-ACK) |
| `[R.]` | "No" (reset): the refusal you saw |
| `[S]`, `[S]`, `[S]` with no answer | Packets are dropped, there or on the way back |

### Application: `payments`

`payments` accepted the connection, then sent **0 bytes**. `curl` can show how far each request got:

```bash
docker run --rm --network shop nicolaka/netshoot:v0.15 sh -c '
  for host in catalog payments; do
    curl -s -m 3 -o /dev/null -w "$host: name %{time_namelookup}s, connected %{time_connect}s, first byte %{time_starttransfer}s\n" http://$host
  done'
docker ps --filter name=payments --format '{{.Status}}'
```

```text
catalog: name 0.001119s, connected 0.001263s, first byte 0.001595s
payments: name 0.001204s, connected 0.001391s, first byte 0.000000s
Up 9 seconds (Paused)
```

Name and connection are fast in both. The kernel accepts connections even when the process is stuck, which is why "the
port is open" does not prove that a service works, and why health checks should make a real request. Here the container is
paused; in real life, look at the application's logs, threads, and database connections.

### When small requests work and large ones hang

One fault passes all four steps. Every network has a largest packet size, the **MTU**: normally 1500 bytes, less inside
most VPNs and some cloud networks. If a container uses 1500 and the path carries less, small requests work, while large
answers, such as a TLS certificate, can hang. Set the network to the smaller size and test it with a packet that must not be split:

```bash
docker network create -o com.docker.network.driver.mtu=1400 vpn-net
docker run -d --name far --network vpn-net nginx:1.30-alpine
docker run --rm --network vpn-net nicolaka/netshoot:v0.15 ping -c 1 -M do -s 1372 far
docker run --rm --network vpn-net nicolaka/netshoot:v0.15 ping -c 1 -M do -s 1400 far
```

The first `ping` works: 1372 bytes of data plus 28 bytes of headers is exactly 1400. The second prints
`ping: sendmsg: Message too large`. Run the same test against a server across your VPN to find the size that fits.

Clean up:

```bash
docker rm -f catalog orders payments stock far
docker network rm shop vpn-net
```

> **Security from day one:** a packet capture contains everything that is not encrypted, including passwords and personal
> data. Capture as little as possible, and delete the file afterwards. The toolbox is for you, not for the application's
> image: an attacker would enjoy it too.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--debugging-container-networks).

## Further reading

- [`docker container run --network`](https://docs.docker.com/reference/cli/docker/container/run/), Docker Docs.
- [netshoot](https://github.com/nicolaka/netshoot), with more examples of each tool.
- [`tcpdump` manual](https://www.tcpdump.org/manpages/tcpdump.1.html).
