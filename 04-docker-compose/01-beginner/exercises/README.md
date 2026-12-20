# Exercises — 01 Beginner

One exercise per lesson. Try each one before you open the solution.

## Exercise 1 — Why Compose?

Lesson: [Why Compose?](../01-why-compose.md)

1. Rewrite these commands as a `compose.yaml` in `~/lele-practice/ex01-1`, with the service name `catalog-db`:

   ```bash
   docker volume create catalog-data
   docker run -d --name catalog-db --restart unless-stopped \
     -e POSTGRES_USER=catalog -e POSTGRES_PASSWORD=not-a-real-password -e POSTGRES_DB=catalog \
     -p 127.0.0.1:5433:5432 -v catalog-data:/var/lib/postgresql \
     postgres:18-alpine
   ```

2. Start it, and connect with `psql` as the `catalog` user.
3. Your team wants to run the shop on three servers with automatic failover. Is Compose the right tool? Why?

<details>
<summary>Solution</summary>

```bash
mkdir -p ~/lele-practice/ex01-1 && cd ~/lele-practice/ex01-1
cat > compose.yaml <<'YAML'
services:
  catalog-db:
    image: postgres:18-alpine
    environment:
      POSTGRES_USER: catalog
      POSTGRES_PASSWORD: not-a-real-password
      POSTGRES_DB: catalog
    ports:
      - "127.0.0.1:5433:5432"
    volumes:
      - catalog-data:/var/lib/postgresql
    restart: unless-stopped

volumes:
  catalog-data:
YAML
docker compose up -d
docker compose exec catalog-db psql -U catalog -tc "select current_user;"    # catalog
docker compose down -v
```

`--name` has no equivalent here on purpose: Compose names the container `ex01-1-catalog-db-1`, and you use the service
name `catalog-db` in commands.

Question 3: no. Compose runs containers on **one** Docker host. Several servers with failover need an orchestrator such as
Kubernetes, which `lele-kubernetes` covers.

</details>

## Exercise 2 — The `compose.yaml` file

Lesson: [The `compose.yaml` file](../02-the-compose-file.md)

1. A teammate's file starts with `version: "3.8"`, uses `container_name: db`, and publishes `"5432:5432"`.
   Explain what is wrong or risky in each of the three lines.
2. Write a `compose.yaml` with the project name `storefront` and one service `web` (`nginx:1.30-alpine`), published
   only on localhost port `8081`, that restarts unless stopped.
3. Validate it, start it, and print the container name and the published port with `docker compose ps --format`.

<details>
<summary>Solution</summary>

1. `version` is obsolete and only produces a warning. `container_name` fixes the name, so two copies of the project
   (for example two branches) cannot run at the same time. `"5432:5432"` publishes the database on every network
   interface; use `"127.0.0.1:5432:5432"`.

```bash
mkdir -p ~/lele-practice/ex01-2 && cd ~/lele-practice/ex01-2
cat > compose.yaml <<'YAML'
name: storefront

services:
  web:
    image: nginx:1.30-alpine
    ports:
      - "127.0.0.1:8081:80"
    restart: unless-stopped
YAML
docker compose config --quiet
docker compose up -d
docker compose ps --format '{{.Name}} {{.Ports}}'     # storefront-web-1 127.0.0.1:8081->80/tcp
docker compose down
```

The project name comes from `name:`, not from the folder, so the container is `storefront-web-1`.

</details>

## Exercise 3 — Everyday Compose commands

Lesson: [Everyday Compose commands](../03-everyday-commands.md)

Use the `web` and `db` file from the lesson, in `~/lele-practice/hello-compose`.

1. Start the project, then change the published port of `web` to `8081` and run `docker compose up -d` again.
   Which containers did Compose recreate, and why?
2. Print the nginx version twice: once in the running container, once in a new one-off container.
3. Remove everything the project created, including the database's anonymous volume.

