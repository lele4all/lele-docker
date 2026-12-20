# Git: `.gitignore` and keeping secrets out

Some files must never be committed: passwords, API keys, local configuration, logs, and build output. This lesson
shows how to keep them out of Git, and what to do when one gets in anyway.

## Learning objectives

- Ignore files and folders with `.gitignore`.
- Share configuration safely with an `.env.example` file.
- Stop tracking a file that was committed by mistake, and know why that is not enough for a secret.

**Self-check:** if you know why `git rm --cached` does not protect a leaked password, skip to the
[next lesson](07-install-docker.md).

## Explanation

A `.gitignore` file lists patterns of files that Git should not track. Commit it, so the whole team ignores the same files.

| Pattern | Ignores |
| --- | --- |
| `.env` | A file named `.env` in any folder |
| `logs/` | Every folder named `logs`, with its content |
| `*.log` | Every file ending in `.log` |
| `# text` | Nothing: a comment |

Applications read secrets, such as a database password, from **environment variables** or a local `.env` file.
The usual pattern, which you will reuse with Docker and Docker Compose:

- `.env` holds real values. It is in `.gitignore` and never committed.
- `.env.example` holds the same keys with fake values. It is committed, so others know which variables to set.

### When a secret is committed

Git keeps every commit forever. Deleting the file, or untracking it with `git rm --cached`, removes it from
*future* commits only: anyone with the history can still read it. And once it is pushed, you must assume it is
already copied.

So the fix for a leaked secret is always the same: **revoke or rotate the secret first** (create a new password or key
and disable the old one). Cleaning the history is optional and comes after. GitHub's
[secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning)
and push protection can stop many secrets before they are pushed.

## Example

In `~/shop-notes`, create the files an application might have:

```bash
cd ~/shop-notes
printf 'DB_PASSWORD=change-me\n' > .env.example
printf 'DB_PASSWORD=not-a-real-password\n' > .env
mkdir -p logs && echo "started" > logs/app.log
git status --short
```

```text
?? .env
?? .env.example
?? logs/
```

`??` means untracked. Add a `.gitignore`:

```bash
cat > .gitignore <<'IGNORE'
# Local configuration with secrets: never commit
.env

# Generated files
logs/
*.log
IGNORE
git status --short
```

```text
?? .env.example
?? .gitignore
```

`.env` and `logs/` are gone from the list. `git check-ignore -v` tells you which rule ignores a file:

```bash
git check-ignore -v .env logs/app.log
```

```text
.gitignore:2:.env       .env
.gitignore:5:logs/      logs/app.log
```

Commit the two files that belong in the repository:

```bash
git add .gitignore .env.example
git commit -m "chore: ignore local env and logs"
```

### Untracking a file committed by mistake

```bash
printf 'api-token-placeholder\n' > token.txt
git add token.txt && git commit -m "chore: add token by mistake"

git rm --cached token.txt          # stop tracking, keep the file on disk
echo "token.txt" >> .gitignore
git add .gitignore && git commit -m "chore: stop tracking token.txt"

git show HEAD~1:token.txt          # the old commit still has it
```

```text
api-token-placeholder
```

The last command proves the point of this lesson: if `token.txt` had held a real token, it would still be readable.
Revoke it.

> **Habit:** run `git status` before every commit, and stage files by name or with `git add -p` instead of `git add .`
> when you are not sure what changed.

## Exercise

Do [exercise 6](exercises/README.md#exercise-6--gitignore-and-secrets).

## Further reading

- [Pro Git, chapter 2.2: Ignoring Files](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository#_ignoring).
- [gitignore templates](https://github.com/github/gitignore), maintained by GitHub.
- [Removing sensitive data from a repository](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository), GitHub Docs.
