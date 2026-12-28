# Exercises — 03 Advanced

One exercise per lesson. Try each one before you open the solution. Addresses, times, and speeds on your machine will
differ.

## Exercise 1 — Network zones and isolation

Lesson: [Network zones and isolation](../01-network-zones-and-isolation.md)

The LeLe Shop gets a `reports` container. It reads the database every night and uploads a file to a partner on the internet.
`db` must stay without internet access, and `web`, which faces customers, must not reach `db` at all.

1. Draw which container needs which connection. How many networks do you need, and which are internal?
2. Create it with `nginx:1.30-alpine` as `web` and `alpine:3.25` as `reports`, and prove each allowed **and** each forbidden
   connection with `nc`.
3. A colleague proposes to put everything on one network, because "the database has a password". What do you answer?

<details>
<summary>Solution</summary>

Three needs: customers to `web`, `reports` to `db`, and `reports` to the internet. Two networks are enough: `public`
(normal) and `data` (internal). `reports` joins both.

```bash
docker network create public
docker network create --internal data
docker run -d --name db --network data -e POSTGRES_PASSWORD=not-a-real-password postgres:18-alpine
docker run -d --name web --network public -p 8080:80 nginx:1.30-alpine
docker run -d --name reports --network public --network data alpine:3.25 sleep 600
sleep 5

docker exec reports nc -zv -w 3 db 5432
docker exec reports nc -zv -w 3 1.1.1.1 443
docker exec db nc -zv -w 3 1.1.1.1 443
docker exec web nc -zv -w 3 db 5432
db_ip="$(docker inspect db --format '{{.NetworkSettings.Networks.data.IPAddress}}')"
docker exec web nc -zv -w 3 "$db_ip" 5432
```

```text
db (172.19.0.2:5432) open
1.1.1.1 (1.1.1.1:443) open
nc: 1.1.1.1 (1.1.1.1:443): Network unreachable
nc: bad address 'db'
nc: 172.19.0.2 (172.19.0.2:5432): Operation timed out
```

The last command matters: a name that does not resolve is not isolation. By address, the packets are dropped too.

`web` can still reach `reports`, because they share `public`. A third network would remove that. Whether it is worth it
depends on what `reports` listens on; here, nothing.

To the colleague: the password is one layer. Without zones, one bug in `web` gives an attacker a direct connection to try
passwords and exploit database bugs, plus a way to send the data out. The second network costs one line.

```bash
docker rm -f -v db web reports
docker network rm public data
```

</details>

## Exercise 2 — Published ports and the firewall

Lesson: [Published ports and the firewall](../02-published-ports-and-the-firewall.md)

Use the `firewall` function of the lesson, on Docker Engine on Linux or in WSL2.

1. Create the networks `office` and `guests`, and publish nginx on port 8080. Write an **allowlist** in `DOCKER-USER`: only
   `office` may reach port 8080. Do not name `guests` in any rule.
2. Prove it with a client on each network, and with the packet counters.
3. Someone recreates the container with `-p 9090:80`. Is it still protected?

<details>
<summary>Solution</summary>

```bash
docker network create office
docker network create guests
docker run -d --name web -p 8080:80 nginx:1.30-alpine
sleep 1

host_ip="$(hostname -I | awk '{print $1}')"
office="$(docker network inspect office --format '{{(index .IPAM.Config 0).Subnet}}')"
firewall() { docker run --rm --network host --cap-add NET_ADMIN nicolaka/netshoot:v0.15 iptables "$@"; }

firewall -I DOCKER-USER ! -s "$office" -p tcp -m conntrack --ctorigdstport 8080 --ctdir ORIGINAL -j DROP
docker run --rm --network office alpine:3.25 nc -zv -w 3 "$host_ip" 8080
docker run --rm --network guests alpine:3.25 nc -zv -w 3 "$host_ip" 8080
firewall -L DOCKER-USER -n -v
```

```text
192.0.2.2 (192.0.2.2:8080) open
nc: 192.0.2.2 (192.0.2.2:8080): Operation timed out
Chain DOCKER-USER (1 references)
 pkts bytes target     prot opt in     out     source               destination
    3   180 DROP       tcp  --  *      *      !172.18.0.0/16        0.0.0.0/0            ctorigdstport 8080 ctdir ORIGINAL
```

One rule is enough: "drop unless the source is the office". The guest's three attempts are in the counter.

Port 9090 is **not** protected, because the rule names 8080. For a server, start from the other end: drop everything that
arrives on the external interface (`-i eth0`, for example) for any port, then add exceptions. Accept established connections
first, or the containers' own requests to the internet get no answers.

```bash
firewall -D DOCKER-USER ! -s "$office" -p tcp -m conntrack --ctorigdstport 8080 --ctdir ORIGINAL -j DROP
docker rm -f web
docker network rm office guests
```

</details>

## Exercise 3 — Debugging container networks

Lesson: [Debugging container networks](../03-debugging-container-networks.md)

Run this block without studying it. It starts a small shop with **three** faults:

```bash
docker network create shop
docker network create -o com.docker.network.bridge.enable_icc=false shop-legacy
docker run -d --name cart --network shop nginx:1.30-alpine sh -c \
  "sed -i 's/listen  *80;/listen 8080;/' /etc/nginx/conf.d/default.conf && nginx -g 'daemon off;'"
docker run -d --name search --network shop-legacy nginx:1.30-alpine
docker run -d --name prices --network shop --network-alias price nginx:1.30-alpine
docker run -d --name client --network shop --network shop-legacy alpine:3.25 sleep 1200
```

