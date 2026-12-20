# Challenge: harden the shop web server

The LeLe Shop serves its static storefront with nginx on a single server. A security review found this command in the
deployment script:

```bash
docker run -d --name shop-web --privileged -p 8080:80 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v "$PWD/site:/usr/share/nginx/html" \
  nginx:1.30-alpine
```

The reviewer's notes: "Why is it privileged? Why does a web server need the Docker socket? Anyone who gets code
execution in nginx owns the server. And when did anyone last scan this image?"

## Requirements

Write a new `docker run` command and a short security note.

The command must:

- Serve the same `site` folder on port `8080`, with content that cannot be changed from inside the container.
- Run without `--privileged` and without the Docker socket.
- Drop all capabilities and add back only the ones nginx needs, and block privilege escalation.
- Use a read-only root file system, with size-limited `tmpfs` mounts only where nginx writes.
- Keep Docker's default seccomp profile, and limit memory and the number of processes
  ([resource limits](../../../01-containers/02-intermediate/03-resource-limits.md)).

Then scan the image with Trivy using the LeLe gate (`HIGH` and `CRITICAL` with a fix).

The note (10–15 lines) must explain each change in one line, summarize the scan result and what you would do about it,
and name at least two risks that remain after hardening.

**Stretch goal:** run nginx entirely as a non-root user, so that no capabilities are needed at all. You will need your
own nginx configuration: think about the PID file, the temporary paths, and the port.

## Acceptance criteria

- `curl http://localhost:8080` returns the storefront, and writing to `/usr/share/nginx/html` or `/etc` from
  `docker exec` fails.
- `docker inspect shop-web` shows `Privileged` as `false`, `CapDrop` with `ALL`, a short `CapAdd` list, `ReadonlyRootfs`
  as `true`, `no-new-privileges` in `SecurityOpt`, no `seccomp=unconfined`, and memory and PIDs limits.
- `docker diff shop-web` prints nothing after you have requested a few pages.
- The scan command uses `--exit-code`, and the note states whether the image passes the gate today.

No solution is provided. Share your solution in
[Discussions](https://github.com/lele4all/lele-playground/discussions) if you want feedback.
