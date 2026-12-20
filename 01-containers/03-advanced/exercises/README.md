# Exercises — 03 Advanced

One exercise per lesson. Try each one before you open the solution.

## Exercise 1 — PID 1 and signals

Lesson: [PID 1 and signals](../01-pid-1-and-signals.md)

1. Run `alpine:3.25` with the command `tail -f /dev/null` (a common "keep the container alive" trick). Time
   `docker stop` and read the exit code.
2. Fix it **without changing the command**, and time it again.
3. Explain both exit codes.
4. A teammate says: "`--init` makes my Java service shut down gracefully." Is that right?

<details>
<summary>Solution</summary>

```bash
docker run -d --name tailer alpine:3.25 tail -f /dev/null
time docker stop tailer                                   # real 0m10.1s
docker inspect tailer --format '{{.State.ExitCode}}'      # 137
docker rm tailer

docker run -d --init --name tailer alpine:3.25 tail -f /dev/null
time docker stop tailer                                   # real 0m0.1s
docker inspect tailer --format '{{.State.ExitCode}}'      # 143
docker rm tailer
```

`tail` has no `SIGTERM` handler. As PID 1 the signal is ignored, so Docker kills it after 10 seconds: 128 + 9 = `137`.
With `--init`, `tail` is a normal child process, the default action terminates it, and the exit code reports
`SIGTERM`: 128 + 15 = `143`.

Not quite. `--init` makes sure the signal **reaches** the service and that zombies are reaped. Whether the service then
finishes its requests and closes connections depends on its own shutdown code. A JVM runs its shutdown hooks on
`SIGTERM`, so it helps there, but the application must register them.

</details>

## Exercise 2 — Graceful shutdown

Lesson: [Graceful shutdown](../02-graceful-shutdown.md)

1. This command writes a custom home page and starts nginx. Measure how long `docker stop` takes, then fix it with
   one word:

   ```bash
   docker run -d --name site -p 8090:80 nginx:1.30-alpine \
     sh -c 'echo "<h1>LeLe Shop</h1>" > /usr/share/nginx/html/index.html; nginx -g "daemon off;"; echo bye'
   ```

2. Write a container command for `alpine:3.25` that prints `working`, waits for work, and on `SIGTERM` prints
   `saving state`, takes one second to save, prints `state saved`, and exits with `0`. `docker stop` must take about
   one second, not ten.

<details>
<summary>Solution</summary>

1. The shell is PID 1 and does not forward the stop signal, so `docker stop` takes 10 seconds. Add `exec` (and drop
   the last command, which `exec` would never reach):

   ```bash
   docker rm -f site
   docker run -d --name site -p 8090:80 nginx:1.30-alpine \
     sh -c 'echo "<h1>LeLe Shop</h1>" > /usr/share/nginx/html/index.html; exec nginx -g "daemon off;"'
   curl -s http://localhost:8090                         # <h1>LeLe Shop</h1>
   time docker stop site                                 # real 0m0.2s
   docker rm site
   ```

2. Run the waiting command in the background and `wait`, so the trap runs at once:

   ```bash
   docker run -d --name saver alpine:3.25 sh -c '
     trap "echo saving state; sleep 1; echo state saved; exit 0" TERM
     echo working
     sleep 600 & wait $!'
   time docker stop saver                                # real 0m1.1s
   docker logs saver                                     # working, saving state, state saved
   docker inspect saver --format '{{.State.ExitCode}}'   # 0
   docker rm saver
   ```

</details>

## Exercise 3 — Logging drivers

Lesson: [Logging drivers and log rotation](../03-logging-drivers.md)

1. Run nginx as `shop-web` with the `local` driver, files of at most 5 MB, and at most 4 files. Prove the configuration
   with `docker inspect`.
2. What is the most disk space this container's logs can use?
3. You manage a server where 40 containers already run with the default `json-file` driver and no options. You add
   rotation to `daemon.json` and restart the Engine. Which containers are protected now?

<details>
<summary>Solution</summary>

```bash
docker run -d --name shop-web --log-driver local --log-opt max-size=5m --log-opt max-file=4 nginx:1.30-alpine
docker inspect shop-web --format '{{.HostConfig.LogConfig.Type}} {{json .HostConfig.LogConfig.Config}}'
# local {"max-file":"4","max-size":"5m"}
docker rm -f shop-web
```

About 4 × 5 MB = 20 MB.

Only containers **created** after the change. The 40 existing containers keep the logging configuration they were
created with, so they must be recreated (for example with `docker compose up -d --force-recreate`, or a new
`docker run`) to get rotation.

</details>

## Exercise 4 — Health checks

Lesson: [Health checks at runtime](../04-health-checks.md)

1. Run `postgres:18-alpine` as `shop-db` with a health check that uses `pg_isready -U postgres`, every 2 seconds,
   5 retries, and a 10-second start period.
2. Watch the status change from `starting` to `healthy`, and print the output of the last check.
3. Your teammate proposes a health check for the web container that also queries the database. Give one reason for and
   one against.

<details>
<summary>Solution</summary>

```bash
docker run -d --name shop-db -e POSTGRES_PASSWORD=not-a-real-password \
  --health-cmd 'pg_isready -U postgres' \
  --health-interval 2s --health-retries 5 --health-start-period 10s \
  postgres:18-alpine
docker ps --format '{{.Names}} {{.Status}}'      # shop-db Up Less than a second (health: starting)
sleep 6
docker ps --format '{{.Names}} {{.Status}}'      # shop-db Up 6 seconds (healthy)
docker inspect shop-db --format '{{range .State.Health.Log}}{{.ExitCode}} {{.Output}}{{end}}' | tail -2
# 0 /run/postgresql:5432 - accepting connections
docker rm -f -v shop-db
```

For: the web container cannot serve real pages without the database, so "healthy" would be more honest.
Against: when the database fails, every web container turns unhealthy at the same time. Anything that acts on health
(a load balancer, an orchestrator restarting containers) then removes or restarts all of them, which cannot fix the
database and makes recovery harder. Keep the health check about the container itself, and monitor dependencies
separately.

</details>
