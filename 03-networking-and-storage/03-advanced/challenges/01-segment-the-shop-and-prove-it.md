# Challenge: segment the shop and prove it

The LeLe Shop runs on one server, with every container on one network. After a security review you must split it, and the
reviewer accepts evidence, not diagrams.

## The application

| Container | Image | Needs |
| --- | --- | --- |
| `proxy` | `nginx:1.30-alpine` | Receives customers on port 8080 and forwards to `api` |
| `api` | Your choice; a stand-in that listens on a port is enough | Reads and writes `db`, calls a payment provider on the internet, writes product images |
| `images` | `nginx:1.30-alpine` | Serves the product images, which `proxy` forwards to |
| `db` | `postgres:18-alpine` | Is used by `api` only |
| `admin` | `nginx:1.30-alpine` | Is opened by the maintainer from the server itself, or from one office network |

## Requirements

1. **Connection matrix.** A table of every container against every other one, the internet, and the host, with "allowed" or
   "blocked" and the reason for each "allowed".
2. **Networks.** Implement the matrix with as few networks as possible. Decide for each network if it is internal or
   isolated.
3. **Published ports.** Only `proxy` is public. `admin` is reachable from the server and from a network that plays the office,
   without publishing it to everyone.
4. **Storage.** `api` runs as a non-root user and writes images to a volume. `images` sees only its folder, read-only. Scratch
   files of `api` never reach the disk and cannot use more than 64 MB.
5. **Test script.** `verify.sh` checks every cell of the matrix and exits with a code other than 0 if one is wrong.

You may use `docker` commands or a `compose.yaml`.

## Acceptance criteria

- `verify.sh` passes, and it **fails** when you connect `proxy` to the network of `db`. Show both runs.
- Blocked connections are tested by IP address too, not only by name.
- `verify.sh` tells a timeout, a refusal, and an unknown name apart in its output.
- `db` cannot reach the internet or a service that listens on the host.
- Filling the scratch folder of `api` gives an error inside the container and does not stop it.
- After you remove everything, `iptables -S DOCKER-USER` shows no rule of yours, and no volume or network is left.

## Deliverables

- The files that start the application, `verify.sh`, and the connection matrix.
- An **Engineering Decisions** table with at least: number of networks, how `admin` is protected, and where product images
  should live when the shop gets a second server.
- A short answer for the reviewer: an attacker controls `api`. What can they still reach, and what would you do next about it?

No solution is provided. Share your design in
[Discussions](https://github.com/lele4all/lele-playground/discussions) if you want feedback.
