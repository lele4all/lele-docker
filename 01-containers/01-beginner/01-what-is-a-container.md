# What is a container?

Before you type more `docker` commands, it helps to know what actually happens when a container starts.

## Learning objectives

- Explain what a container is and what problem it solves.
- Compare containers with virtual machines: what is isolated, and what is shared.
- Explain the difference between an image and a container.

## Explanation

### The problem

An application needs more than its code: a runtime (Python, Java, Node.js), system libraries, configuration, and
specific versions of all of them. "It works on my machine" happens when those differ between machines.

A **container** packages the application with everything it needs and runs it as an **isolated process** on the
host. The same container runs the same way on your laptop, in CI, and in production.

### Container versus virtual machine

```mermaid
flowchart TB
    subgraph vm["Virtual machines"]
        direction TB
        a1["App A"] --> g1["Guest OS + kernel"]
        a2["App B"] --> g2["Guest OS + kernel"]
        g1 --> hv["Hypervisor"]
        g2 --> hv
        hv --> h1["Host hardware"]
    end
    subgraph ct["Containers"]
        direction TB
        c1["App A + libraries"] --> eng["Container runtime"]
        c2["App B + libraries"] --> eng
        eng --> k["Host OS kernel (shared)"]
        k --> h2["Host hardware"]
    end
```

| | Virtual machine | Container |
| --- | --- | --- |
| Isolates | A whole computer, with its own kernel | A process: its files, process list, network, and resource limits |
| Shares with the host | Only the hardware | The **kernel** |
| Starts in | Seconds to minutes | Milliseconds to seconds |
| Typical size | Gigabytes | Megabytes |
| Isolation strength | Strong: a kernel boundary | Weaker: a kernel bug can affect every container |

Linux features make the isolation: **namespaces** give a process its own view (files, process IDs, network,
host name), and **cgroups** limit how much CPU and memory it can use. Level `04-expert` looks at them in detail.

On Windows and macOS, Docker runs a small Linux virtual machine and your containers share *its* kernel.

### Image and container

- An **image** is a read-only template: a file system plus settings such as the command to run. You download it
  from a registry or build it.
- A **container** is a running (or stopped) instance of an image, with a thin writable layer on top.

One image can start many containers, the way one class can create many objects. Changes made inside a container stay
in that container's writable layer; they never change the image.

## Example

Look at what a container shares and what it does not:

```bash
uname -r                                    # kernel version of the host
docker run --rm alpine:3.25 uname -r        # kernel version seen by the container
```

```text
6.18.44-fc-v3140
6.18.44-fc-v3140
```

The same kernel: a container is not a virtual machine. Your version will differ from this one.

```bash
docker run --rm alpine:3.25 ps
```

```text
PID   USER     TIME  COMMAND
    1 root      0:00 ps
```

Your host runs hundreds of processes, but the container sees only its own. The command it runs is process 1.

Each container also gets its own file system from the image. A file created in one container does not exist in the next:

```bash
docker run --rm alpine:3.25 sh -c 'touch /hello.txt && ls /hello.txt'   # /hello.txt
docker run --rm alpine:3.25 ls /hello.txt
```

```text
ls: /hello.txt: No such file or directory
```

Each `docker run` created a **new** container from the unchanged image. Keeping data across containers is what
volumes are for, in `03-networking-and-storage`.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--what-is-a-container).

## Further reading

- [What is a container?](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/), Docker Docs.
- [What is an image?](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-an-image/), Docker Docs.
