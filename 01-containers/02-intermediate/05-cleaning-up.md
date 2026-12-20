# Cleaning up

Stopped containers, old images, unused volumes, and build cache pile up quietly until your disk is full. This lesson
shows where the space goes and how to reclaim it without deleting something you need.

## Learning objectives

- Measure Docker's disk usage with `docker system df`.
- Remove unused containers, images, volumes, and networks with `prune` commands and filters.
- Explain which `prune` commands can delete data, and avoid anonymous volumes piling up.

## Explanation

| Command | Removes | Risk |
| --- | --- | --- |
| `docker container prune` | All stopped containers | Their logs and writable layers |
| `docker image prune` | Dangling images (untagged, usually old builds) | Low |
| `docker image prune -a` | Every image no container uses | Re-downloads later |
| `docker volume prune` | Unused **anonymous** volumes | **Data** |
| `docker volume prune -a` | **All** unused volumes, named ones too | **Data** |
| `docker network prune` | Unused user-defined networks | Low |
| `docker system prune` | Stopped containers, unused networks, dangling images, build cache | Medium |

Every `prune` command asks for confirmation; `-f` skips the question. Add `--filter` to narrow it, for example
`--filter "until=24h"` to keep anything newer than one day.

> Volumes hold data such as databases. No `prune` command touches volumes unless you name volumes explicitly.
> Read the list before you answer `y`.

### Anonymous volumes

Some images declare a volume for their data. `postgres` does: every new container gets a fresh **anonymous** volume
with a random name. `--rm` and `docker rm -v` remove it with the container; plain `docker rm` leaves it behind,
unused and invisible until you look.

## Example

Create something to clean:

```bash
docker run --name old-1 alpine:3.25 true
docker run --name old-2 alpine:3.25 true
docker run -d --name keep-me nginx:1.30-alpine
docker system df
```

```text
TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          10        2         1.577GB   1.343GB (85%)
Containers      3         1         61.44kB   8.192kB (13%)
Local Volumes   3         0         97.35MB   97.35MB (100%)
Build Cache     0         0         0B        0B
```

Your numbers will differ. **Reclaimable** is what is not used by any container.

List before you delete, then remove the stopped containers:

```bash
docker ps -a --filter status=exited --format '{{.Names}} {{.Status}}'
docker container prune -f
```

```text
old-2 Exited (0) Less than a second ago
old-1 Exited (0) Less than a second ago
Deleted Containers:
39b3f7eae8e0b9784ab0c5f5f78f589866a8712be5d96564ca26701ce9ca67a8
3d77480a1d81a697c7a738d48a5f58d2ab5e2dbc82a35557bacd5d14cf2aad6e

Total reclaimed space: 8.192kB
```

`keep-me` is running, so it stays. See what `docker system prune` would do, and answer `N`:

```bash
docker system prune
```

```text
WARNING! This will remove:
  - all stopped containers
  - all networks not used by at least one container
  - all dangling images
  - unused build cache

Are you sure you want to continue? [y/N]
```

Watch an anonymous volume being left behind:

```bash
docker run -d --name tmp-db -e POSTGRES_PASSWORD=not-a-real-password postgres:18-alpine
docker rm -f tmp-db
docker volume ls
```

```text
DRIVER    VOLUME NAME
local     24bc2b7695c87e1709149eed0c61a3fd7bbb475f48e5d066d2260946169fe9ee
```

The volume outlived its container. Remove unused anonymous volumes, then the last container:

```bash
docker volume prune -f
docker rm -f keep-me
```

> **Habit:** use `--rm` for one-off containers, `docker rm -v` for containers you are done with, and named volumes
> (`03-networking-and-storage`) for data you want to keep.

## Exercise

Do [exercise 5](exercises/README.md#exercise-5--cleaning-up).

## Further reading

- [Prune unused Docker objects](https://docs.docker.com/engine/manage-resources/pruning/), Docker Docs.
- [`docker system df` reference](https://docs.docker.com/reference/cli/docker/system/df/).