The `client` must open `http://cart`, `http://search`, and `http://prices.shop.internal`. All three fail.

1. Before you investigate, write down the layer (name, path, port, application) that each error message points to.
2. Find each cause with evidence, using only the toolbox image and `docker inspect`.
3. Fix all three without changing the client.

<details>
<summary>Solution</summary>

```bash
sleep 2
for host in cart search prices.shop.internal; do docker exec client wget -qO /dev/null -T 3 "http://$host"; done
```

```text
wget: can't connect to remote host (172.18.0.2): Connection refused
wget: download timed out
wget: bad address 'prices.shop.internal'
```

`cart` is a port problem, `search` a path problem, and `prices` a name problem.

```bash
docker run --rm --network container:cart nicolaka/netshoot:v0.15 ss -tln
docker network inspect shop-legacy --format '{{json .Options}}'
docker inspect prices --format '{{json .NetworkSettings.Networks.shop.Aliases}}'
```

```text
State  Recv-Q Send-Q Local Address:Port  Peer Address:Port
LISTEN 0      511          0.0.0.0:8080       0.0.0.0:*
LISTEN 0      4096      127.0.0.11:38017      0.0.0.0:*
{"com.docker.network.bridge.enable_icc":"false"}
["price"]
```

`cart` listens on 8080, `search` is on a network where containers may not talk to each other, and nobody answers to the name
`prices.shop.internal`. Aliases may contain dots, so the last one needs no change in the client:

```bash
docker rm -f cart
docker run -d --name cart --network shop nginx:1.30-alpine
docker network disconnect shop-legacy search
docker network connect shop search
docker network disconnect shop prices
docker network connect --alias prices.shop.internal shop prices
sleep 1
for host in cart search prices.shop.internal; do
  docker exec client wget -qO /dev/null -T 3 "http://$host" && echo "$host works"
done
```

```text
cart works
search works
prices.shop.internal works
```

`enable_icc` cannot be changed on an existing network, so `search` moved to another one. Before doing that at work, ask why
the option was set.

```bash
docker rm -f cart search prices client
docker network rm shop shop-legacy
```

</details>

## Exercise 4 — Temporary data with `tmpfs`

Lesson: [Temporary data with `tmpfs`](../04-temporary-data-with-tmpfs.md)

A container makes product thumbnails. It runs as user 1000, needs up to 40 MB of scratch files in `/scratch`, and about
50 MB of memory for the program itself.

1. Choose the `--tmpfs` options and the `--memory` limit. Explain the numbers.
2. Write a 30 MB file and show with `docker stats` that it counts as memory. Delete it and look again.
3. The scratch files of one job grow to 3 GB. What do you change?

<details>
<summary>Solution</summary>

40 MB of files plus 50 MB for the program is 90 MB, so 128 MB leaves a margin. The size of the `tmpfs` stays at the real
need, 40 MB, so a runaway job gets "No space left on device" instead of being killed.

```bash
docker run -d --name thumbnails --user 1000 --memory 128m --memory-swap 128m \
  --tmpfs /scratch:size=40m,mode=700,uid=1000 alpine:3.25 sleep 600
usage() { docker stats --no-stream --format '{{.MemUsage}}' thumbnails; }

usage
docker exec thumbnails dd if=/dev/zero of=/scratch/image bs=1M count=30
usage
docker exec thumbnails rm /scratch/image
usage
docker rm -f thumbnails
```

```text
320KiB / 128MiB
31.04MiB / 128MiB
1.008MiB / 128MiB
```

Memory use rises by about 30 MB after the write and falls again after the delete.

For 3 GB, memory is the wrong place. Use a volume for the scratch folder, on a disk with enough space, and delete the files
when the job ends. An anonymous volume (`-v /scratch`) with `--rm` disappears with the container.

</details>

## Exercise 5 — Sharing volumes safely

Lesson: [Sharing volumes safely](../05-sharing-volumes-safely.md)

1. A volume `exports` was filled by a `root` container with two folders, `public` and `internal`. Prepare it for an `exporter`
   that runs as user 1000 and writes to both.
2. Start nginx so that it serves only `public` and can change nothing.
3. The exporter writes a large price list for 10 seconds while customers download it. How do you make sure nobody gets half
   a file? Prove it.

<details>
<summary>Solution</summary>

```bash
docker volume create exports
docker run --rm -v exports:/data alpine:3.25 sh -c 'mkdir /data/public /data/internal; echo v1 > /data/public/prices.txt'

docker run --rm -v exports:/data alpine:3.25 chown -R 1000:1000 /data
docker run -d --name web -p 8080:80 \
  --mount type=volume,src=exports,dst=/usr/share/nginx/html,volume-subpath=public,readonly nginx:1.30-alpine

docker run -d --name exporter --user 1000 -v exports:/data alpine:3.25 sh -c '
  { echo "v2 first half"; sleep 10; echo "v2 second half"; } > /data/public/.prices.tmp
  mv /data/public/.prices.tmp /data/public/prices.txt'
sleep 3
curl -s localhost:8080/prices.txt
sleep 9
curl -s localhost:8080/prices.txt
```

```text
v1
v2 first half
v2 second half
```

While the exporter works, customers get the complete old file. `mv` within one file system is a single step, so a reader
sees the old file or the new one, never a mix. That is why the temporary file is in the **same** volume: from another
mount, `mv` would copy, and the problem would be back.

The temporary file is inside the public folder, so someone who guesses its name can download it. If that matters, write it to
a separate folder such as `/data/tmp`, which nginx does not see.

```bash
docker rm -f web exporter
docker volume rm exports
```

</details>
