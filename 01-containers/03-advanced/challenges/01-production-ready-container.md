# Challenge: a production-ready container

The LeLe Shop team runs a small "price updater" job on a single server. Today it is started like this:

```bash
docker run -d --name price-updater alpine:3.25 sh -c '
  echo "price updater started"
  while true; do
    echo "$(date -u +%T) updated 120 prices"
    sleep 5
  done'
```

Operations reported three problems:

1. Every deployment waits 10 seconds for the old container to stop, and the job sometimes stops in the middle of an update.
2. After a few months, the server's disk filled up with logs.
3. Once the job hung without printing anything, and nobody noticed for two days because `docker ps` showed `Up`.

## Requirements

Write a new `docker run` command (a `sh -c` script is fine) that:

- Stops in less than 2 seconds on `docker stop`, prints `shutting down after the current update` and exits with `0`.
  It must never stop in the middle of an update.
- Keeps at most 30 MB of logs, using the driver of your choice.
- Has a health check that becomes `unhealthy` within 30 seconds when the job stops making progress. Hint: the job can
  record the time of its last successful update in a file, and the check can compare it with the current time.
- Restarts automatically after a crash or a reboot, but not after a manual stop.

Then write a short note for the operations team (5–10 lines) explaining each change and what still needs a person or
another tool, for example who reacts when the container becomes `unhealthy`.

## Acceptance criteria

- `time docker stop price-updater` takes less than 2 seconds and the logs end with the shutdown message.
- `docker inspect` shows the logging driver and options, the health check, and the restart policy.
- Simulating a hang (for example `docker kill --signal SIGSTOP price-updater`, then `SIGCONT` to resume) turns the
  container `unhealthy` within 30 seconds, and healthy again after it resumes.
- The note names at least one limitation of Docker health checks on a single host.

No solution is provided. Share your solution in
[Discussions](https://github.com/lele4all/lele-playground/discussions) if you want feedback.
