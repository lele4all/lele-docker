# Git: repositories and commits

Git records the history of your files so you can see what changed, when, and why, and go back when something
breaks. Every LeLe repository, and almost every software team, uses it.

## Learning objectives

- Configure Git with your name and email.
- Create a repository and record changes as commits.
- Read the state of a repository with `git status`, `git diff`, and `git log`.

**Self-check:** if you can explain the difference between the working tree, the staging area, and a commit,
skip to the [next lesson](03-git-branches-and-merges.md).

## Explanation

Install Git from your package manager (`sudo apt install git` on Ubuntu and WSL2) or from
[git-scm.com](https://git-scm.com/downloads). macOS asks to install the developer tools the first time you type `git`.

A **repository** is a folder whose history Git tracks. The history is stored in a hidden `.git` folder inside it.

A file moves through three places:

```mermaid
flowchart LR
    wt["Working tree<br/>(files you edit)"] -- "git add" --> stage["Staging area<br/>(next commit)"]
    stage -- "git commit" --> repo["Repository history<br/>(commits)"]
```

- The **working tree** is the files as you see them.
- The **staging area** holds the changes that will go into the next commit. It lets you commit some changes and leave others.
- A **commit** is a snapshot of the staged files with an author, a date, a message, and a unique ID (hash).

Good commit messages explain *why*. LeLe uses [Conventional Commits](https://www.conventionalcommits.org/):
a type, a colon, and a short summary, such as `docs: describe products` or `fix: handle empty price`.

## Example

Tell Git who you are, once per machine. Use the email of your GitHub account so your commits are linked to you.
The values below are examples:

```bash
git config --global user.name "Ada Learner"
git config --global user.email "ada@example.com"
git config --global init.defaultBranch main
```

Create a repository and check its state:

```bash
mkdir ~/shop-notes && cd ~/shop-notes
git init
echo "# Shop notes" > README.md
git status
```

```text
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
        README.md

nothing added to commit but untracked files present (use "git add" to track)
```

Stage the file and commit it:

```bash
git add README.md
git commit -m "docs: add README"
```

```text
[main (root-commit) 079f315] docs: add README
 1 file changed, 1 insertion(+)
 create mode 100644 README.md
```

Your hash (`079f315`) will be different: it depends on the content, the author, and the time.

Change the file, look at the change before you commit it, then commit again:

```bash
echo "- Products have a name and a price." >> README.md
git diff
```

```text
diff --git a/README.md b/README.md
index 6862089..a43ddc2 100644
--- a/README.md
+++ b/README.md
@@ -1 +1,2 @@
 # Shop notes
+- Products have a name and a price.
```

```bash
git add README.md
git commit -m "docs: describe products"
git log --oneline
```

```text
19de943 docs: describe products
079f315 docs: add README
```

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--repositories-and-commits).

## Further reading

- [Pro Git, chapter 2: Git Basics](https://git-scm.com/book/en/v2/Git-Basics-Getting-a-Git-Repository).
- [Conventional Commits](https://www.conventionalcommits.org/).
