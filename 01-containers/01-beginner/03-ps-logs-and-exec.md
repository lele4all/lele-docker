# Looking inside: `ps`, `logs`, and `exec`

A container in the background is a black box until you know three commands: `docker ps` to see it,
`docker logs` to read what it prints, and `docker exec` to run a command inside it. Together they solve most
"why is my container not working?" questions.

## Learning objectives

- List running and stopped containers, and format the list.
- Read and follow a container's logs.
- Run commands and open a shell inside a running container.

## Explanation

| Command | What it does |
| --- | --- |
| `docker ps` | List running containers |
| `docker ps -a` | List all containers, including stopped ones |
| `docker logs <name>` | Print what the main process wrote to standard output and standard error |
| `docker logs -f <name>` | Follow the logs live. Stop following with `Ctrl+C`; the container keeps running |
| `docker logs --tail 20 <name>` | Only the last 20 lines |
| `docker exec <name> <command>` | Run a command inside a **running** container |
| `docker exec -it <name> sh` | Open an interactive shell inside it |

Containerized applications should write their logs to **standard output**, not to files. Docker then collects them,
and so do Kubernetes and cloud platforms later. The nginx image does this for you.

`docker exec` starts an **extra** process next to the main one. Leaving that shell does not stop the container.

## Example

Start nginx and send it a request:

```bash
docker run -d --name web -p 8080:80 nginx:1.30-alpine
curl -s http://localhost:8080 > /dev/null
docker ps
```

```text
CONTAINER ID   IMAGE               COMMAND                  CREATED         STATUS         PORTS                  NAMES
47faa4104155   nginx:1.30-alpine   "/docker-entrypoint.…"   2 seconds ago   Up 2 seconds   0.0.0.0:8080->80/tcp   web
```

Read the logs. The last line is your request:

```bash
docker logs --tail 1 web
```

```text
172.17.0.1 - - [20/Dec/2026:02:44:02 +0000] "GET / HTTP/1.1" 200 896 "-" "curl/8.5.0" "-"
```

Run commands inside the container:

```bash
docker exec web nginx -v
docker exec web ps
```

```text
nginx version: nginx/1.30.9
PID   USER     TIME  COMMAND
    1 root      0:00 nginx: master process nginx -g daemon off;
   20 nginx     0:00 nginx: worker process
   21 nginx     0:00 nginx: worker process
   36 root      0:00 ps
```

The nginx master is process 1: it is the container's main process. The number of worker processes depends on your CPUs.

Open a shell to explore, then leave it:

```bash
docker exec -it web sh
```

```text
/ # grep -m 1 listen /etc/nginx/conf.d/default.conf
    listen       80;
/ # exit
```

`docker ps` still shows `web` running. Clean up:

```bash
docker rm -f web
```

> **Debugging habit:** when a container misbehaves, run `docker ps -a` (is it running? what exit code?), then
> `docker logs` (what did it say?), then `docker exec` (what does it see inside?).

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--ps-logs-and-exec).

## Further reading

- [`docker container ls` reference](https://docs.docker.com/reference/cli/docker/container/ls/).
- [`docker container logs` reference](https://docs.docker.com/reference/cli/docker/container/logs/).
- [`docker container exec` reference](https://docs.docker.com/reference/cli/docker/container/exec/).
