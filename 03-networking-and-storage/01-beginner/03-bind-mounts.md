# Bind mounts

A **bind mount** puts a file or folder from your machine inside a container. Changes are visible on both sides at
once. Use it to give a container your source code, a configuration file, or a folder to write results into.

## Learning objectives

- Mount a host folder or a single file into a container, read-only when possible.
- Explain and fix files created as `root` in a bind-mounted folder.
- Choose between a volume and a bind mount for a given job.

## Explanation

```text
-v HOST_PATH:CONTAINER_PATH[:ro]
--mount type=bind,source=HOST_PATH,target=CONTAINER_PATH[,readonly]
```

Docker tells the two kinds of `-v` apart by the first part: a **path** (starting with `/` or `./`) is a bind mount;
a plain **name** is a volume. Use `"$PWD"` for the current folder, in quotes in case the path has spaces.

| | Volume | Bind mount |
| --- | --- | --- |
| Managed by | Docker | You |
| Lives in | Docker's storage area | Any path on your machine |
| Pre-filled from the image | Yes, when empty | Never: it hides what the image had there |
| Portable between machines | Yes, same name everywhere | No, depends on your folder layout |
| Typical use | Database and application data | Source code, configuration files, outputs |

Two differences between `-v` and `--mount` matter for bind mounts:

- If the host path does not exist, `-v` **creates an empty folder** owned by `root`; `--mount` fails with an error.
  The error is usually what you want: a typo should not silently become an empty folder.
- Mounting a single **file** works with both, and it is the usual way to replace one configuration file in an image.

### File ownership

Processes in a container run as `root` unless the image or `--user` says otherwise. Files they create in a bind mount
belong to `root` on your machine too, and you may not be able to edit them. Run the container with your own user and
group IDs, `--user "$(id -u):$(id -g)"`, when it writes into your folders.

### Windows and macOS

With Docker Desktop, bind mounts cross from your operating system into Docker's virtual machine, which makes them
slower than volumes for many small files. On Windows with WSL2, keep your project inside the Linux file system
(for example `~/lele-practice`), not under `/mnt/c/`, for both speed and correct file-change detection.

## Example

### Serve your own page

```bash
mkdir -p ~/lele-practice/shop-site && cd ~/lele-practice/shop-site
echo '<h1>LeLe Shop</h1>' > index.html

docker run -d --name shop-web -p 8080:80 \
  -v "$PWD":/usr/share/nginx/html:ro \
  nginx:1.30-alpine

curl -s http://localhost:8080
```

```text
<h1>LeLe Shop</h1>
```

Change the file on your machine, and the container serves the new version at once, with no restart:

```bash
echo '<h1>LeLe Shop: now with mugs</h1>' > index.html
curl -s http://localhost:8080
```

```text
<h1>LeLe Shop: now with mugs</h1>
```

`:ro` stops the container from changing your files, even if it is compromised:

```bash
docker exec shop-web sh -c 'echo hacked > /usr/share/nginx/html/index.html'
docker rm -f shop-web
```

```text
sh: can't create /usr/share/nginx/html/index.html: Read-only file system
shop-web
```

### `-v` versus `--mount` for a missing path

```bash
docker run --rm --mount type=bind,source="$PWD/missing",target=/data alpine:3.25 ls /data
```

```text
docker: Error response from daemon: invalid mount config for type "bind": bind source path does not exist: /home/learner/lele-practice/shop-site/missing
```

With `-v "$PWD/missing":/data` the same command succeeds and leaves an empty, `root`-owned `missing` folder behind.

### Files created as `root`

Run as a normal user (not `root`) on Linux or WSL2:

```bash
docker run --rm -v "$PWD":/work -w /work alpine:3.25 touch made-by-root.txt
docker run --rm -v "$PWD":/work -w /work --user "$(id -u):$(id -g)" alpine:3.25 touch made-by-me.txt
ls -l made-by-*.txt
```

```text
-rw-r--r-- 1 learner learner 0 Dec 20 04:10 made-by-me.txt
-rw-r--r-- 1 root    root    0 Dec 20 04:10 made-by-root.txt
```

`-w /work` sets the working folder inside the container. You can still delete `made-by-root.txt`, because the folder
is yours, but you cannot edit it:

```bash
rm -f made-by-root.txt made-by-me.txt
```

Docker Desktop on macOS maps file ownership to your user, so both files show your user there.

> **Security from day one:** mount only the folder a container needs, never your whole home folder, and mount it
> read-only unless the container must write. Never bind-mount the Docker socket (`/var/run/docker.sock`) into a
> container you do not fully trust: it gives that container control of your machine.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--bind-mounts).

## Further reading

- [Bind mounts](https://docs.docker.com/engine/storage/bind-mounts/), Docker Docs.
- [Storage overview: volumes, bind mounts, and tmpfs](https://docs.docker.com/engine/storage/), Docker Docs.
