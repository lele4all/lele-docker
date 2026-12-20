# Step 2 — A naive Dockerfile, measured

Before optimizing, write the Dockerfile most people write first, and **measure** it. Numbers turn "best practices"
into decisions you can defend.

Applies: [your first Dockerfile](../../../../02-images/01-beginner/01-first-dockerfile.md) and
[layers](../../../../02-images/01-beginner/02-layers.md).

## Goal

A working image of the catalog service, plus four measurements: size, build time, rebuild time after a code change,
and what ended up inside.

## Write it

Work on a copy, so the real project stays untouched. The naive version has no `.dockerignore`:

```bash
cp -r ~/lele-docker/04-docker-compose/02-intermediate/guided-project/catalog-service ~/lele-practice/catalog-naive
cd ~/lele-practice/catalog-naive
cp .env.example .env
rm .dockerignore

cat > Dockerfile <<'DOCKERFILE'
FROM python:3.15
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt -r requirements-dev.txt
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
DOCKERFILE
```

It looks reasonable, and it works.

## Measure it

```bash
time docker build -q -t catalog-naive:1 .
docker image ls catalog-naive
```

```text
real    0m20.414s
IMAGE             ID             DISK USAGE   CONTENT SIZE
catalog-naive:1   93193620c666       1.74GB          452MB
```

Look inside:

```bash
docker run --rm catalog-naive:1 sh -c 'id; ls -a; grep PASSWORD .env'
```

```text
uid=0(root) gid=0(root) groups=0(root)
.
..
.env
.env.example
...
tests
POSTGRES_PASSWORD=change-me
```

Change one line of application code and rebuild:

```bash
echo "# a code change" >> app/main.py
time docker build --progress=plain -t catalog-naive:2 . 2>&1 | grep -E 'COPY|RUN pip|CACHED|DONE'
```

```text
#7 [3/4] COPY . .
#7 DONE 0.0s
#8 [4/4] RUN pip install -r requirements.txt -r requirements-dev.txt
#8 DONE 7.5s
...
real    0m11.100s
```

Your times depend on your machine and network. The ratios are what matter.

## What is wrong

Write down each problem before you read on. You will fix every one in step 3.

| Measurement | Problem | Why it matters |
| --- | --- | --- |
| 1.74 GB | The full `python` image ships compilers and headers the service never uses | Slow pulls, more storage, and every extra package is a potential vulnerability |
| `uid=0(root)` | The service runs as root | A bug in the application becomes root inside the container |
| `.env` in the image | `COPY . .` copied the password file | Anyone who can pull the image can read the secret, forever, even after it is "deleted" in a later layer |
| `tests/` and pytest in the image | Development tools ship to production | Larger image and attack surface |
| 11 s rebuild for one line | `COPY . .` before `pip install` invalidates the dependency layer on every change | Slow feedback, slow CI |
| No `HEALTHCHECK` | Docker cannot tell a running process from a working service | Compose and orchestrators cannot wait for it or replace it |

Clean up:

```bash
docker image rm catalog-naive:1 catalog-naive:2
```

Next: [Step 3 — A production-ready image](03-a-production-ready-image.md).
