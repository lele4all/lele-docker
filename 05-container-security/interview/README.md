# Interview preparation — Container Security

Eight questions interviewers ask about container security, mostly for mid-level to senior roles. For each one: the
reasoning a good answer shows, a common wrong answer, and the follow-up you are likely to get.

The security basics (is a container a security boundary, secrets in images, `latest`) are in the
[containers interview questions](../../01-containers/interview/README.md). Try to answer out loud before you read.

| # | Question | Level |
| --- | --- | --- |
| 1 | [Root in a container](#1-a-process-runs-as-root-in-a-container-is-it-root-on-the-host) | 03 |
| 2 | [Mounting the Docker socket](#2-why-is-mounting-varrundockersock-into-a-container-dangerous) | 03 |
| 3 | [Capabilities](#3-what-are-linux-capabilities-and-how-do-you-choose-them-for-a-container) | 03 |
| 4 | [`--privileged`](#4-a-tool-needs---privileged-what-do-you-do) | 03 |
| 5 | [Seccomp and AppArmor](#5-what-do-seccomp-and-apparmor-or-selinux-add-on-top-of-capabilities) | 03 |
| 6 | [Read-only root file system](#6-why-run-a-container-with-a-read-only-root-file-system) | 03 |
| 7 | [Designing a scanning gate](#7-how-would-you-add-image-scanning-to-a-ci-pipeline-without-blocking-every-build) | 03 |
| 8 | [A deleted secret in an image](#8-a-secret-was-added-to-an-image-and-deleted-in-the-next-layer-is-it-safe) | 03 |

## 1. A process runs as root in a container. Is it root on the host?

**A good answer:** by default, yes, by user ID: Linux identifies users by number and the container shares the host
kernel, so root inside is user `0` outside. What limits it is the rest of the isolation (namespaces, a reduced
capability set, seccomp, AppArmor or SELinux). The moment the container shares something with the host, such as a bind
mount, a device, or the Docker socket, root inside acts as root on it. Three ways to reduce that: run as a non-root
user (`USER` in the image, `--user` at runtime), remap user IDs with a user namespace (`userns-remap`) so root inside is
an unprivileged user outside, or run the Engine in rootless mode.

**Common wrong answer:** "No, the container is isolated, so its root is a different root." Only with user namespaces.

**Follow-ups:** Why is `userns-remap` not the default? (Bind mount ownership, incompatible options such as
`--pid host`, images stored per mapping.) Rootless mode trade-offs? (Per-user Engine, limits on ports and some drivers.)

## 2. Why is mounting `/var/run/docker.sock` into a container dangerous?

**A good answer:** the socket is the Docker API, and the daemon behind it runs as root. Whoever can use it can start a
privileged container that mounts the host's `/`, so access to the socket is root on the host, and the container that
has it becomes as valuable to an attacker as the host itself. Docker has no read-only mode for the socket. Avoid it;
if a tool needs Docker information, prefer a filtering proxy that allows only the API calls it needs, or a rootless
Engine dedicated to that job. The same logic applies to the `docker` group on a server.

**Common wrong answer:** "Mount it read-only with `:ro`." `:ro` only stops changing the socket file; API calls still
work.

**Follow-ups:** How do CI systems build images without the socket? (Rootless BuildKit, or a separate builder service.)

## 3. What are Linux capabilities, and how do you choose them for a container?

**A good answer:** capabilities split root's power into about forty units, such as `CHOWN`, `NET_BIND_SERVICE`, and
`SYS_ADMIN`. Docker already starts containers with only 14 of them. The best practice is `--cap-drop ALL` and adding
back only what the process needs, found by testing: start with none, read the error, and add the one capability it
names. Example: nginx's master process needs `CHOWN`, `SETUID`, and `SETGID` to prepare its cache and switch workers to
an unprivileged user. Combine with `no-new-privileges` so setuid binaries cannot give root back, and remember that a
non-root process has no effective capabilities anyway.

**Common wrong answer:** "Capabilities are for non-root users." They limit root; a non-root process has none by default.

**Follow-ups:** Why does nginx bind port 80 without `NET_BIND_SERVICE`? (Docker sets
`net.ipv4.ip_unprivileged_port_start=0` in the container's network namespace.) How does Kubernetes express this?
(`securityContext.capabilities`, in `lele-kubernetes`.)

## 4. A tool needs `--privileged`. What do you do?

**A good answer:** `--privileged` gives all capabilities and all host devices, and disables seccomp and AppArmor, so a
compromise of that container is a compromise of the host. Find out what the tool really needs: usually one or two
capabilities (`SYS_PTRACE`, `NET_ADMIN`), a specific device (`--device`), or read access to `/proc` or `/sys`. Grant
exactly those, ask the vendor for a documented minimal set, and if `--privileged` is truly required (some low-level
system agents), isolate the workload on dedicated hosts and treat it as part of the host's trusted computing base.

**Common wrong answer:** "It is fine because the container runs our own trusted code." Trusted code still has bugs and
dependencies; least privilege limits the damage when it is exploited.

**Follow-ups:** How would you detect privileged containers in a fleet? (Audit `docker inspect`, `HostConfig.Privileged`,
or a Kubernetes admission policy.)

## 5. What do seccomp and AppArmor or SELinux add on top of capabilities?

**A good answer:** they filter different things. Capabilities decide which privileged operations root may perform.
**Seccomp** filters system calls for every process, root or not: Docker's default profile is an allowlist that blocks
risky calls such as `kexec_load`, `bpf`, and creating namespaces with `unshare`, which reduces the kernel attack
surface. **AppArmor** (Ubuntu, Debian) or **SELinux** (Fedora, RHEL) are mandatory access control: rules even root
cannot override, mostly about files and mounts. They are layers of defense in depth, and the common failure is
disabling them (`seccomp=unconfined`, `--privileged`) to make an error go away.

**Common wrong answer:** "Seccomp and capabilities are the same thing." A non-root process with no capabilities can
still call hundreds of system calls; seccomp is what restricts those.

**Follow-ups:** An application gets `Operation not permitted` only on one host. How do you find the layer? (Compare
`docker info` security options, check the audit log for SELinux or AppArmor denials, test once with
`seccomp=unconfined` as a diagnosis, and fix with a narrower profile.)

## 6. Why run a container with a read-only root file system?

**A good answer:** an attacker with code execution usually wants to write: a web shell, a changed configuration, a
downloaded tool. `--read-only` stops that, and it prevents configuration drift because nobody can patch a running
container by hand. Find what the application writes with `docker diff`, then give it size-limited `tmpfs` mounts for
temporary files (mounted `noexec` by default, so downloaded tools cannot run) and volumes for real data. Applications
should log to standard output, not files.

**Common wrong answer:** "It makes the container immutable, so it is secure." It does not stop reading secrets, network
access, or attacks that only need memory; it removes one step and one source of drift.

**Follow-ups:** What breaks? (Applications that write caches, PID files, or generated configuration at start; entrypoint
scripts that edit files.)

## 7. How would you add image scanning to a CI pipeline without blocking every build?

**A good answer:** scan every image build and also on a schedule, because new vulnerabilities appear in unchanged
images. Fail the build only on what the team can act on: for example `CRITICAL` and `HIGH` with a fix available
(`trivy image --severity CRITICAL,HIGH --ignore-unfixed --exit-code 1`). Report everything else. Exceptions go into a
reviewed ignore file with a reason, an owner, and an expiry date. Fixing usually means rebuilding on a newer base
image, so automate base image updates (Dependabot). Treat the scanner as part of the supply chain: pin its version,
verify its checksum, and avoid unpinned third-party actions.

**Common wrong answer:** "Fail on any vulnerability." Teams will soon disable the scanner. Or the opposite: "Just report
them." Then nobody acts.

**Follow-ups:** Severity versus real risk? (Reachability, exposure, and exploit availability, for example the
[CISA KEV catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog).) What is an SBOM for? (Answering
"are we affected?" for a new CVE without rescanning every old image.)

## 8. A secret was added to an image and deleted in the next layer. Is it safe?

**A good answer:** no. Each instruction creates a layer, and deleting a file adds a "whiteout" in a new layer; the
original layer, with the secret, is still in the image. Anyone who can pull the image can extract it, and scanners
such as Trivy find it. The response is: **rotate the secret first** (assume it is leaked), then rebuild without it, and
remove the old image from registries. Prevent it with build secrets (`RUN --mount=type=secret`), multi-stage builds
that copy only artifacts, `.dockerignore`, and secret scanning in CI.

**Common wrong answer:** "Yes, `rm` in the next step removes it." Or "Squash the image," which helps only for future
pulls; copies already pulled still contain it.

**Follow-ups:** Where else do secrets leak? (`ENV` and `ARG` values in the image history, build logs, and environment
variables visible to `docker inspect`.)

## Further reading

- [Docker Engine security](https://docs.docker.com/engine/security/), Docker Docs.
- [OWASP Docker Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html).
- [CIS Docker Benchmark](https://www.cisecurity.org/benchmark/docker), a checklist used in audits.
