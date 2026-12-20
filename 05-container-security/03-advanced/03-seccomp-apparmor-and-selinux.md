# Seccomp, AppArmor, and SELinux

Capabilities decide which privileged actions root may take. Two more kernel features filter what **any** process in
the container may do: seccomp filters system calls, and a mandatory access control system (AppArmor or SELinux)
filters access to files and other resources. Docker turns them on by default, so the most common mistake is turning
them off.

## Learning objectives

- Explain what a system call is and what Docker's default seccomp profile blocks.
- Tell when a failure comes from seccomp, and why `seccomp=unconfined` is the wrong fix.
- Write and apply a small custom seccomp profile.
- Explain the role of AppArmor and SELinux, and check which one your Engine uses.

## Explanation

### Seccomp

Every action a program takes on the system (opening a file, creating a process, mounting) is a **system call** into
the kernel. Linux has more than 400 of them, and a kernel bug in any one is a way out of the container.
**Seccomp** (secure computing mode) lets a process install a filter that allows, denies, or kills on each call.

Docker applies a [default seccomp profile](https://github.com/moby/profiles/blob/main/seccomp/default.json) to every
container. It is an **allowlist**: about 360 common system calls are always allowed, a few dozen more only when the
container has the matching capability, and everything else is denied. Denied by default are, for example, `reboot`,
`kexec_load`, `bpf`, `add_key`, `mount`, and creating namespaces with `unshare`. That is why `--cap-add SYS_ADMIN` made
`mount` work in the [previous lesson](02-linux-capabilities.md): the profile allows it again for that capability.

| Option | Effect |
| --- | --- |
| (nothing) | Docker's default profile |
| `--security-opt seccomp=profile.json` | Your own profile instead of the default |
| `--security-opt seccomp=unconfined` | No filtering at all. Avoid it |
| `--privileged` | Also disables seccomp |

A blocked call fails with `Operation not permitted` (`EPERM`), the same message as a missing capability or file
permission. To tell them apart, run the same command once with `seccomp=unconfined` **as a diagnosis**, never as the
fix. The fix is a profile that allows the one call you need.

### AppArmor and SELinux

Mandatory access control (MAC) adds rules that even root cannot override, mostly about files and mounts.
Which one you have depends on the host distribution:

| Host | MAC system | Docker's default |
| --- | --- | --- |
| Ubuntu, Debian | AppArmor | The `docker-default` profile, for example it denies writing to parts of `/proc` and `/sys` |
| Fedora, RHEL, CentOS Stream | SELinux | Container processes get the `container_t` type and cannot touch host files that are not labeled for containers |
| Others, many VMs and CI runners | Often none | Only seccomp and capabilities apply |

With SELinux, bind mounts need a label: add `:z` (shared) or `:Z` (private) to the `-v` option, for example
`-v "$PWD:/data:Z"`. Writing your own AppArmor or SELinux policy is beyond this level.

### Defense in depth

```mermaid
flowchart LR
    p["Process in a container"] --> u["User ID<br/>(--user, userns)"]
    u --> c["Capabilities<br/>(--cap-drop)"]
    c --> s["Seccomp<br/>(system calls)"]
    s --> m["AppArmor or SELinux<br/>(files, mounts)"]
    m --> k["Host kernel"]
```

Each layer stops a different kind of mistake. An attack that gets through one should still hit the next.

## Example

### Check what your Engine enforces

```bash
docker info --format '{{json .SecurityOptions}}'
docker run --rm alpine:3.25 grep Seccomp: /proc/self/status
docker run --rm --privileged alpine:3.25 grep Seccomp: /proc/self/status
```

```text
["name=seccomp,profile=builtin"]
Seccomp: 2
Seccomp: 0
```

`2` means a seccomp filter is active, `0` none. This machine has no MAC system. On Ubuntu the first list also contains
`name=apparmor`, and on Fedora `name=selinux`.

### A call the default profile blocks

`unshare -r` creates a new user namespace, a common first step of container escapes:

```bash
docker run --rm alpine:3.25 unshare -r id
docker run --rm --security-opt seccomp=unconfined alpine:3.25 unshare -r id
```

```text
unshare: unshare(0x10000000): Operation not permitted
uid=0(root) gid=0(root) groups=0(root),0(root),65534(nobody),65534(nobody),65534(nobody),65534(nobody),65534(nobody),65534(nobody),65534(nobody),65534(nobody),65534(nobody),65534(nobody)
```

Same user, same capabilities: only seccomp changed. The second result depends on the host and may still fail where the
host restricts user namespaces, for example through AppArmor on recent Ubuntu releases.

### A custom profile

Write a profile that denies changing file permissions (`chmod` and its variants), and allows everything else:

```bash
cat > no-chmod.json <<'EOF'
{
  "defaultAction": "SCMP_ACT_ALLOW",
  "syscalls": [
    {
      "names": ["chmod", "fchmod", "fchmodat", "fchmodat2"],
      "action": "SCMP_ACT_ERRNO",
      "errnoRet": 1
    }
  ]
}
EOF
docker run --rm --security-opt seccomp=no-chmod.json alpine:3.25 sh -c 'touch /f; chmod 600 /f; ls -l /f'
```

```text
chmod: /f: Operation not permitted
-rw-r--r--    1 root     root             0 Dec 20 04:15 /f
```

`errnoRet: 1` is `EPERM`. This profile is a **denylist** to keep the example short, and it **replaces** the default
profile, so every call Docker usually blocks is allowed again. For real use, start from a copy of the default profile
and remove or add single calls, so you only ever narrow it.

### Read the options back

```bash
docker run -d --name sleeper --security-opt seccomp=unconfined --security-opt no-new-privileges alpine:3.25 sleep 300
docker inspect sleeper --format '{{json .HostConfig.SecurityOpt}}'
docker rm -f sleeper
```

```text
["seccomp=unconfined","no-new-privileges"]
```

A review or an audit script can look for `seccomp=unconfined`, `apparmor=unconfined`, and `--privileged`
(`{{.HostConfig.Privileged}}`) in exactly this way.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--seccomp-apparmor-and-selinux).

## Further reading

- [Seccomp security profiles for Docker](https://docs.docker.com/engine/security/seccomp/), Docker Docs.
- [AppArmor security profiles for Docker](https://docs.docker.com/engine/security/apparmor/), Docker Docs.
- [`seccomp(2)`](https://man7.org/linux/man-pages/man2/seccomp.2.html), the system call behind it.
