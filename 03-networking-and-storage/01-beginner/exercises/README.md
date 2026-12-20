# Exercises — 01 Beginner

One exercise per lesson. Try each one before you open the solution. Clean up the containers and volumes you create
at the end of each exercise.

## Exercise 1 — Publishing ports

Lesson: [Publishing ports](../01-publishing-ports.md)

1. Run nginx in the background as `shop-web`, reachable **only from your machine** on port `8081`. Prove it with
   `docker port`.
2. Run a second nginx, `shop-web-2`, on a random host port. Find the port with `docker port` and send a request to it.
3. A teammate runs `docker run -d --name shop-web-3 -p 8082:8080 nginx:1.30-alpine` and `curl http://localhost:8082`
   fails. What error do they get, why, and what is the fix?
4. Remove all three containers.

<details>
<summary>Solution</summary>

```bash
docker run -d --name shop-web -p 127.0.0.1:8081:80 nginx:1.30-alpine
docker port shop-web                       # 80/tcp -> 127.0.0.1:8081

docker run -d --name shop-web-2 -p 80 nginx:1.30-alpine
docker port shop-web-2 80                  # 0.0.0.0:32770 (your port will differ)
curl -sI "http://localhost:$(docker port shop-web-2 80 | head -1 | cut -d: -f2)" | head -1
```

```text
HTTP/1.1 200 OK
```

`docker port shop-web-2 80` prints only the host side; `head -1` keeps the IPv4 line and `cut` keeps the port.

```bash
docker run -d --name shop-web-3 -p 8082:8080 nginx:1.30-alpine
curl http://localhost:8082                 # curl: (56) Recv failure: Connection reset by peer
```

The ports are the wrong way round for this image: nginx listens on port **80** inside the container, and nothing
listens on 8080 there. The host port comes first, the container port second. Fix:

```bash
docker rm -f shop-web-3
docker run -d --name shop-web-3 -p 8082:80 nginx:1.30-alpine
sleep 1                                    # give nginx a moment to start
curl -sI http://localhost:8082 | head -1   # HTTP/1.1 200 OK

docker rm -f shop-web shop-web-2 shop-web-3
```

</details>

## Exercise 2 — Volumes

Lesson: [Volumes](../02-volumes.md)

1. Create a named volume `catalog-db-data` and start `postgres:18-alpine` as `catalog-db` with the volume mounted
   where the image keeps its data.
2. Create a table `categories (name text)` and insert the row `mugs`.
3. Remove the container with `docker rm -f -v catalog-db`. Does the volume survive? Why?
4. Start a new `catalog-db` with the same volume and read the row back.
5. Print only the path where the volume's data lives on the host.
6. Try `docker volume rm catalog-db-data` while the container runs. What happens? Then clean up for real.

<details>
<summary>Solution</summary>

```bash
docker volume create catalog-db-data
docker run -d --name catalog-db -e POSTGRES_PASSWORD=not-a-real-password \
  -v catalog-db-data:/var/lib/postgresql postgres:18-alpine
sleep 5                                    # give PostgreSQL time to initialize

docker exec catalog-db psql -U postgres \
  -c "create table categories (name text);" \
  -c "insert into categories values ('mugs');"

docker rm -f -v catalog-db
docker volume ls                           # catalog-db-data is still listed
```

It survives: `-v` removes only **anonymous** volumes. A named volume is removed only when you ask for it by name.

```bash
docker run -d --name catalog-db -e POSTGRES_PASSWORD=not-a-real-password \
  -v catalog-db-data:/var/lib/postgresql postgres:18-alpine
sleep 3
docker exec catalog-db psql -U postgres -tA -c "select name from categories;"      # mugs

docker volume inspect --format '{{.Mountpoint}}' catalog-db-data
```

```text
/var/lib/docker/volumes/catalog-db-data/_data
```

With Docker Desktop that path is inside Docker's virtual machine, not on your disk.

```bash
docker volume rm catalog-db-data
```

```text
Error response from daemon: remove catalog-db-data: volume is in use - [65a3255fc106...]
```

Docker refuses to delete a volume that a container uses, even a stopped one. Remove the container first:

```bash
docker rm -f catalog-db
docker volume rm catalog-db-data
```

</details>

## Exercise 3 — Bind mounts

Lesson: [Bind mounts](../03-bind-mounts.md)

1. In `~/lele-practice/shop-site`, create an `index.html` and an nginx configuration file `health.conf` that serves
   that folder and answers `ok` on `/health`.
2. Run nginx as `shop-web`, reachable only from your machine on port `8080`, with **two single-file** read-only bind
   mounts: your `index.html` and your `health.conf` as `/etc/nginx/conf.d/default.conf`.
3. Check `/`, `/health`, and a page that does not exist.
4. In the same folder, create one file from a container as `root` and one as yourself. Compare the owners.
5. For each case, choose a volume or a bind mount and say why: PostgreSQL data on your laptop; your application's
   source code while you develop; one nginx configuration file; test reports a container writes for you to read.

<details>
<summary>Solution</summary>

```bash
mkdir -p ~/lele-practice/shop-site && cd ~/lele-practice/shop-site
printf '<h1>LeLe Shop</h1>\n' > index.html
cat > health.conf <<'CONF'
server {
    listen 80;
    root /usr/share/nginx/html;

    location = /health {
        default_type text/plain;
        return 200 "ok\n";
    }
}
CONF

docker run -d --name shop-web -p 127.0.0.1:8080:80 \
  -v "$PWD/index.html":/usr/share/nginx/html/index.html:ro \
  -v "$PWD/health.conf":/etc/nginx/conf.d/default.conf:ro \
  nginx:1.30-alpine
sleep 1

curl -s http://localhost:8080                                         # <h1>LeLe Shop</h1>
curl -s http://localhost:8080/health                                  # ok
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8080/missing   # 404
docker rm -f shop-web

docker run --rm -v "$PWD":/work -w /work alpine:3.25 touch made-by-root.txt
docker run --rm -v "$PWD":/work -w /work --user "$(id -u):$(id -g)" alpine:3.25 touch made-by-me.txt
ls -l made-by-*.txt                        # root root ... made-by-root.txt, your user ... made-by-me.txt
rm -f made-by-root.txt made-by-me.txt
```

The single-file mount of `default.conf` replaces the image's default server configuration. The rest of the image's
`/etc/nginx` stays as it was.

| Case | Choice | Why |
| --- | --- | --- |
| PostgreSQL data | Named volume | Docker manages it, it is pre-filled correctly, fast on every platform, and you never edit it by hand |
| Source code while developing | Bind mount | You edit with your own tools and the container sees each change at once |
| One configuration file | Read-only single-file bind mount | It is yours, under version control, and the container must not change it |
| Test reports | Bind mount with `--user` | You need to read the files on your machine, owned by you |

</details>
