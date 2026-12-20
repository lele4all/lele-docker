# Dockerfile instructions you will use every day

Lesson 1 used five instructions. This lesson adds the ones you meet in almost every real Dockerfile: `ARG`, `ENV`,
`LABEL`, and `ENTRYPOINT`, and explains why the form you write `CMD` in matters.

## Learning objectives

- Choose between `ARG` (build time) and `ENV` (runtime).
- Add metadata to an image with `LABEL`.
- Combine `ENTRYPOINT` and `CMD`, and override each one with `docker run`.
- Explain the difference between the exec form and the shell form, and always use the exec form.

## Explanation

| Instruction | When it applies | Typical use |
| --- | --- | --- |
| `ARG name=default` | Only while building. Set with `docker build --build-arg name=value` | Versions, build options |
| `ENV name=value` | While building **and** in every container. Override with `docker run -e` | Configuration the application reads |
| `LABEL key="value"` | Stored in the image metadata | Title, version, source repository |
| `ENTRYPOINT [...]` | The executable the container always runs | `["python", "greet.py"]` |
| `CMD [...]` | Default arguments (or the default command when there is no `ENTRYPOINT`) | `["World"]` |

Never put secrets in `ARG` or `ENV`: their values are saved in the image and anyone with the image can read them with
`docker image inspect` or `docker history`.

**ENTRYPOINT and CMD together.** Docker runs `ENTRYPOINT` followed by `CMD`. Arguments after the image name in
`docker run` **replace `CMD`**; `--entrypoint` replaces `ENTRYPOINT`.

| You run | The container runs |
| --- | --- |
| `docker run greeter:0.1.0` | `python greet.py World` |
| `docker run greeter:0.1.0 Ada Linus` | `python greet.py Ada Linus` |
| `docker run --entrypoint python greeter:0.1.0 --version` | `python --version` |

**Exec form and shell form.** `CMD ["python", "app.py"]` (a JSON array) is the **exec form**: Docker starts `python`
directly and it becomes PID 1. `CMD python app.py` is the **shell form**: Docker runs `/bin/sh -c "python app.py"`, so
the shell is PID 1 and does not forward `SIGTERM` to your application. You saw the consequences in
[PID 1 and signals](../../01-containers/03-advanced/01-pid-1-and-signals.md). Use the exec form for `CMD` and
`ENTRYPOINT`; hadolint warns when you do not.

## Example

The [`examples/greeter`](examples/greeter/) application prints a greeting. The names come from its arguments and the
language from the `GREETING_LANGUAGE` environment variable. Its [Dockerfile](examples/greeter/Dockerfile):

```dockerfile
FROM python:3.15-slim

# Build-time variable: set with --build-arg APP_VERSION=... (default below).
ARG APP_VERSION=0.1.0

# Metadata stored in the image, readable with docker image inspect.
LABEL org.opencontainers.image.title="greeter" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.source="https://github.com/lele4all/lele-docker"

# Runtime variables: visible to the application, can be overridden with docker run -e.
ENV APP_VERSION=${APP_VERSION} \
    GREETING_LANGUAGE=en

WORKDIR /app
COPY greet.py .

# ENTRYPOINT is the fixed executable; CMD holds default arguments that docker run can replace.
ENTRYPOINT ["python", "greet.py"]
CMD ["World"]
```

`ARG` values disappear after the build, so the Dockerfile copies `APP_VERSION` into an `ENV` for the application to
read. The labels use the standard [OCI annotation](https://github.com/opencontainers/image-spec/blob/main/annotations.md)
keys, which registries and scanners understand.

Build and run it in different ways:

```bash
cd 02-images/01-beginner/examples/greeter
docker build -t greeter:0.1.0 .
docker run --rm greeter:0.1.0
docker run --rm greeter:0.1.0 Ada Linus
docker run --rm -e GREETING_LANGUAGE=pt greeter:0.1.0 Ana
docker run --rm --entrypoint python greeter:0.1.0 --version
```

```text
Hello, World! (image version 0.1.0)
Hello, Ada and Linus! (image version 0.1.0)
Olá, Ana! (image version 0.1.0)
Python 3.15.3
```

Build another version with a build argument and read the image's metadata:

```bash
docker build --build-arg APP_VERSION=0.2.0 -t greeter:0.2.0 .
docker run --rm greeter:0.2.0
docker image inspect -f '{{json .Config.Labels}}' greeter:0.2.0
docker image inspect -f 'entrypoint={{json .Config.Entrypoint}} cmd={{json .Config.Cmd}}' greeter:0.2.0
```

```text
Hello, World! (image version 0.2.0)
{"org.opencontainers.image.source":"https://github.com/lele4all/lele-docker","org.opencontainers.image.title":"greeter","org.opencontainers.image.version":"0.2.0"}
entrypoint=["python","greet.py"] cmd=["World"]
```

### The shell form, observed

In an empty folder outside the repository, copy [`examples/hello-web/app.py`](examples/hello-web/app.py) and write
this Dockerfile, which uses the shell form:

```dockerfile
FROM python:3.15-slim
WORKDIR /app
COPY app.py .
CMD python app.py
```

```bash
docker build -t shell-form:demo .
docker run -d --name sf shell-form:demo
docker top sf -o pid,args
time docker stop sf
docker inspect -f '{{.State.ExitCode}}' sf
```

```text
PID                 COMMAND
10029               /bin/sh -c python app.py
10044               python app.py

real    0m10.124s
137
```

The shell is the first process (`docker top` shows host PIDs, but the first line is the container's PID 1). It ignored
`SIGTERM`, so after 10 seconds Docker sent `SIGKILL` (exit code 137), and the application's clean shutdown never ran.
The exec-form image from lesson 1 stops at once. hadolint catches the mistake:

```bash
docker run --rm -i hadolint/hadolint:v2.17.0 hadolint - < Dockerfile
```

```text
-:4 DL3025 warning: Use arguments JSON notation for CMD and ENTRYPOINT arguments
```

Clean up:

```bash
docker rm sf
docker image rm shell-form:demo greeter:0.1.0 greeter:0.2.0
```

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--dockerfile-instructions).

## Further reading

- [Dockerfile reference: ENTRYPOINT](https://docs.docker.com/reference/dockerfile/#entrypoint) and how it
  [interacts with CMD](https://docs.docker.com/reference/dockerfile/#understand-how-cmd-and-entrypoint-interact).
- [Dockerfile reference: ARG](https://docs.docker.com/reference/dockerfile/#arg) and
  [ENV](https://docs.docker.com/reference/dockerfile/#env).
- [hadolint rules](https://github.com/hadolint/hadolint#rules).
