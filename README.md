# lele-docker

<p align="center">
  <img src="docs/assets/lele-docker-logo.png" alt="LeLe logo: an open book drawn as a network of nodes above stacked containers, with the text lele, Let's Learn!" width="280">
</p>

**lele-docker = Let's Learn Docker.**

lele-docker was created to help students and technology professionals learn Docker through practice and walk into
technical interviews with confidence. You will run containers, build images, connect services, and compose a real
application, step by step, from your first `docker run` to production concerns. Every topic includes hands-on exercises,
challenges, and interview questions that focus on understanding *why*, not memorizing commands.

*Learn by doing. Build by practicing. Grow by sharing.*

Part of [LeLe (Let's Learn)](https://github.com/lele4all/lele-playground). Start at the playground if you are new to LeLe.

## Who is it for

lele-docker is for anyone who wants to learn Docker in a practical way:

- **Students and beginners** with basic programming knowledge who want to understand containers from scratch.
- **Developers** who use Docker day to day but want to understand what happens under the hood.
- **Professionals preparing for interviews** who need to explain containers, images, and Compose with confidence.

**No prior experience required.** You do not need to know Git, the terminal, or Docker yet. The
[`00-prerequisites`](01-containers/00-prerequisites/README.md) level of the first topic walks you through everything you need
before your first `docker run`.

## Topics

Work through the topics in order. Each topic has its own levels, from `00-prerequisites` to `05-real-world-projects`,
and skips the levels that do not apply ([repository layout](https://github.com/lele4all/lele-playground/blob/main/docs/conventions/repository-layout.md)).

| Topic | What you will learn |
| --- | --- |
| `01-containers` | Terminal and Git basics, installing Docker, running and managing containers |
| `02-images` | Writing Dockerfiles, layers and caching, multi-stage builds, smaller and safer images |
| `03-networking-and-storage` | Ports, networks, service discovery, volumes, and bind mounts |
| `04-docker-compose` | Multi-service applications with Compose, and the first guided project |
| `05-container-security` | Hardening, scanning, and threat modeling containers (advanced and expert levels) |

Topic folders appear as their first lessons are published. Progress is shown by level, not by maturity labels:

| Topic | 00 | 01 | 02 | 03 | 04 | 05 |
| --- | :-: | :-: | :-: | :-: | :-: | :-: |
| [`01-containers`](01-containers/README.md) | ✅ | ✅ | ✅ | ✅ | | |
| [`02-images`](02-images/README.md) | ✅ | ✅ | ✅ | ✅ | | |
| [`03-networking-and-storage`](03-networking-and-storage/README.md) | ✅ | ✅ | ✅ | ✅ | | |
| [`04-docker-compose`](04-docker-compose/README.md) | ✅ | ✅ | ✅ | ✅ | | |
| [`05-container-security`](05-container-security/README.md) | | | | ✅ | | |

Levels: `00` prerequisites · `01` beginner · `02` intermediate · `03` advanced · `04` expert · `05` real-world projects.
See [what you achieve at each level](https://github.com/lele4all/lele-playground/blob/main/docs/conventions/repository-layout.md#levels-are-applied-per-topic).

Status: ✅ available · 🚧 in progress · blank: not started.

## Learning environment

Everything runs locally and for free. No cloud account is needed.

| Platform | Supported setup |
| --- | --- |
| Linux | Docker Engine |
| Windows | Docker Engine inside WSL2, or Docker Desktop |
| macOS | Docker Desktop |

Docker Desktop is free for personal use, education, non-commercial open source, and small businesses.
Larger companies need a paid subscription; see the [Docker Desktop license terms](https://docs.docker.com/subscription/desktop-license/).
Docker Engine on Linux or WSL2 is free for everyone. Details are in [ADR-0003](docs/adr/0003-supported-learner-environments.md).

Examples are written for Docker Engine 29 and Docker Compose v5, and every command is run by the author before publication.

## Interview preparation

Each topic has an `interview/` folder with questions, the reasoning behind good answers, and likely follow-up questions.

## Decisions

Decisions specific to this repository are recorded in [docs/adr/](docs/adr/README.md).
Ecosystem-wide decisions live in [lele-playground](https://github.com/lele4all/lele-playground/tree/main/docs/adr).

## Contributing

Questions and ideas are welcome in [Discussions](https://github.com/lele4all/lele-playground/discussions), and problems in issues.
Pull requests are welcome too: fix a typo or a broken command directly, and open an issue first for a new lesson or exercise.
See the [contribution guide](https://github.com/lele4all/.github/blob/main/CONTRIBUTING.md).
AI coding agents should read [AGENTS.md](AGENTS.md).

## License

- Code: [MIT License](LICENSE)
- Educational content and documentation: [Creative Commons Attribution 4.0 International](LICENSE-DOCS)

## Trademarks

lele-docker is an independent, open-source learning project. It is not affiliated with, sponsored by, or endorsed by Docker, Inc.
Docker and the Docker logo are trademarks or registered trademarks of Docker, Inc. in the United States and/or other
countries. The name is used here only to describe the technology the lessons teach.