<details>
<summary>Solution</summary>

```bash
cd ~/lele-practice/hello-compose
docker compose up -d
sed -i 's/"8080:80"/"8081:80"/' compose.yaml
docker compose up -d
```

```text
 Container hello-compose-db-1 Running
 Container hello-compose-web-1 Recreate
 Container hello-compose-web-1 Recreated
```

Only `web` was recreated, because only its configuration changed. Ports cannot be changed on a running container, so
Compose replaces it. `db` kept running.

```bash
docker compose exec web nginx -v                     # nginx version: nginx/1.30.9
docker compose run --rm --entrypoint nginx web -v    # the same, in a new container
docker compose down -v
```

`docker compose run --rm web nginx -v` works too, but the image's entrypoint script prints its setup messages first;
`--entrypoint nginx` skips that script.
Change the port back to `8080` when you are done.

</details>

## Exercise 4 — Services, networks, and volumes

Lesson: [Services, networks, and volumes](../04-services-networks-and-volumes.md)

1. In `~/lele-practice/ex01-4`, write a project with two services: `web` (`nginx:1.30-alpine`, **no** published
   ports) and `client` (`alpine:3.25`) whose command downloads the home page of `web` with `wget -qO-`.
2. Start `web`, then run `client` once and show the page title.
3. Run `client` again, but download `http://localhost` instead. Explain the result.

<details>
<summary>Solution</summary>

```bash
mkdir -p ~/lele-practice/ex01-4 && cd ~/lele-practice/ex01-4
cat > compose.yaml <<'YAML'
services:
  web:
    image: nginx:1.30-alpine
  client:
    image: alpine:3.25
    command: ["wget", "-qO-", "http://web"]
YAML
docker compose up -d web
docker compose run --rm client | grep '<title>'          # <title>Welcome to nginx!</title>
docker compose run --rm client wget -qO- http://localhost
```

```text
wget: can't connect to remote host (127.0.0.1): Connection refused
```

`web` needs no published port: `client` reaches it on the project network by its service name, on the container port.
Inside `client`, `localhost` is the `client` container itself, where nothing listens on port 80. Each container has its
own `localhost`. Clean up with `docker compose down`.

</details>

## Exercise 5 — Building images with Compose

Lesson: [Building images with Compose](../05-building-images.md)

1. In `~/lele-practice/ex01-5`, put an `index.html` and a two-line Dockerfile (based on `nginx:1.30-alpine`) in a
   `site/` subfolder.
2. Write a service `catalog-web` that builds from `./site` with the long `build:` form, names the image
   `lele-catalog-web:dev`, and publishes it on `127.0.0.1:8082`.
3. Change the page, rebuild with `docker compose build`, and apply it. Then remove the project and its image.

<details>
<summary>Solution</summary>

```bash
mkdir -p ~/lele-practice/ex01-5/site && cd ~/lele-practice/ex01-5
echo '<h1>LeLe Shop catalog</h1>' > site/index.html
printf 'FROM nginx:1.30-alpine\nCOPY index.html /usr/share/nginx/html/index.html\n' > site/Dockerfile

cat > compose.yaml <<'YAML'
services:
  catalog-web:
    build:
      context: ./site
    image: lele-catalog-web:dev
    ports:
      - "127.0.0.1:8082:80"
YAML
docker compose up -d
curl -s localhost:8082                                    # <h1>LeLe Shop catalog</h1>

echo '<h1>LeLe Shop catalog: 3 products</h1>' > site/index.html
docker compose build
docker compose up -d                                      # Container ex01-5-catalog-web-1 Recreated
curl -s localhost:8082                                    # <h1>LeLe Shop catalog: 3 products</h1>
docker compose down --rmi local
```

After `build`, a plain `up -d` is enough: the image changed, so Compose recreates the container.
The build context is `./site`, so the Dockerfile's `COPY index.html` reads `site/index.html`.

</details>
