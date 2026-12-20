# Optional services with profiles

Real projects have services that not everyone needs every day: a database client, an admin UI, a mail catcher, a load
generator. **Profiles** keep them in the same `compose.yaml` without starting them by default.

## Learning objectives

- Assign a service to a profile and start it only when needed.
- Run a one-off tool service with `docker compose run`.
- Remove containers of inactive profiles.

## Explanation

A service with `profiles:` belongs only to those profiles. A service without `profiles:` is always active.

```yaml
psql:
  image: postgres:18-alpine
  profiles:
    - tools
```

| Command | Effect on `psql` |
| --- | --- |
| `docker compose up -d` | Ignored |
| `docker compose --profile tools up -d` | Started with the other services |
| `COMPOSE_PROFILES=tools docker compose up -d` | The same, with an environment variable (also works from `.env`) |
| `docker compose run --rm psql ...` | Started: naming a service explicitly activates its profile |
| `docker compose down` | **Not removed**: inactive profiles are invisible to the command |
| `docker compose --profile "*" down` | Removed, together with every other profile |

The `psql` service of the shop stack is a tool, not a long-running service: its command exits when there is no
terminal. So use it with `run`, which gives it a terminal and removes it afterwards. Its `PG*` variables connect it to
`db` without any flags.

Good candidates for profiles: debugging tools, admin UIs, test data generators, and expensive services such as a
search engine that only some developers need. Poor candidates: anything the application needs to work. If the
application breaks without it, it is not optional.

## Example

```bash
cd ~/lele-docker/04-docker-compose/02-intermediate/shop-stack
docker compose config --services
docker compose --profile tools config --services
```

```text
db
api
web
db
api
psql
web
```

Run a query with the tool, without installing anything on your machine:

```bash
docker compose up -d --wait
docker compose run --rm psql psql -c "select name, price from products order by price;"
```

```text
       name        | price
-------------------+-------
 LeLe sticker pack |  4.50
 LeLe mug          | 12.90
 LeLe hoodie       | 49.00
(3 rows)
```

Without `-c`, `docker compose run --rm psql` opens an interactive `psql` prompt. Type `\q` to leave.

### The cleanup trap

Start the stack **with** the profile, then stop it **without** it:

```bash
docker compose --profile tools up -d
docker compose down
docker ps -a --format '{{.Names}} {{.Status}}'
```

```text
shop-psql-1 Exited (0) 6 seconds ago
```

`down` did not see `psql`, so its container was left behind. Remove everything, whatever the profile:

```bash
docker compose --profile "*" down
```

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--optional-services-with-profiles).

## Further reading

- [Using profiles with Compose](https://docs.docker.com/compose/how-tos/profiles/).
- [Compose file reference: `profiles`](https://docs.docker.com/reference/compose-file/services/#profiles).
