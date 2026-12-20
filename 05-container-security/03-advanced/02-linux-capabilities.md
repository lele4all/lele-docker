# Linux capabilities

Root is not one power but about forty. Linux splits root's privileges into **capabilities**, and Docker already
gives containers only a small subset of them. This lesson shows which ones, how to drop the rest, and how to stop a
process from gaining privileges back.

## Learning objectives

- Explain what a capability is and read the set a container has.
- Run a container with `--cap-drop ALL` and add back only what it needs.
- Explain why `SYS_ADMIN` and `--privileged` undo most isolation.
- Block privilege escalation through setuid programs with `--security-opt no-new-privileges`.

## Explanation

### Capabilities

A **capability** is one slice of root's power, for example `CHOWN` (change file owners), `NET_BIND_SERVICE` (bind
ports below 1024), or `SYS_ADMIN` (mount file systems and much more). The kernel checks the capability, not the user
ID, before a privileged action.

Docker starts containers with 14 capabilities: `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `FSETID`, `KILL`, `SETGID`,
`SETUID`, `SETPCAP`, `NET_BIND_SERVICE`, `NET_RAW`, `SYS_CHROOT`, `MKNOD`, `AUDIT_WRITE`, and `SETFCAP`. Everything
else, including loading kernel modules, changing the clock, and mounting, is already denied to container root.

| Option | Effect |
| --- | --- |
| `--cap-drop ALL` | Start from no capabilities at all |
| `--cap-add NAME` | Add one capability back (names without the `CAP_` prefix) |
| `--cap-drop NAME` | Remove one capability from the default set |
| `--privileged` | All capabilities, all host devices, no seccomp or AppArmor filtering. Almost no isolation |

A process running as a non-root user has no effective capabilities, even when the container allows them. So
capabilities matter most for processes that start as root, such as nginx's master process or an entrypoint script.

The best practice is **drop all, add what you need**, and find the need by testing, not by guessing.

### `SYS_ADMIN` is the new root

`SYS_ADMIN` covers mounting, namespaces, and dozens of other administrative actions. Many container escapes need it.
If a tool's documentation says "run with `--cap-add SYS_ADMIN`" or `--privileged`, treat it like giving the tool
root on the host, and look for a narrower option first.

### `no-new-privileges`

A **setuid** program runs with its owner's privileges instead of the caller's. That is how `passwd` lets a normal user
change a root-owned file. Inside a container, a setuid-root binary lets a non-root user become root again, undoing
`--user`. `--security-opt no-new-privileges` tells the kernel that this process and its children can never gain
privileges, so setuid and file capabilities are ignored.

## Example

### Read the capability set

```bash
docker run --rm alpine:3.25 grep CapEff /proc/self/status
docker run --rm --cap-drop ALL alpine:3.25 grep CapEff /proc/self/status
docker run --rm --user 1000 alpine:3.25 grep CapEff /proc/self/status
```

```text
CapEff: 00000000a80425fb
CapEff: 0000000000000000
CapEff: 0000000000000000
```

The value is a bit mask. On the host, `capsh` (package `libcap2-bin` on Debian and Ubuntu, `libcap` on Fedora) decodes
it:

```bash
capsh --decode=00000000a80425fb
```

```text
0x00000000a80425fb=cap_chown,cap_dac_override,cap_fowner,cap_fsetid,cap_kill,cap_setgid,cap_setuid,cap_setpcap,cap_net_bind_service,cap_net_raw,cap_sys_chroot,cap_mknod,cap_audit_write,cap_setfcap
```

### Drop one capability and watch it fail

```bash
docker run --rm alpine:3.25 sh -c 'touch /f && chown 1000 /f && echo chown ok'
docker run --rm --cap-drop CHOWN alpine:3.25 sh -c 'touch /f && chown 1000 /f && echo chown ok'
```

```text
chown ok
chown: /f: Operation not permitted
```

The user is still root. Root without `CHOWN` cannot change owners.

### Find the minimum set for nginx

Start from nothing and read the error:

```bash
docker run -d --name web --cap-drop ALL nginx:1.30-alpine
sleep 1
docker logs web 2>&1 | grep emerg
docker rm -f web
```

```text
nginx: [emerg] chown("/var/cache/nginx/client_temp", 101) failed (1: Operation not permitted)
```

nginx's root master process prepares its cache directories for the `nginx` user, then switches its workers to that
user. That needs `CHOWN`, `SETUID`, and `SETGID`:

```bash
docker run -d --name web -p 8091:80 \
  --cap-drop ALL --cap-add CHOWN --cap-add SETUID --cap-add SETGID \
  nginx:1.30-alpine
sleep 1
curl -s http://localhost:8091 | grep -o '<title>.*</title>'
docker rm -f web
```

```text
<title>Welcome to nginx!</title>
```

nginx listens on port 80 without `NET_BIND_SERVICE`. Docker sets the kernel option
`net.ipv4.ip_unprivileged_port_start` to `0` inside a container's own network namespace, so any user may bind any
port there. With `--network host` the host's setting applies again.

### `SYS_ADMIN` and `--privileged`

```bash
docker run --rm alpine:3.25 sh -c 'mount -t tmpfs none /mnt && echo mounted'
docker run --rm --cap-add SYS_ADMIN alpine:3.25 sh -c 'mount -t tmpfs none /mnt && echo mounted'
docker run --rm alpine:3.25 sh -c 'ls /dev | wc -l'
docker run --rm --privileged alpine:3.25 sh -c 'ls /dev | wc -l'
```

```text
mount: permission denied (are you root?)
mounted
14
113
```

A privileged container sees every host device, including disks it can mount and read.

### Block setuid with `no-new-privileges`

`debian:13-slim` is used here because Alpine's BusyBox drops setuid privileges by itself. As root, the script makes a
setuid-root copy of `id`, then runs it as the unprivileged user `nobody`:

```bash
docker run --rm debian:13-slim sh -c '
  cp /usr/bin/id /usr/local/bin/suid-id && chmod 4755 /usr/local/bin/suid-id
  su -s /bin/sh nobody -c "suid-id; grep NoNewPrivs /proc/self/status"'
docker run --rm --security-opt no-new-privileges debian:13-slim sh -c '
  cp /usr/bin/id /usr/local/bin/suid-id && chmod 4755 /usr/local/bin/suid-id
  su -s /bin/sh nobody -c "suid-id; grep NoNewPrivs /proc/self/status"'
```

```text
uid=65534(nobody) gid=65534(nogroup) euid=0(root) groups=65534(nogroup)
NoNewPrivs: 0
uid=65534(nobody) gid=65534(nogroup) groups=65534(nogroup)
NoNewPrivs: 1
```

In the first run `nobody` gets `euid=0(root)`: an attacker who finds such a binary is root again. With
`no-new-privileges` the setuid bit is ignored. Add this option to every container unless something in it really needs
setuid.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--linux-capabilities).

## Further reading

- [Linux kernel capabilities](https://docs.docker.com/engine/security/#linux-kernel-capabilities), Docker Docs.
- [`capabilities(7)`](https://man7.org/linux/man-pages/man7/capabilities.7.html): the full list and what each one allows.
- [`docker container run` reference](https://docs.docker.com/reference/cli/docker/container/run/): `--cap-add`, `--cap-drop`, `--privileged`, `--security-opt`.
