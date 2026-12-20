# 00 — Prerequisites

This topic builds on the first one. There are no new lessons here: check the list below and fill any gap first.

## Learning objectives

- Confirm that you have the skills and tools this topic assumes.

## Expected outcome

You can run, inspect, and clean up containers, and you have a local copy of this repository to build the examples from.

## Estimated time

15 minutes, plus any lesson you need to review.

## Checklist

| You need to | Where it is taught |
| --- | --- |
| Use the terminal and Git | [01-containers / 00 — Prerequisites](../../01-containers/00-prerequisites/README.md) |
| Have Docker Engine 29 or Docker Desktop installed | [Install Docker](../../01-containers/00-prerequisites/07-install-docker.md) |
| Run containers, publish a port, read logs | [01-containers / 01 — Beginner](../../01-containers/01-beginner/README.md) |
| Pull images by tag and digest, and know why `latest` is avoided | [Pulling images](../../01-containers/01-beginner/05-pulling-images.md) |
| Use environment variables and clean up images | [01-containers / 02 — Intermediate](../../01-containers/02-intermediate/README.md) |

Also useful, not required: [PID 1 and signals](../../01-containers/03-advanced/01-pid-1-and-signals.md), which explains
why the example applications handle `SIGTERM`.

## Get the examples

```bash
git clone https://github.com/lele4all/lele-docker.git
cd lele-docker/02-images
```

A code editor helps: any editor works. [Visual Studio Code](https://code.visualstudio.com/) has a free Docker extension
that highlights Dockerfile mistakes as you type.
