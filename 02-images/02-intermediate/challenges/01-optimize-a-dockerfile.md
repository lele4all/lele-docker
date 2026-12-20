# Challenge: optimize a Dockerfile

A LeLe Shop team wrote the Dockerfile below for their own copy of the catalog API (the code is the same as
[`examples/catalog-api`](../examples/catalog-api/), without the example's Dockerfile and `.dockerignore`). It works,
but the platform team rejected it in review.

```dockerfile
FROM python:3.15
COPY . /app
WORKDIR /app
RUN apt-get update
RUN apt-get install -y curl
RUN pip install -r requirements.txt
ENV DB_PASSWORD=not-a-real-password
EXPOSE 8000
HEALTHCHECK CMD curl -f http://localhost:8000/health || exit 1
CMD uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Their project folder also contains a `.venv/` folder, a `.env` file, and a `tests/` folder.

Review notes from the platform team:

1. "Every code change takes minutes to build in CI."
2. "The image is huge. Why does a web API ship a compiler?"
3. "I found a password with `docker image inspect`."
4. "It runs as root."
5. "`docker stop` always takes 10 seconds."
6. "hadolint reports several warnings."

## Requirements

Write a new `Dockerfile` and `.dockerignore` that address every note:

- Changing only files in `app/` must not reinstall the dependencies.
- The final image must not contain build tools, the `.venv/` folder, `.env`, or `tests/`.
- No secret in the image. The application must still be able to receive `DB_PASSWORD` at runtime.
- The container runs as a non-root user with a numeric ID and cannot modify its own code.
- `docker stop` takes less than 2 seconds.
- A health check that does not need `curl`.
- Every image is pinned by version tag.

Then write a short review reply (5–10 lines) that explains each change and its trade-off.

## Acceptance criteria

- `hadolint` v2.17.0 with this repository's [`.hadolint.yaml`](../../../.hadolint.yaml) reports no warnings.
- `docker image ls` shows a disk usage below 230 MB.
- `docker run --rm <image> id -u` prints a number other than `0`.
- `docker image inspect` shows no `DB_PASSWORD`, and `docker run -e DB_PASSWORD=...` still passes it to the
  application.
- After a one-line change in `app/main.py`, `docker build --progress=plain` shows the dependency installation step as
  `CACHED`.
- The container reaches `(healthy)` in `docker ps`, and `time docker stop` takes less than 2 seconds.

No solution is provided. Share your solution in
[Discussions](https://github.com/lele4all/lele-playground/discussions) if you want feedback.
