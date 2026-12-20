# Building images with Compose

So far every service used an image from Docker Hub. Your own application needs an image built from your code. With a
`build:` key, Compose runs `docker build` for you and uses the result. Topic [`02-images`](../../02-images/README.md) teaches how to write good
Dockerfiles; here the Dockerfile has only two lines.

## Learning objectives

- Build a service's image from a Dockerfile with `build:`.
- Name the built image with `image:`.
- Rebuild after a code change with `up --build`, and explain why a plain `up` is not enough.

## Explanation

| Keys in the service | What Compose does |
| --- | --- |
| `image:` only | Pulls the image if missing, then runs it |
| `build:` only | Builds an image named `<project>-<service>` |
| `build:` and `image:` | Builds the image and gives it the name in `image:` |

`build: .` means "the build context is this folder, and the Dockerfile is `./Dockerfile`". The long form sets other
paths:

```yaml
build:
  context: ./web
  dockerfile: Dockerfile
```

Compose builds an image **only if it does not exist yet**. After you change the code, `docker compose up -d` keeps
running the old image. Use one of:

- `docker compose up -d --build`: rebuild, then recreate the containers whose image changed;
- `docker compose build`: rebuild only.

Build cache makes rebuilds fast when nothing changed. Level `02` shows `watch`, which rebuilds or syncs for you.

## Example

```bash
mkdir -p ~/lele-practice/shop-web && cd ~/lele-practice/shop-web
echo '<h1>Welcome to the LeLe Shop</h1>' > index.html

cat > Dockerfile <<'DOCKERFILE'
FROM nginx:1.30-alpine
COPY index.html /usr/share/nginx/html/index.html
DOCKERFILE

cat > compose.yaml <<'YAML'
services:
  web:
    build: .
    image: lele-shop-web:dev
    ports:
      - "8080:80"
YAML

docker compose up -d
curl -s localhost:8080
```

```text
 ...
 Image lele-shop-web:dev Built
 ...
 Container shop-web-web-1 Started
<h1>Welcome to the LeLe Shop</h1>
```

Change the page and run `up` again:

```bash
echo '<h1>Welcome to the LeLe Shop, now with mugs</h1>' > index.html
docker compose up -d
curl -s localhost:8080
```

```text
 Container shop-web-web-1 Running
<h1>Welcome to the LeLe Shop</h1>
```

Nothing changed: the image already existed, so Compose did not build it. Rebuild:

```bash
docker compose up -d --build
curl -s localhost:8080
```

```text
 Image lele-shop-web:dev Built
 Container shop-web-web-1 Recreated
 ...
<h1>Welcome to the LeLe Shop, now with mugs</h1>
```

Remove the project and the image it built:

```bash
docker compose down --rmi local
```

```text
 ...
 Image lele-shop-web:dev Removed
```

`--rmi local` removes the images that this project built. `--rmi all` would also remove pulled images such as
`nginx:1.30-alpine`.

## Exercise

Do [exercise 5](exercises/README.md#exercise-5--building-images-with-compose).

## Further reading

- [Compose Build Specification](https://docs.docker.com/reference/compose-file/build/).
- [`docker compose build`](https://docs.docker.com/reference/cli/docker/compose/build/).
