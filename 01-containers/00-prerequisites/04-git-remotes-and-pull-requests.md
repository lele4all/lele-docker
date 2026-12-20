# Git: remotes and pull requests

A **remote** is a copy of your repository on another machine, usually GitHub. Remotes let you back up your work,
share it, and review changes with others through **pull requests**.

## Learning objectives

- Connect a local repository to a remote and push commits to it.
- Bring other people's commits into your repository with `git fetch` and `git pull`.
- Explain what a pull request is and how a review works.

**Self-check:** if you have opened a pull request on GitHub and updated your local `main` after it was merged,
skip to the [next lesson](05-git-trunk-based-workflow.md).

## Explanation

Git is distributed: every clone has the full history. GitHub hosts a shared copy that everyone pushes to and pulls from.
By convention the main remote is called `origin`.

| Command | What it does |
| --- | --- |
| `git remote add origin <url>` | Register a remote |
| `git push -u origin main` | Send your commits; `-u` remembers the remote so later you only type `git push` |
| `git fetch` | Download new commits from the remote without changing your files |
| `git pull` | Fetch, then merge the remote branch into yours |
| `git clone <url>` | Copy a remote repository to your machine, with `origin` already set |

A **pull request** (PR) asks to merge one branch into another on GitHub. It shows the diff, runs automated checks
(CI), and lets reviewers comment and approve before anything reaches `main`. Pull requests are the place where teams
share knowledge and catch mistakes, so a good PR is small and explains *why* the change is needed.

```mermaid
sequenceDiagram
    participant You
    participant GitHub
    participant Reviewer
    You->>GitHub: git push -u origin docs/payments
    You->>GitHub: Open a pull request
    GitHub->>GitHub: Run checks (CI)
    Reviewer->>GitHub: Review and approve
    You->>GitHub: Merge
    You->>You: git switch main and git pull
```

## Example

### 1. Create a GitHub account and sign in from the terminal

1. Create a free account at [github.com](https://github.com/signup).
2. Set up authentication. GitHub does not accept your password from `git`. Follow
   [Connecting to GitHub with SSH](https://docs.github.com/en/authentication/connecting-to-github-with-ssh), or install the
   [GitHub CLI](https://cli.github.com/) and run `gh auth login`, which configures HTTPS credentials for you.

### 2. Push your repository

On GitHub, create a new **empty** repository named `shop-notes` (no README, no license), then connect and push.
Replace `<your-user>` with your GitHub user name:

```bash
cd ~/shop-notes
git remote add origin git@github.com:<your-user>/shop-notes.git   # SSH
# or: git remote add origin https://github.com/<your-user>/shop-notes.git
git remote -v
git push -u origin main
```

```text
To github.com:<your-user>/shop-notes.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

`git status` now also compares your branch with the remote:

```text
On branch main
Your branch is up to date with 'origin/main'.
```

### 3. Bring in changes from others

When someone else pushes, `git fetch` shows that you are behind, and `git pull` brings the commits in:

```bash
git fetch
git status            # Your branch is behind 'origin/main' by 1 commit, and can be fast-forwarded.
git pull
```

You can try this alone: on GitHub, edit `README.md` in the browser and commit, then run the commands above.

### 4. Open a pull request

```bash
git switch -c docs/payments
printf '\n## Payments\n\nA payment belongs to one order.\n' >> README.md
git commit -am "docs: describe payments"
git push -u origin docs/payments
```

Git prints a link to create a pull request. Open it, or go to your repository on GitHub and select
**Compare & pull request**. Write a title and a description that says what changed and why, then select
**Create pull request**. The next lesson covers how to merge it and what to do afterwards.

> **Practice without GitHub:** a bare repository on your own disk works as a remote:
> `git init --bare ~/remote.git` and `git remote add origin ~/remote.git`. Exercise 4 uses this.

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--remotes-and-pull-requests).

## Further reading

- [About pull requests](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests), GitHub Docs.
- [Pro Git, chapter 2.5: Working with Remotes](https://git-scm.com/book/en/v2/Git-Basics-Working-with-Remotes).
