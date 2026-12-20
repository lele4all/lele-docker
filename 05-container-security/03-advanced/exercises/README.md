# Exercises — 03 Advanced

One exercise per lesson. Try each one before you open the solution.

## Exercise 1 — Users and user namespaces

Lesson: [Users and user namespaces](../01-users-and-user-namespaces.md)

1. Run `alpine:3.25` as user ID `1000` and group ID `1000`. Print the identity, then show that the process can write to
   `/tmp` but not to `/etc`.
2. A teammate mounts `/var/run/docker.sock` into a CI build container "only to run `docker ps`". What can a malicious
   dependency in that build do?
3. On a host with `userns-remap` enabled, a container running as root cannot write to a bind-mounted folder owned by
   your user. Explain why, and name two ways to fix it.

<details>
<summary>Solution</summary>

```bash
docker run --rm --user 1000:1000 alpine:3.25 sh -c 'id; touch /tmp/ok && echo "tmp ok"; touch /etc/nope'
```

```text
uid=1000 gid=1000 groups=1000
tmp ok
touch: /etc/nope: Permission denied
```

The user does not need to exist in the image's `/etc/passwd`: the kernel only needs a number. `/tmp` is writable by
everyone, `/etc` only by root.

With the socket, the dependency can do anything the Docker daemon can, which is everything root can: start a
privileged container, mount the host's `/`, read secrets from other containers, or install a backdoor on the build
machine. "Only `docker ps`" is not a permission Docker can enforce. Do not mount the socket; if a job must build images,
use a separate rootless Engine or a builder that does not need the daemon.

Container root is mapped to an unprivileged host user (for example `100000`) that does not own your folder.
Fixes: change the folder's owner or permissions for the mapped ID, run that container with `--userns host` (and accept
the weaker isolation for it), or use a named volume, which Docker creates with the right ownership.

</details>

## Exercise 2 — Linux capabilities

Lesson: [Linux capabilities](../02-linux-capabilities.md)

1. Run `alpine:3.25` with only the `CHOWN` capability. Show that `chown` works and `mount` does not.
2. Run nginx with the minimum capabilities from the lesson **and** `no-new-privileges`, on port `8091`, and prove it
   still serves its home page.
3. A vendor's monitoring agent documentation says: "run with `--privileged`". What do you ask the vendor, and what do
   you try first?

<details>
<summary>Solution</summary>

```bash
docker run --rm --cap-drop ALL --cap-add CHOWN alpine:3.25 sh -c '
  touch /f && chown 1000 /f && echo chown ok
  mount -t tmpfs none /mnt'
```

```text
chown ok
mount: permission denied (are you root?)
```

```bash
docker run -d --name web -p 8091:80 \
  --cap-drop ALL --cap-add CHOWN --cap-add SETUID --cap-add SETGID \
  --security-opt no-new-privileges \
  nginx:1.30-alpine
sleep 1
curl -s http://localhost:8091 | grep -o '<title>.*</title>'
docker rm -f web
```

```text
<title>Welcome to nginx!</title>
```

`no-new-privileges` does not stop nginx: its master process already has `SETUID` and `SETGID` and only gives privileges
**away** when it starts the workers. The option blocks gaining privileges through setuid files, which nginx never does.

Ask which privileges the agent actually needs and why: usually read access to `/proc`, `/sys`, or the Docker socket, and
one or two capabilities such as `SYS_PTRACE`. Try those first: read-only bind mounts plus specific `--cap-add` options.
`--privileged` gives the agent, and anyone who compromises it, the whole host.

</details>

## Exercise 3 — Seccomp, AppArmor, and SELinux

Lesson: [Seccomp, AppArmor, and SELinux](../03-seccomp-apparmor-and-selinux.md)

1. Write a seccomp profile `no-mkdir.json` that denies creating directories (`mkdir` and `mkdirat`) with
   `Operation not permitted`. Prove that `touch /file` still works and `mkdir /dir` does not.
2. Why is your profile weaker than Docker's default, even though it blocks something the default allows?
3. An application fails with `Operation not permitted` only in production. Production runs Fedora, development runs
   Docker Desktop. Which two layers from the lesson do you suspect first, and how do you confirm each?

<details>
<summary>Solution</summary>

```bash
cat > no-mkdir.json <<'EOF'
{
  "defaultAction": "SCMP_ACT_ALLOW",
  "syscalls": [
    {
      "names": ["mkdir", "mkdirat"],
      "action": "SCMP_ACT_ERRNO",
      "errnoRet": 1
    }
  ]
}
EOF
docker run --rm --security-opt seccomp=no-mkdir.json alpine:3.25 sh -c 'touch /file && echo "touch ok"; mkdir /dir'
```

