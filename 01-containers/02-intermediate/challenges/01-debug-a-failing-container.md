# Challenge: debug a failing container

A teammate shares this command to start the shop's local database. It does not work, and they are stuck.

```bash
docker run -d --name shop-db --restart always --memory 6m \
  -e POSTGRES_USER=shop -e POSTGRES_DB=shop \
  postgres:18-alpine
```

## Requirements

1. Find **every** reason this container does not become a working database, using only the commands from levels
   `01` and `02` (`ps`, `logs`, `inspect`, `stats`, `exec`). Do not search the internet for the answer first.
2. Write a corrected command that:
   - reads its configuration from an env file, with an `.env.example` you could commit,
   - restarts after a crash or a reboot, but stays stopped when stopped on purpose,
   - has a memory limit that you justify with a measurement,
   - leaves nothing behind when you remove it.
3. Write a short note (5–10 lines) for your teammate: what was wrong, how you found each problem, and the debugging
   steps they can reuse next time.

## Acceptance criteria

- `docker exec shop-db psql -U shop -d shop -c "select 1;"` succeeds.
- `docker inspect` shows your restart policy and memory limit.
- After `docker rm -f -v shop-db`, `docker ps -a` and `docker volume ls` show nothing left from this challenge.
- The note names the evidence (a log line, an exit code, an inspect field) for each problem.

No solution is provided. Share your note in
[Discussions](https://github.com/lele4all/lele-playground/discussions) if you want feedback.
