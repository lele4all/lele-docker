# YAML for Compose files

A Compose file is written in [YAML](https://yaml.org/), a format for structured data that people can read and edit.
You only need a small part of YAML, but you need it exactly: indentation is the syntax.

## Learning objectives

- Write YAML maps, lists, and strings, in block and flow style.
- Use `docker compose config` to check how Compose reads your file.
- Avoid the three most common YAML mistakes in Compose files: tabs, wrong indentation, and unquoted values that change type.

## Explanation

YAML has three building blocks:

| Building block | Looks like | Used in Compose for |
| --- | --- | --- |
| **Map** (keys and values) | `image: alpine:3.25` | Services, options, environment variables |
| **List** (ordered items) | `- echo` on its own line | Ports, commands, volumes |
| **Scalar** (a single value) | `alpine:3.25`, `"50"`, `true` | Every value |

Rules that matter:

- **Indentation shows nesting.** Use spaces, two per level. Tabs are not allowed.
- Items at the same level must start in exactly the same column.
- `#` starts a comment.
- Lists and maps can also be written on one line (flow style): `["echo", "hi"]` and `{ name: shop }`.
  This is the same data, only written differently.

### Values can change type

YAML guesses the type of an unquoted value. `50` becomes a number, `true` a boolean, and `1.10` the number `1.1`.
Compose then converts environment values back to strings, but the original text may already be lost:

```yaml
environment:
  VERSION: 1.10      # the container receives VERSION=1.1
```

**Quote any value that must stay exactly as written**: versions, port mappings, and anything with a leading zero.
`docker compose config` shows the file the way Compose understood it, so use it whenever you are unsure.

## Example

Create a small Compose file with comments that name each building block:

```bash
mkdir -p ~/lele-practice/yaml-basics && cd ~/lele-practice/yaml-basics
cat > compose.yaml <<'YAML'
# A comment starts with #.
services:                       # a map: keys and values
  hello:                        # a map inside a map, indented two spaces
    image: alpine:3.25          # a string, no quotes needed
    command:                    # a list: one "- " item per line
      - echo
      - "Hello from YAML"
    environment:
      SHOP_NAME: LeLe Shop
      MAX_ITEMS: "50"
YAML
docker compose config
```

```text
name: yaml-basics
services:
  hello:
    command:
      - echo
      - Hello from YAML
    environment:
      MAX_ITEMS: "50"
      SHOP_NAME: LeLe Shop
    image: alpine:3.25
    networks:
      default: null
networks:
  default:
    name: yaml-basics_default
```

`docker compose config` removed the comments, sorted the keys, and filled in defaults: a project name taken from the
folder, and a `default` network. You will meet both in level `01`.

Now run the service once and remove what it created:

```bash
docker compose run --rm hello
docker compose down
```

```text
...
Hello from YAML
...
```

Compose also prints progress lines (`Network yaml-basics_default Created`, and so on). They go to standard error and
look slightly different in an interactive terminal.

### Three mistakes and their messages

A tab instead of spaces:

```bash
printf 'services:\n\thello:\n    image: alpine:3.25\n' > tab.yaml
docker compose -f tab.yaml config
```

```text
yaml: line 2: found character that cannot start any token
```

One space too many, so `command` is no longer at the same level as `image`:

```bash
printf 'services:\n  hello:\n    image: alpine:3.25\n     command: echo hi\n' > bad.yaml
docker compose -f bad.yaml config
```

```text
yaml: line 4: mapping values are not allowed in this context
```

Mixing list and map styles in the same block:

```bash
printf 'services:\n  hello:\n    image: alpine:3.25\n    environment:\n      - VERSION=1.10\n      - DEBUG: on\n' > mixed.yaml
docker compose -f mixed.yaml config
```

```text
services.hello.environment.[1]: unexpected type map[string]interface {}
```

The line number in an error is where the parser noticed the problem, which is often the line **after** the mistake.

> `-f <file>` tells Compose which file to read. Without it, Compose looks for `compose.yaml` in the current folder.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--yaml-for-compose-files).

## Further reading

- [Compose file reference](https://docs.docker.com/reference/compose-file/): every key you can use.
- [`docker compose config` reference](https://docs.docker.com/reference/cli/docker/compose/config/).
- [Learn YAML in Y minutes](https://learnxinyminutes.com/yaml/): a one-page tour of the full format.