```text
touch ok
mkdir: can't create directory '/dir': Operation not permitted
```

A custom profile **replaces** the default one. With `"defaultAction": "SCMP_ACT_ALLOW"`, every other system call is
allowed, including the dozens the default profile blocks. To add a rule safely, start from a copy of the default profile.

SELinux first: Fedora enforces it and Docker Desktop does not use it. Check `docker info` for `name=selinux`, look for
denials in the host's audit log, and try the bind mount with `:Z`. Then seccomp: compare the Engine versions and any
`--security-opt` options, and run once with `seccomp=unconfined` as a diagnosis only. If the error disappears, write a
profile that allows the single missing call.

</details>

## Exercise 4 — Read-only root file systems

Lesson: [Read-only root file systems](../04-read-only-root-file-systems.md)

1. Create a folder `site` with an `index.html` that contains `<h1>LeLe Shop</h1>`.
2. Run nginx on port `8091` with a read-only root file system, the `tmpfs` mounts it needs, and your `site` folder
   mounted read-only as `/usr/share/nginx/html`. Prove that the page is served and cannot be changed from inside.
3. Besides blocking attackers, why does a read-only file system make operations easier?

<details>
<summary>Solution</summary>

```bash
mkdir -p site && echo '<h1>LeLe Shop</h1>' > site/index.html
docker run -d --name web -p 8091:80 --read-only \
  --tmpfs /var/cache/nginx:size=16m --tmpfs /run:size=1m \
  -v "$PWD/site:/usr/share/nginx/html:ro" \
  nginx:1.30-alpine
sleep 1
curl -s http://localhost:8091
docker exec web sh -c 'echo hacked > /usr/share/nginx/html/index.html'
docker rm -f web
```

```text
<h1>LeLe Shop</h1>
sh: can't create /usr/share/nginx/html/index.html: Read-only file system
```

`:ro` makes the bind mount read-only inside the container, so even root in the container cannot change the content.

A container that cannot write to its file system cannot drift: nobody can "quickly fix" a file inside a running
container, so every change goes through the image and is reviewed, versioned, and repeatable. Restarting or replacing
the container always gives the same result, and the writable paths are documented in the run command.

</details>

## Exercise 5 — Scanning images with Trivy

Lesson: [Scanning images with Trivy](../05-scanning-images-with-trivy.md)

1. Scan `alpine:3.25` and `debian:13-slim`. For each, print the total number of findings and the number of `HIGH` or
   `CRITICAL` findings that have a fix.
2. Based only on these numbers, which base image is easier to keep clean, and what else would you consider before
   choosing?
3. Your CI scan passed on Monday and fails on Friday. Nobody changed the code or the Dockerfile. What happened, and what
   do you do?

<details>
<summary>Solution</summary>

```bash
trivy image --quiet alpine:3.25 | grep Total
trivy image --quiet --severity HIGH,CRITICAL --ignore-unfixed alpine:3.25 | grep Total
trivy image --quiet debian:13-slim | grep Total
trivy image --quiet --severity HIGH,CRITICAL --ignore-unfixed debian:13-slim | grep -A 4 Target
```

On 2026-12-20:

```text
Total: 12 (UNKNOWN: 0, LOW: 3, MEDIUM: 6, HIGH: 3, CRITICAL: 0)
Total: 3 (HIGH: 3, CRITICAL: 0)
Total: 198 (UNKNOWN: 11, LOW: 66, MEDIUM: 71, HIGH: 50, CRITICAL: 0)
│            Target            │  Type  │ Vulnerabilities │ Secrets │
├──────────────────────────────┼────────┼─────────────────┼─────────┤
│ debian:13-slim (debian 13.8) │ debian │        0        │    -    │
└──────────────────────────────┴────────┴─────────────────┴─────────┘
Legend:
```

When nothing matches, Trivy prints no `Total` line, so the last command reads the summary table instead: `0`.

Alpine has far fewer packages, so far fewer findings, but 3 of them fail the LeLe gate today. Debian has 198 findings,
none of which has a fix yet, so it passes the gate while carrying more known, unfixed risk. Fewer packages means a
smaller attack surface and less noise. Also consider: compatibility (Alpine uses musl instead of glibc, which some
software does not support), how fast each distribution ships fixes, and image size. Smaller and distroless images are
compared in `02-images`.

A new vulnerability with a fix was published for a package in the image. Pinned versions do not protect against
that, which is why the scan also runs weekly. Rebuild on the newest patch release of the base image, or update the
package. If no update is available yet and the code is not reachable, add the CVE to `.trivyignore` with a reason and
an expiry date, and review it then.

</details>
