# Build cache and instruction order

In [Images are layers](../01-beginner/02-layers.md) you saw that a changed step runs again, and so does every step after
it. This lesson turns that rule into the most useful Dockerfile habit: **put what changes least at the top**.

## Learning objectives

- Explain what Docker compares to decide whether a step can use the cache.
- Order instructions so that code changes do not reinstall dependencies.
- Recognize steps whose cache can hide outdated results.

## Explanation

For each instruction, Docker looks for a previous result built **from the same parent layer**:

| Instruction | Reused when |
| --- | --- |
| `COPY`, `ADD` | The content (checksums) of the copied files is the same. File dates do not matter |
| `RUN` | The command text is the same. Docker does **not** check if the command's result would change |
| `ENV`, `ARG`, `LABEL`, ... | The values are the same. A changed `ARG` invalidates the `RUN` steps that follow it |

A miss on one step invalidates **every step below it**. So the order of instructions decides how much work a small
change costs:

```mermaid
flowchart TB
    subgraph naive["Naive order"]
        direction TB
        n1["FROM python:3.15-slim"] --> n2["COPY . ."] --> n3["RUN pip install ..."]
    end
    subgraph ordered["Dependencies first"]
        direction TB
        o1["FROM python:3.15-slim"] --> o2["COPY requirements.txt ."] --> o3["RUN pip install ..."] --> o4["COPY app/ app/"]
    end
    change(["You edit app/main.py"]) -. "invalidates COPY . . and pip install" .-> n2
    change -. "invalidates only COPY app/" .-> o4
```

Dependencies change rarely; your code changes all the time. Copy the dependency list, install, and only then copy the
code.

Because `RUN` is cached by its text, a step like `RUN apt-get update` can reuse a result that is weeks old. Pin
versions in your dependency files, and rebuild without the cache (`docker build --no-cache`) when you want fresh base
packages, for example in a scheduled CI job.

## Example

The application is [`examples/catalog-api`](examples/catalog-api/): a FastAPI service with an
[`app/`](examples/catalog-api/app/main.py) package and a [`requirements.txt`](examples/catalog-api/requirements.txt)
that pins FastAPI and Uvicorn. Copy `app/` and `requirements.txt` to an empty folder and write two Dockerfiles:

```dockerfile
# Dockerfile.naive
FROM python:3.15-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```dockerfile
# Dockerfile.ordered
FROM python:3.15-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ app/
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

`--no-cache-dir` stops pip from keeping its download cache in the layer; hadolint asks for it (rule `DL3042`).

Build both once, so the cache is warm:

```bash
docker build -f Dockerfile.naive -t catalog-api:naive .
docker build -f Dockerfile.ordered -t catalog-api:ordered .
```

Now change one product name in `app/main.py` and build both again with `--progress=plain`, which prints every step:

```bash
docker build --progress=plain -f Dockerfile.naive -t catalog-api:naive .
docker build --progress=plain -f Dockerfile.ordered -t catalog-api:ordered .
```

What the two builds did after the one-line change:

| Step | Naive | Ordered |
| --- | --- | --- |
| `WORKDIR /app` | `CACHED` | `CACHED` |
| `COPY . .` / `COPY requirements.txt .` | ran | `CACHED` |
| `RUN pip install ...` | ran (5.6 s, downloads 14 packages) | `CACHED` |
| `COPY app/ app/` | | ran |
| Whole build | about 7.3 s | about 0.7 s |

The times come from a machine with a fast network. With more dependencies, or packages that compile, the naive order
costs minutes on every code change, on your laptop and in CI.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--build-cache).

## Further reading

- [Optimize cache usage in builds](https://docs.docker.com/build/cache/optimize/).
- [Build cache invalidation](https://docs.docker.com/build/cache/invalidation/).
