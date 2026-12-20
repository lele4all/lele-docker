# Check your Compose setup

Docker Compose is a Docker CLI plugin. If you installed Docker following
[the installation lesson](../../01-containers/00-prerequisites/07-install-docker.md), you already have it.

## Learning objectives

- Check the installed Compose version.
- Explain the difference between `docker compose` (v2 and later) and the retired `docker-compose` (v1).
- Know which file names Compose looks for.

## Explanation

Compose reads a file that describes **services** (containers), and the **networks** and **volumes** they use, then
creates everything with one command. It talks to the same Docker Engine you used with `docker run`: there is no
separate server.

### `docker compose`, not `docker-compose`

| Command | What it is | Status |
| --- | --- | --- |
| `docker-compose` | Compose v1, a separate Python program | Retired in 2023, no longer updated |
| `docker compose` | Compose v2 and later, a Go plugin of the Docker CLI | Current: LeLe uses v5 |

Many blog posts and old projects still show `docker-compose` with a hyphen. Read them as `docker compose`: the
commands and the file format are the same, with small differences in output and container names. Never install v1
to follow an old tutorial.

### File names

In the current folder, Compose looks for `compose.yaml` first. It also accepts `compose.yml`, and the older
`docker-compose.yaml` and `docker-compose.yml`. LeLe always uses **`compose.yaml`**, the name the
[Compose Specification](https://compose-spec.io/) recommends.

## Example

```bash
docker compose version
```

```text
Docker Compose version v5.7.1
```

Any `v5.x` is fine. If you get `docker: unknown command: docker compose`, the plugin is missing: on Linux install the
`docker-compose-plugin` package from Docker's repository, the same way you installed the engine. Docker Desktop
includes it.

The old command should not exist on a fresh installation:

```bash
docker-compose --version
echo $?
```

```text
docker-compose: command not found
127
```

Exit code `127` means "command not found", as you saw in `01-containers`.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--check-your-setup).

## Further reading

- [Docker Compose overview](https://docs.docker.com/compose/).
- [Install the Docker Compose plugin](https://docs.docker.com/compose/install/linux/).
- [Migrate to Compose v2](https://docs.docker.com/compose/releases/migrate/): the differences from v1.
