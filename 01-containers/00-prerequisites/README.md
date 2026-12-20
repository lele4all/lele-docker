# 00 — Prerequisites

Get the tools and background you need before you run your first container: the terminal, Git and GitHub, and Docker itself.

## Learning objectives

By the end of this level you will be able to:

- Navigate folders and create, read, copy, move, and delete files from the terminal.
- Track your work with Git: commits, branches, merges, and merge conflicts.
- Share work on GitHub with remotes and pull requests, following a trunk-based workflow.
- Keep secrets and generated files out of Git with `.gitignore`.
- Install Docker and confirm that it runs a container.

## Expected outcome

You have a working terminal, Git configured with your name and email, a GitHub account, and Docker printing
`Hello from a container` on your machine.

## Estimated time

6–8 hours. Skip any lesson you already know: each one starts with a short self-check.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Terminal basics](01-terminal-basics.md) | 1 h |
| 2 | [Git: repositories and commits](02-git-repositories-and-commits.md) | 1 h |
| 3 | [Git: branches and merges](03-git-branches-and-merges.md) | 1 h |
| 4 | [Git: remotes and pull requests](04-git-remotes-and-pull-requests.md) | 1 h |
| 5 | [Git: a trunk-based workflow](05-git-trunk-based-workflow.md) | 45 min |
| 6 | [Git: `.gitignore` and keeping secrets out](06-git-ignore-and-secrets.md) | 45 min |
| 7 | [Install Docker](07-install-docker.md) | 1–2 h |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

The five Git lessons cover what you need for LeLe and for most teams. For more depth, read the free
[Pro Git book](https://git-scm.com/book/en/v2).

## Your environment

All commands use a Bash-compatible shell:

| Platform | Terminal to use |
| --- | --- |
| Linux | Your distribution's terminal |
| Windows | Ubuntu inside WSL2 (installed in [lesson 7](07-install-docker.md#windows)) |
| macOS | Terminal (zsh works the same for every command here) |

Commands were run with Git 2.43 and Docker Engine 29. Newer versions may word some messages differently;
the behavior is the same.
