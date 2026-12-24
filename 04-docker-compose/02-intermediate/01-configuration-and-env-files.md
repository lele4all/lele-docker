# Configuration with `.env` files and interpolation

The same `compose.yaml` should work on your laptop, a teammate's laptop, and in CI. What differs between them
(passwords, ports, versions) stays out of the file, in the environment.

## Learning objectives

- Use variables in `compose.yaml` with defaults and required values.
- Explain the difference between the `.env` file of a project and the `env_file:` key of a service.
- Preview the final configuration with `docker compose config` before you start anything.

## Explanation

Compose uses environment variables in two separate places. Mixing them up is the most common Compose configuration bug.

| | **Interpolation** | **Container environment** |
| --- | --- | --- |
| What | `${VAR}` inside `compose.yaml` is replaced by a value | Variables the process in the container sees |
| Values come from | Your shell, then the `.env` file next to `compose.yaml` | The `environment:` and `env_file:` keys of a service |
| When | When Compose reads the file | When the container starts |

### Interpolation syntax

| Syntax | Meaning |
| --- | --- |
| `${WEB_PORT}` | The value, or an empty string and a warning if it is not set |
| `${WEB_PORT:-8080}` | The value, or `8080` if it is not set or empty |
| `${POSTGRES_PASSWORD:?set it in .env}` | The value, or **stop with this error** if it is not set or empty |
| `$$` | A literal `$`, left for the container's shell to expand |

Use a default for values that have a safe one (ports, log levels), and `:?` for values that must never be guessed,
such as passwords. A stack that refuses to start is better than one that silently runs with an empty password.

A variable set in your shell **wins over** the `.env` file. `--env-file <file>` reads another file instead of `.env`.

### `.env` and `.env.example`

This is the pattern from the [Git lesson](../../01-containers/00-prerequisites/06-git-ignore-and-secrets.md), applied
to Compose: commit `.env.example` with fake values and comments, ignore `.env`, and copy one to the other on each
machine. The [shop stack](shop-stack/README.md) has its own `.gitignore` with `.env`.

> Variables are still readable with `docker inspect` and by every process in the container, as you saw in
> `01-containers`. That is acceptable with fake local values. Level `03` covers
> [Compose secrets](../03-advanced/01-secrets.md) for real ones.

## Example

From the shop stack folder, try to start the stack before creating `.env`:

```bash
cd ~/lele-docker/04-docker-compose/02-intermediate/shop-stack
docker compose up -d
```

```text
error while interpolating services.api.environment.POSTGRES_DB: required variable POSTGRES_DB is missing a value: set POSTGRES_DB in .env
...
```

Nothing was created: Compose checks the whole file first. Create `.env` and look at what Compose will use:

```bash
cp .env.example .env
docker compose config --environment | grep POSTGRES
```

```text
POSTGRES_DB=shop
POSTGRES_PASSWORD=change-me
POSTGRES_USER=shop
```

Change the password in `.env` with your editor. `WEB_PORT` is not set in `.env`, so the default applies. Override it from
the shell for one command:

```bash
WEB_PORT=9090 docker compose config | grep -A4 'ports:'
```

```text
    ports:
      - mode: ingress
        host_ip: 127.0.0.1
        target: 80
        published: "9090"
```

### `env_file:` for the container

`env_file:` loads a file into a **container's** environment. Values in `environment:` win over it:

```bash
mkdir -p ~/lele-practice/env-file && cd ~/lele-practice/env-file
printf 'GREETING=Hello from app.env\nSHOP_NAME=LeLe Shop\n' > app.env

cat > compose.yaml <<'YAML'
services:
  app:
    image: alpine:3.25
    env_file:
      - app.env
    environment:
      SHOP_NAME: LeLe Shop (from compose.yaml)
    command: ["sh", "-c", "echo \"$$GREETING, welcome to $$SHOP_NAME\""]
YAML

docker compose run --rm app
```

```text
Hello from app.env, welcome to LeLe Shop (from compose.yaml)
```

`$$GREETING` reached the container as `$GREETING`, and the container's shell expanded it. With a single `$`, Compose
would have tried to interpolate it from your shell and `.env`.

The shop stack does not use `env_file:`. It passes each variable explicitly with `${VAR:?}`, so that a missing value
stops Compose before any container starts, and every service receives only the variables it needs.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--configuration-with-env-files-and-interpolation).

## Further reading

- [Interpolation](https://docs.docker.com/reference/compose-file/interpolation/).
- [Set environment variables within a container](https://docs.docker.com/compose/how-tos/environment-variables/set-environment-variables/).
- [Environment variable precedence](https://docs.docker.com/compose/how-tos/environment-variables/envvars-precedence/).
