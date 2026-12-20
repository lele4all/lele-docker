# Exercises — 02 Intermediate

One exercise per lesson. Try each one before you open the solution.

## Exercise 1 — Environment variables

Lesson: [Configuration with environment variables](../01-environment-variables.md)

1. In `~/lele-practice/catalog-db`, create `.env.example` and `.env` for a PostgreSQL container with the user
   `catalog`, the database `catalog`, and a fake password.
2. Start `postgres:18-alpine` as `catalog-db` from the `.env` file.
3. Connect with `psql` **as the `catalog` user** and print the current user and database.
4. Which file would you commit, and which line would you add to `.gitignore`?

<details>
<summary>Solution</summary>

```bash
mkdir -p ~/lele-practice/catalog-db && cd ~/lele-practice/catalog-db
printf 'POSTGRES_USER=catalog\nPOSTGRES_DB=catalog\nPOSTGRES_PASSWORD=change-me\n' > .env.example
printf 'POSTGRES_USER=catalog\nPOSTGRES_DB=catalog\nPOSTGRES_PASSWORD=not-a-real-password\n' > .env

docker run -d --name catalog-db --env-file .env postgres:18-alpine
docker exec catalog-db psql -U catalog -d catalog -c "select current_user, current_database();"
```

```text
 current_user | current_database
--------------+------------------
 catalog      | catalog
(1 row)
```

Commit `.env.example`; add `.env` to `.gitignore`. Clean up with `docker rm -f -v catalog-db`.

</details>

## Exercise 2 — Restart policies

Lesson: [Restart policies](../02-restart-policies.md)

For each case, choose a restart policy and explain why:

1. A database you use every day for local development, which should come back after you reboot.
2. A nightly job that imports a file. If it fails it should retry twice, then stop so someone can look at it.
3. A one-off command to check a configuration file.

Then prove case 2: run `alpine:3.25 sh -c 'exit 2'` with your policy and show the restart count.

<details>
<summary>Solution</summary>

1. `unless-stopped`: restarted after a crash or a reboot, but if you stop it on purpose it stays stopped.
2. `on-failure:2`: retries only on a non-zero exit code, and at most twice.
3. No policy, with `--rm`: the container should run once and disappear. The two options cannot be combined anyway.

```bash
docker run -d --name import-job --restart on-failure:2 alpine:3.25 sh -c 'exit 2'
sleep 5
docker inspect import-job --format 'restarts={{.RestartCount}} exit={{.State.ExitCode}}'   # restarts=2 exit=2
docker rm import-job
```

</details>

## Exercise 3 — Resource limits

Lesson: [Resource limits](../03-resource-limits.md)

1. Run `postgres:18-alpine` as `limited-db` with a memory limit of 256 MB, no swap, half a CPU, and at most 100 processes.
2. Check the memory limit with `docker stats --no-stream`.
3. Print the three limits with one `docker inspect --format` command.
4. A container keeps restarting and `docker inspect` shows `OOMKilled: true`. Name two possible causes and what you would do.

<details>
<summary>Solution</summary>

```bash
docker run -d --name limited-db \
  --memory 256m --memory-swap 256m --cpus 0.5 --pids-limit 100 \
  -e POSTGRES_PASSWORD=not-a-real-password postgres:18-alpine

docker stats --no-stream --format '{{.Name}} {{.MemUsage}}' limited-db   # limited-db 35.35MiB / 256MiB
docker inspect limited-db \
  --format 'memory={{.HostConfig.Memory}} cpus={{.HostConfig.NanoCpus}} pids={{.HostConfig.PidsLimit}}'
```

```text
memory=268435456 cpus=500000000 pids=100
```

Memory is in bytes (256 × 1024 × 1024) and CPU in billionths of a CPU.

Possible causes of `OOMKilled`:

- The limit is too low for normal use: measure with `docker stats` under load and raise it with headroom.
- The application has a memory leak: usage grows until it is killed, whatever the limit. Raising the limit only
  delays the crash; fix the leak.

Clean up with `docker rm -f -v limited-db`.

</details>

## Exercise 4 — Inspecting containers

Lesson: [Inspecting containers](../04-inspecting-containers.md)

Start `docker run -d --name web -p 8080:80 --restart unless-stopped --memory 128m nginx:1.30-alpine`, then answer
each question with **one** command:

1. What is the container's restart policy?
2. What is its memory limit in bytes?
3. What is the full command it runs (entrypoint and command)?
4. Print `name -> status` for **all** containers, one per line.

<details>
<summary>Solution</summary>

```bash
docker inspect web --format '{{.HostConfig.RestartPolicy.Name}}'               # unless-stopped
docker inspect web --format '{{.HostConfig.Memory}}'                           # 134217728
docker inspect web --format '{{.Path}} {{join .Args " "}}'                     # /docker-entrypoint.sh nginx -g daemon off;
docker ps -a --format '{{.Names}} -> {{.Status}}'                              # web -> Up 5 seconds
docker rm -f web
```

`.Path` and `.Args` are what actually runs. `.Config.Entrypoint` and `.Config.Cmd` show the same thing split the way the
image defines it, a difference explained in `02-images`.

</details>

## Exercise 5 — Cleaning up

Lesson: [Cleaning up](../05-cleaning-up.md)

1. Run `docker system df`. Which type takes the most reclaimable space on your machine?
2. Remove only stopped containers older than one hour.
3. Your teammate runs `docker system prune -a --volumes -f` "to save space" on a shared development server. What can go wrong?

<details>
<summary>Solution</summary>

```bash
docker system df
docker container prune --filter "until=1h" -f
```

On a shared server that command deletes every stopped container, every image no running container uses (everyone must
download or rebuild them again), and every unused anonymous volume, which may hold someone's database data. Stopped is
not the same as unwanted. List first (`docker ps -a`, `docker volume ls`), prune with filters, and agree on a cleanup
policy with the team.

</details>
