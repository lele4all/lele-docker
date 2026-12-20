# The build context and `.dockerignore`

`docker build .` sends the whole folder to the builder before the first instruction runs. Everything in it can end up in
the image with one careless `COPY . .`, including local virtual environments, logs, and `.env` files with passwords.
A `.dockerignore` file decides what the builder never sees.

## Learning objectives

- Explain what the build context is and why its size matters.
- Write a `.dockerignore` file.
- Explain why secrets must stay out of the build context, and what to do with them instead.

## Explanation

`.dockerignore` sits next to the Dockerfile, at the root of the build context. It uses patterns like `.gitignore`:

| Pattern | Excludes |
| --- | --- |
| `.git` | The Git history (often the largest folder) |
| `.env` and `.env.*` | Local configuration and secrets |
| `!.env.example` | A `!` adds a file back: the example file with fake values is allowed |
| `**/__pycache__` | Matching folders at any depth |
| `*.log` | Files with that extension in the context root |

Excluded files are not sent, so `COPY` cannot copy them and changes to them never invalidate the cache.

Two ideas to remember:

- **Prefer explicit `COPY` instructions** (`COPY app/ app/`) over `COPY . .`. Use `.dockerignore` as a second line of
  defense, not the only one.
- **A secret that reaches a layer stays in the image**, even if a later instruction deletes it
  ([lesson](../01-beginner/02-layers.md#deleted-files-still-cost-space)). Pass configuration at runtime
  (`docker run -e` or `--env-file`). When a build really needs a secret, for example a token for a private package
  index, BuildKit secret mounts (`RUN --mount=type=secret`) make it available to one step without storing it.

## Example

Reuse the folder from [lesson 1](01-build-cache.md) with `Dockerfile.naive` (`COPY . .`). Simulate what a real project
folder contains: a local virtual environment and a `.env` file with an (obviously fake) password:

```bash
mkdir -p .venv
head -c 30000000 /dev/urandom > .venv/big.bin
echo 'DB_PASSWORD=not-a-real-password' > .env
docker build --progress=plain -f Dockerfile.naive -t catalog-api:naive . 2>&1 | grep 'transferring context'
docker run --rm catalog-api:naive ls -a
docker run --rm catalog-api:naive cat .env
docker image ls catalog-api:naive
```

```text
#4 transferring context: 30.01MB 0.1s done
.
..
.env
.venv
Dockerfile.naive
app
requirements.txt
DB_PASSWORD=not-a-real-password
IMAGE               ID             DISK USAGE   CONTENT SIZE   EXTRA
catalog-api:naive   0ba9a6769c92        285MB         84.6MB
```

The builder received 30 MB it did not need, and the password is now inside an image that you might push to a
registry. Add the [`.dockerignore`](examples/catalog-api/.dockerignore) from the catalog API example and build again:

```text
# Keep the build context small and free of secrets.
# Only what the Dockerfile copies is needed: requirements.txt, healthcheck.py, and app/.
.git
.env
.env.*
!.env.example
**/__pycache__
**/*.pyc
.venv/
.pytest_cache/
*.log
Dockerfile
.dockerignore
```

```bash
docker build --progress=plain -f Dockerfile.naive -t catalog-api:naive . 2>&1 | grep 'transferring context'
docker run --rm catalog-api:naive ls -a
docker image ls catalog-api:naive
```

```text
#4 transferring context: 159B done
.
..
Dockerfile.naive
app
requirements.txt
IMAGE               ID             DISK USAGE   CONTENT SIZE   EXTRA
catalog-api:naive   d5426263d2c6        225MB         54.6MB
```

159 bytes instead of 30 MB, no `.env`, and a 60 MB smaller image. `Dockerfile.naive` is still copied because the
pattern `Dockerfile` matches only that exact name. Excluding the Dockerfile does not break the build: Docker reads it
separately from the context.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--dockerignore).

## Further reading

- [`.dockerignore` files](https://docs.docker.com/build/concepts/context/#dockerignore-files).
- [Build secrets](https://docs.docker.com/build/building/secrets/).
