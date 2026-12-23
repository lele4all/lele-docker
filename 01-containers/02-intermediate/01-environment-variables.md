# Configuration with environment variables

The same image should run on your laptop, in CI, and in production. What changes between them (database names,
URLs, passwords, feature switches) is passed in when the container starts, usually as **environment variables**.

## Learning objectives

- Pass environment variables with `-e` and `--env-file`.
- Follow the `.env` and `.env.example` pattern with containers.
- Explain why environment variables are not a safe place for production secrets.

## Explanation

This is one of the [Twelve-Factor App](https://12factor.net/config) principles: keep configuration in the environment,
not in the code or the image. Then one image is built once and promoted unchanged from test to production.

| Option | Example | Effect |
| --- | --- | --- |
| `-e NAME=value` | `-e POSTGRES_DB=shop` | Set a variable |
| `-e NAME` | `-e GREETING` | Copy the variable's value from your shell |
| `--env-file <file>` | `--env-file .env` | Read `NAME=value` lines from a file |

Images document the variables they read. The [postgres image](https://hub.docker.com/_/postgres) requires
`POSTGRES_PASSWORD` and accepts optional ones such as `POSTGRES_DB` and `POSTGRES_USER`.

### Environment variables are not secret

Anyone who can run `docker inspect` on the machine can read every variable, and so can every process inside the
container. Applications also tend to print their environment in error reports. For learning and local development
that is acceptable with fake values. In production, use a secret manager or file-based secrets:
`04-docker-compose` level `03` covers [Compose secrets](../../04-docker-compose/03-advanced/01-secrets.md).

## Example

Start PostgreSQL without its required variable:

```bash
docker run --rm postgres:18-alpine
```

```text
Error: Database is uninitialized and superuser password is not specified.
       You must specify POSTGRES_PASSWORD to a non-empty value for the
       superuser. For example, "-e POSTGRES_PASSWORD=password" on "docker run".
...
```

A good image fails fast with a clear message when configuration is missing. Pass the variables:

```bash
docker run -d --name shop-db \
  -e POSTGRES_PASSWORD=not-a-real-password \
  -e POSTGRES_DB=shop \
  postgres:18-alpine

docker exec shop-db psql -U postgres -d shop -c "select current_database();"
docker rm -f shop-db
```

```text
 current_database
------------------
 shop
(1 row)
```

If `psql` answers `the database system is starting up`, wait a few seconds and run it again.

### With an env file

Typing secrets on the command line leaves them in your shell history. Put them in a file instead, and use the pattern
from the [Git lesson](../00-prerequisites/06-git-ignore-and-secrets.md):

```bash
mkdir -p ~/lele-practice/shop-db && cd ~/lele-practice/shop-db
printf 'POSTGRES_PASSWORD=change-me\nPOSTGRES_DB=shop\n' > .env.example            # committed
printf 'POSTGRES_PASSWORD=not-a-real-password\nPOSTGRES_DB=shop\n' > .env         # in .gitignore

docker run -d --name shop-db --env-file .env postgres:18-alpine
docker exec shop-db psql -U postgres -d shop -tc "select 'connected to ' || current_database();"
```

```text
 connected to shop
```

Now see why this is configuration, not secret storage:

```bash
docker inspect shop-db --format '{{range .Config.Env}}{{println .}}{{end}}'
docker rm -f -v shop-db
```

```text
POSTGRES_PASSWORD=not-a-real-password
POSTGRES_DB=shop
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
...
```

The image adds its own variables (`PATH`, `PG_VERSION`, and others) after yours. `-v` also removes the container's
anonymous volume; lesson 5 explains why.

> `--env-file` reads values literally: quotes are part of the value and there is no variable expansion.
> Write `POSTGRES_DB=shop`, not `POSTGRES_DB="shop"`.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--environment-variables).

## Further reading

- [`docker container run` reference](https://docs.docker.com/reference/cli/docker/container/run/): `--env` and `--env-file`.
- [The Twelve-Factor App: Config](https://12factor.net/config).
