# Why Compose?

Real applications are rarely one container. Even a small shop has a web server and a database, and each one needs
ports, environment variables, a network, and a volume. Compose writes all of that down once.

## Learning objectives

- Explain the problem Compose solves compared with `docker run`.
- Start and remove a one-service application with Compose.
- Know where Compose is used in practice, and where it is not.

## Explanation

Here is a web server and a database started by hand, with the commands from `01-containers`:

```bash
docker network create shop-net
docker volume create shop-db-data
docker run -d --name shop-db --network shop-net \
  -e POSTGRES_PASSWORD=not-a-real-password -e POSTGRES_DB=shop \
  -v shop-db-data:/var/lib/postgresql \
  postgres:18-alpine
docker run -d --name shop-web --network shop-net -p 8080:80 nginx:1.30-alpine
```

It works, but every teammate must type the same commands in the right order, and remember how to remove everything:

```bash
docker rm -f shop-web shop-db
docker volume rm shop-db-data
docker network rm shop-net
```

The same application in a `compose.yaml` file:

```yaml
services:
  web:
    image: nginx:1.30-alpine
    ports:
      - "8080:80"

  db:
    image: postgres:18-alpine
    environment:
      POSTGRES_PASSWORD: not-a-real-password
      POSTGRES_DB: shop
    volumes:
      - db-data:/var/lib/postgresql

volumes:
  db-data:
```

Now `docker compose up -d` creates the network, the volume, and both containers, and `docker compose down` removes
them. The file is **declarative**: it describes the result you want, and Compose works out what to create, change, or
leave alone. Because it is a file, it is reviewed in pull requests and versioned with the code.

### Where Compose fits

| Use Compose for | Use something else for |
| --- | --- |
| Running an application and its dependencies on your laptop | Production across several machines: Kubernetes (`lele-kubernetes`) |
| Integration tests in CI | Managed cloud services (for example a managed database) |
| Small single-server deployments, demos, and labs | Anything that needs automatic scaling and self-healing across hosts |

Many teams keep a `compose.yaml` in every repository so that a new developer runs the whole system with one command on
their first day.

## Example

Start with one service:

```bash
mkdir -p ~/lele-practice/hello-compose && cd ~/lele-practice/hello-compose
cat > compose.yaml <<'YAML'
services:
  web:
    image: nginx:1.30-alpine
    ports:
      - "8080:80"
YAML

docker compose up -d
```

```text
 Network hello-compose_default Creating
 Network hello-compose_default Created
 Container hello-compose-web-1 Creating
 Container hello-compose-web-1 Created
 Container hello-compose-web-1 Starting
 Container hello-compose-web-1 Started
```

Compose created a network and a container. Both names start with **`hello-compose`, the project name**, taken from
the folder name. Open `http://localhost:8080` in your browser or use `curl`:

```bash
curl -s localhost:8080 | grep '<title>'
docker compose down
```

```text
<title>Welcome to nginx!</title>
 Container hello-compose-web-1 Stopping
 ...
 Network hello-compose_default Removed
```

`down` removed the container and the network. The image stays in your local cache.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--why-compose).

## Further reading

- [How Compose works](https://docs.docker.com/compose/intro/compose-application-model/).
- [Compose quickstart](https://docs.docker.com/compose/gettingstarted/).
