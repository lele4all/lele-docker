# Inspecting containers

`docker inspect` returns everything Docker knows about a container: its configuration, state, network, mounts, and
limits. With a format template you can pull out exactly the value you need, in a terminal or in a script.

## Learning objectives

- Read the output of `docker inspect` and find the main sections.
- Extract values with `--format` and Go templates.
- Use `docker port`, `docker top`, and `docker diff` for quick answers.

## Explanation

`docker inspect <name>` prints a JSON document. The sections you will use most:

| Section | Holds |
| --- | --- |
| `State` | Status, start time, exit code, `OOMKilled`, health |
| `Config` | Image, command, environment variables, labels: what the container was asked to run |
| `HostConfig` | Port bindings, restart policy, resource limits, mounts: how Docker runs it |
| `NetworkSettings` | Networks and IP addresses |
| `Mounts` | Volumes and bind mounts |

`--format` takes a [Go template](https://docs.docker.com/engine/cli/formatting/). Fields are paths that start with a dot:

| Template | Prints |
| --- | --- |
| `{{.State.Status}}` | One value |
| `{{json .Config.Cmd}}` | A value as JSON |
| `{{range .Config.Env}}{{println .}}{{end}}` | One list item per line |

The same templates work with `docker ps --format` and `docker image ls --format`.

Three shortcuts answer common questions without reading JSON:

| Command | Answers |
| --- | --- |
| `docker port <name>` | Which host ports reach this container? |
| `docker top <name>` | Which processes run in it, as seen from the host? |
| `docker diff <name>` | Which files changed compared with the image? `A` added, `C` changed, `D` deleted |

## Example

```bash
docker run -d --name web -p 8080:80 -e SHOP_ENV=dev nginx:1.30-alpine
docker inspect web | head -12
```

```text
[
    {
        "Id": "8648956b4af1c0e9f242eae8ed27286eeeee8170dc238fa66f1fc0229d7f472f",
        "Created": "2026-12-20T02:47:39.813223057Z",
        "Path": "/docker-entrypoint.sh",
        "Args": [
            "nginx",
            "-g",
            "daemon off;"
        ],
        "State": {
            "Status": "running",
```

Pick single values:

```bash
docker inspect web --format '{{.State.Status}} since {{.State.StartedAt}}'
docker inspect web --format '{{.NetworkSettings.Networks.bridge.IPAddress}}'
docker inspect web --format '{{json .HostConfig.PortBindings}}'
docker port web
```

```text
running since 2026-12-20T02:47:39.828466546Z
172.17.0.2
{"80/tcp":[{"HostIp":"","HostPort":"8080"}]}
80/tcp -> 0.0.0.0:8080
```

See the processes from the host's point of view:

```bash
docker top web
```

```text
UID     PID     PPID    C   STIME   TTY   TIME       CMD
root    8967    8942    1   02:47   ?     00:00:00   nginx: master process nginx -g daemon off;
redis   9009    8967    0   02:47   ?     00:00:00   nginx: worker process
```

The PIDs are host PIDs, not the `1` the container sees. And the workers show the user `redis`, not `nginx`: inside the
container nginx runs as user ID 101, and on this host ID 101 happens to be named `redis`. Containers share user IDs
with the host unless you configure otherwise. This is why running containers as root matters, a topic of
`02-images` and `05-container-security`.

Find what changed inside the container:

```bash
docker exec web sh -c 'echo test > /tmp/note.txt'
docker diff web
```

```text
C /run
A /run/nginx.pid
C /tmp
A /tmp/note.txt
...
```

These changes live only in the container's writable layer and disappear with it:

```bash
docker rm -f web
```

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--inspecting-containers).

## Further reading

- [`docker container inspect` reference](https://docs.docker.com/reference/cli/docker/container/inspect/).
- [Format command and log output](https://docs.docker.com/engine/cli/formatting/), Docker Docs.
