# Challenge: isolate and back up the shop database

The LeLe Shop team runs its database on a developer laptop like this:

```bash
docker run -d --name shop-db -p 5432:5432 -e POSTGRES_PASSWORD=not-a-real-password postgres:18-alpine
docker run -d --name shop-web -p 8080:80 nginx:1.30-alpine
```

Anyone on the same Wi-Fi can reach the database, its data lives in an anonymous volume that the next
`docker rm -v` deletes, and nobody has ever tested a backup. Fix it.

## Requirements

1. Run the stack on a user-defined network named `shop-backend`:
   - `shop-db` (`postgres:18-alpine`) keeps its data in a **named** volume and publishes **no** port.
   - `shop-web` (`nginx:1.30-alpine`) serves a page from a read-only bind mount and is reachable only from your
     own machine, on port `8080`.
   - A temporary `psql` container on `shop-backend` can create a `products` table in `shop-db`, **by name**.
2. Write `backup.sh` that makes a logical backup of `shop-db` into `./backups/`, with the date and time in the file
   name, while the database keeps running.
3. Write `restore.sh` that takes a backup file as its argument, restores it into a **new** container and volume, and
   prints the number of rows in `products`. It must not touch the running `shop-db`.
4. Write a short `README.md` (10–15 lines): how to run the stack, back up, and restore, and **why** each port,
   network, and volume choice was made.

## Acceptance criteria

- `docker port shop-db` prints nothing, and `docker port shop-web` prints only a `127.0.0.1` address.
- A container on the default bridge cannot resolve `shop-db`; a container on `shop-backend` can.
- After `docker rm -f -v shop-db` and starting it again with the same command, the `products` rows are still there.
- `./restore.sh backups/<your file>` prints the same row count as `shop-db`, from a container with a different name.
- No real password appears in any file. Configuration comes from an `.env` file, with an `.env.example` you would
  commit, and backup files are listed in `.gitignore`.
- Running both scripts twice in a row works and leaves no stray containers or anonymous volumes (`docker ps -a`,
  `docker volume ls`).

No solution is provided. Share your `README.md` in
[Discussions](https://github.com/lele4all/lele-playground/discussions) if you want feedback. In `04-docker-compose`
you will describe this same stack in one `compose.yaml` file.
