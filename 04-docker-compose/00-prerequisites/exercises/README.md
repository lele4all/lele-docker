# Exercises — 00 Prerequisites

One exercise per lesson. Try each one before you open the solution.

## Exercise 1 — Check your setup

Lesson: [Check your Compose setup](../01-check-your-setup.md)

1. Print the installed Compose version. Is it v5?
2. A colleague's README says `docker-compose up -d`. Which command do you type instead?
3. A project folder contains both `compose.yaml` and `docker-compose.yml`. Which one does `docker compose up` read?

<details>
<summary>Solution</summary>

```bash
docker compose version     # Docker Compose version v5.7.1 (any v5.x is fine)
```

1. Yes, if the output starts with `v5`.
2. `docker compose up -d`: the plugin understands the same subcommands and file format as v1.
3. `compose.yaml`: it is the preferred name and is found first. Compose prints a warning that it found more than one
   file. Keep only `compose.yaml` to avoid confusion.

</details>

## Exercise 2 — YAML for Compose files

Lesson: [YAML for Compose files](../02-yaml-basics.md)

1. In `~/lele-practice/compose-00`, write a `compose.yaml` with one service `greeter` that uses `alpine:3.25`, sets
   `SHOP_NAME` to `LeLe Shop` and `APP_VERSION` to `2.10`, and runs `printenv APP_VERSION SHOP_NAME` written as a
   flow-style list.
2. Check it with `docker compose config --quiet`, then run it once with `docker compose run --rm greeter`.
3. Remove the quotes around `2.10` and run it again. What changed, and why?
4. Fix this file so that `docker compose -f broken.yaml config --quiet` succeeds:

   ```yaml
   services:
     web:
       image: nginx:1.30-alpine
        ports:
       - 8080:80
   ```

<details>
<summary>Solution</summary>

```bash
mkdir -p ~/lele-practice/compose-00 && cd ~/lele-practice/compose-00
cat > compose.yaml <<'YAML'
services:
  greeter:
    image: alpine:3.25
    command: ["printenv", "APP_VERSION", "SHOP_NAME"]
    environment:
      SHOP_NAME: LeLe Shop
      APP_VERSION: "2.10"
YAML
docker compose config --quiet     # no output means the file is valid
docker compose run --rm greeter
```

```text
2.10
LeLe Shop
```

Without quotes, the output is `2.1`: YAML read `2.10` as a number and dropped the trailing zero before Compose turned it
back into a string. Quote versions.

The broken file has `ports` one space too far right, and its list item is not indented below it. Fixed:

```yaml
services:
  web:
    image: nginx:1.30-alpine
    ports:
      - "8080:80"
```

Quoting `"8080:80"` is not required with Compose v5, but it is a good habit for every port mapping.
Clean up with `docker compose down`.

</details>
