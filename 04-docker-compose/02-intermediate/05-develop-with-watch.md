# Develop with `watch`

Edit, rebuild, restart, test: done by hand, that loop costs minutes per change. `docker compose watch` follows your
files and updates the running containers for you, so developing inside containers feels like developing locally.

## Learning objectives

- Configure `develop.watch` rules with the `sync`, `sync+restart`, and `rebuild` actions.
- Run a stack in watch mode and see each action happen.
- Choose `watch` or a bind mount for a development workflow.

## Explanation

`watch` rules live in the `develop` section of a service that has a `build:` key:

```yaml
api:
  build: ./api
  develop:
    watch:
      - path: ./api/app.py
        target: /app/app.py
        action: sync+restart
      - path: ./api/requirements.txt
        action: rebuild
```

| Action | What happens when a matching file changes | Use for |
| --- | --- | --- |
| `sync` | The file is copied into the running container | Code that the runtime reloads by itself (many frameworks have a reload mode) |
| `sync+restart` | Copied, then the container is restarted | Code read once at startup, such as the shop API |
| `sync+exec` | Copied, then a command runs in the container | Clearing a cache, reloading a process |
| `rebuild` | The image is rebuilt and the container recreated | Dependencies and the Dockerfile itself |

`path` is relative to the Compose file and can be a folder. `ignore` excludes patterns, such as `__pycache__/` or
`node_modules/`.

### `watch` or a bind mount?

You could also bind mount `./api` over `/app`. That works, but it has costs that `watch` avoids:

- A bind mount hides what the image contains, so the container no longer runs what you would ship.
- On macOS and Windows, bind mounts cross a virtual machine boundary and can be slow for large folders.
- Dependencies installed in the image are hidden by the mount.

`watch` keeps running the image and only copies the files you name. Use it for development only: in production, the
image is the release.

## Example

Start the stack in watch mode. The command stays in the foreground and streams what it does:

```bash
cd ~/lele-docker/04-docker-compose/02-intermediate/shop-stack
docker compose watch
```

```text
 ...
 Container shop-api-1 Healthy
Watch enabled
```

`docker compose up --watch` does the same and also shows the services' logs. In **a second terminal**, change the
`/health` response in `api/app.py`:

```bash
cd ~/lele-docker/04-docker-compose/02-intermediate/shop-stack
sed -i 's/{"status": "ok"}/{"status": "ok", "service": "shop-api"}/' api/app.py
sleep 5
curl -s localhost:8080/api/health
```

```text
{"status": "ok", "service": "shop-api"}
```

The first terminal shows the `sync+restart` rule at work:

```text
Syncing service "api" after 1 changes were detected
 Container shop-api-1 Restarting
 Container shop-api-1 Started
service(s) ["api"] restarted
```

Now change the dependencies file (a comment is enough):

```bash
echo "# a comment to trigger a rebuild" >> api/requirements.txt
```

```text
Rebuilding service(s) ["api"] after changes were detected...
 Image lele-shop-api:dev Building
 Image lele-shop-api:dev Built
service(s) ["api"] successfully built
 Container shop-api-1 Recreate
 Container shop-api-1 Recreated
 ...
 Container shop-api-1 Healthy
```

Stop watching with `Ctrl+C`: the containers keep running. Undo both changes:

```bash
sed -i 's/{"status": "ok", "service": "shop-api"}/{"status": "ok"}/' api/app.py
sed -i '/a comment to trigger/d' api/requirements.txt
```

If you cloned the repository, `git restore api/` does the same.

## Exercise

Do [exercise 5](exercises/README.md#exercise-5--develop-with-watch).

## Further reading

- [Use Compose Watch](https://docs.docker.com/compose/how-tos/file-watch/).
- [Compose Develop Specification](https://docs.docker.com/reference/compose-file/develop/).
