# Exercises — 00 Prerequisites

One exercise per lesson. Try each one before you open the solution.

## Exercise 1 — Terminal basics

Lesson: [Terminal basics](../01-terminal-basics.md)

1. In your home folder, create the folder `lele-practice/exercise-1`.
2. Inside it, create `services.txt` with three lines: `catalog`, `orders`, `payments`.
3. Print only the line that contains `order`.
4. Count the lines of the file.
5. Rename the file to `shop-services.txt`, then print the exit code of `cat services.txt`.

<details>
<summary>Solution</summary>

```bash
mkdir -p ~/lele-practice/exercise-1
cd ~/lele-practice/exercise-1
echo "catalog" > services.txt
echo "orders" >> services.txt
echo "payments" >> services.txt
cat services.txt | grep order      # orders  (grep order services.txt also works)
wc -l services.txt                 # 3 services.txt
mv services.txt shop-services.txt
cat services.txt
echo $?                            # 1: the file no longer exists
```

</details>

## Exercise 2 — Repositories and commits

Lesson: [Git: repositories and commits](../02-git-repositories-and-commits.md)

1. Create a new repository `~/lele-practice/exercise-2`.
2. Commit a file `services.txt` with the line `catalog`.
3. Add the line `orders`, look at the change with `git diff`, and commit it.
4. Show the history in one line per commit. You should see two commits.
5. Bonus: change the file again, stage it, and then find the command `git status` suggests to *unstage* it.

<details>
<summary>Solution</summary>

```bash
mkdir -p ~/lele-practice/exercise-2 && cd ~/lele-practice/exercise-2
git init
echo "catalog" > services.txt
git add services.txt
git commit -m "docs: list catalog service"
echo "orders" >> services.txt
git diff                            # shows +orders
git commit -am "docs: list orders service"
git log --oneline                   # two commits, newest first
```

Bonus: after `git add services.txt`, `git status` says `(use "git restore --staged <file>..." to unstage)`.
`git restore --staged services.txt` moves the change back to the working tree without losing it.

</details>

## Exercise 3 — Branches and merges

Lesson: [Git: branches and merges](../03-git-branches-and-merges.md)

In the repository from exercise 2:

1. Create a branch `docs/payments` and add the line `payments` to `services.txt`. Commit.
2. Back on `main`, change the first line from `catalog` to `catalog-api`. Commit.
3. Merge `docs/payments` into `main`. Did Git create a merge commit or fast-forward? Why?
4. Create a branch `docs/rename-orders` that changes `orders` to `order-api`, and on `main` change `orders`
   to `orders-service`. Merge and resolve the conflict by keeping `order-api`.

<details>
<summary>Solution</summary>

```bash
git switch -c docs/payments
echo "payments" >> services.txt
git commit -am "docs: list payments service"

git switch main
sed -i 's/^catalog$/catalog-api/' services.txt    # macOS: sed -i '' ...
git commit -am "docs: rename catalog service"

git merge docs/payments -m "Merge branch 'docs/payments'"
git log --oneline --graph
```

Git creates a **merge commit**, because both branches have new commits. The changes touch different lines,
so there is no conflict.

```bash
git switch -c docs/rename-orders
sed -i 's/^orders$/order-api/' services.txt
git commit -am "docs: rename orders to order-api"
git switch main
sed -i 's/^orders$/orders-service/' services.txt
git commit -am "docs: rename orders to orders-service"
git merge docs/rename-orders        # CONFLICT (content): Merge conflict in services.txt
```

Edit `services.txt` so it reads `catalog-api`, `order-api`, `payments` with no conflict markers, then:

```bash
git add services.txt
git commit -m "Merge branch 'docs/rename-orders'"
git branch -d docs/payments docs/rename-orders
```

</details>

## Exercise 4 — Remotes and pull requests

Lesson: [Git: remotes and pull requests](../04-git-remotes-and-pull-requests.md)

Simulate a team with a bare repository as the remote, so you can do this without GitHub:

1. Create a bare repository `~/lele-practice/remote.git`, add it as `origin` of your exercise 2 repository, and push `main`.
2. Clone it into `~/lele-practice/teammate`. In the clone, add the line `shipping` and push.
3. Back in your repository, run `git fetch` and `git status`. How many commits are you behind?
4. Pull the change.
5. Bonus: push the same repository to a new empty repository on your GitHub account.

<details>
<summary>Solution</summary>

```bash
rm -rf ~/lele-practice/remote.git ~/lele-practice/teammate   # start clean if you tried before
git init --bare ~/lele-practice/remote.git
git -C ~/lele-practice/remote.git rev-parse --is-bare-repository   # must print: true

cd ~/lele-practice/exercise-2
git remote remove origin 2>/dev/null                         # ignore "No such remote" on a first try
git remote add origin ~/lele-practice/remote.git
git push -u origin main

git clone ~/lele-practice/remote.git ~/lele-practice/teammate
cd ~/lele-practice/teammate
echo "shipping" >> services.txt
git commit -am "docs: list shipping service"
git push

cd ~/lele-practice/exercise-2
git fetch
git status        # Your branch is behind 'origin/main' by 1 commit, and can be fast-forwarded.
git pull
```

Bonus: `git remote set-url origin git@github.com:<your-user>/exercise-2.git` and `git push -u origin main`.

**Why a bare repository?** A bare repository has no working tree, only the history (the contents of a
`.git` folder). That is what a server such as GitHub keeps. A normal repository has `main` checked out
in its working tree, so Git refuses a push to that branch, because the files on disk would no longer
match the branch:

```text
! [remote rejected] main -> main (branch is currently checked out)
```

If you see this error, `remote.git` is not bare: it was created with `git init` without `--bare`, or it
already existed. Running `git init --bare` on an existing normal repository does **not** convert it,
and `rev-parse --is-bare-repository` still prints `false`. Delete it and run the solution again from
the first line. Do not set `receive.denyCurrentBranch` to work around the error: that hides the
mismatch instead of fixing it.

</details>

## Exercise 5 — Trunk-based workflow

Lesson: [Git: a trunk-based workflow](../05-git-trunk-based-workflow.md)

Continue with the two clones from exercise 4. Your teammate plays the role of GitHub merging your pull request.

1. In `exercise-2`, update `main`, create `docs/returns`, add the line `returns`, commit, and push the branch.
2. In `teammate`, fetch, squash the branch into `main` with `git merge --squash origin/docs/returns`, commit with the
   message `docs: list returns service (#1)`, push `main`, and delete the remote branch with `git push origin --delete docs/returns`.
3. In `exercise-2`, update `main` and delete the local branch. Which delete command works, and why?

<details>
<summary>Solution</summary>

```bash
cd ~/lele-practice/exercise-2
git switch main && git pull
git switch -c docs/returns
echo "returns" >> services.txt
git commit -am "docs: list returns service"
git push -u origin docs/returns

cd ~/lele-practice/teammate
git switch main && git pull && git fetch
git merge --squash origin/docs/returns
git commit -m "docs: list returns service (#1)"
git push origin main
git push origin --delete docs/returns

cd ~/lele-practice/exercise-2
git switch main
git pull --prune
git branch -d docs/returns    # error: the branch 'docs/returns' is not fully merged.
git branch -D docs/returns
```

`-d` refuses because the squash created a new commit; the branch's own commit is not in `main`. You know the change
was merged, so `-D` is safe.

</details>

## Exercise 6 — `.gitignore` and secrets

Lesson: [Git: `.gitignore` and keeping secrets out](../06-git-ignore-and-secrets.md)

In `exercise-2`:

1. Create `.env` with `PAYMENTS_API_KEY=fake-key-123` and `.env.example` with `PAYMENTS_API_KEY=change-me`.
2. Create `build/output.txt`.
3. Write a `.gitignore` so that `git status --short` lists only `.env.example` and `.gitignore`. Commit both.
4. A teammate says: "I committed `.env` yesterday, but I deleted it today, so we are safe." What do you answer?

<details>
<summary>Solution</summary>

```bash
printf 'PAYMENTS_API_KEY=fake-key-123\n' > .env
printf 'PAYMENTS_API_KEY=change-me\n' > .env.example
mkdir -p build && echo "generated" > build/output.txt
printf '.env\nbuild/\n' > .gitignore
git status --short              # ?? .env.example  and  ?? .gitignore
git add .env.example .gitignore
git commit -m "chore: ignore env file and build output"
```

Answer: deleting the file only affects new commits; the key is still in yesterday's commit, and if it was pushed,
anyone with access may have copied it. Revoke the key and create a new one first. Cleaning the history is optional
and comes after.

</details>

## Exercise 7 — Install Docker

Lesson: [Install Docker](../07-install-docker.md)

1. Run `docker version`. Write down the Client and Server versions.
2. Run `docker run --rm alpine:3.25 cat /etc/os-release`. Which operating system does the container report?
3. Your host may be Windows, macOS, or another Linux. Why does the container report the same thing on every machine?

<details>
<summary>Solution</summary>

1. Both sections should show version 29 or newer. If the Server section fails, start the Engine (see the lesson).
2. The output starts with:

   ```text
   NAME="Alpine Linux"
   ID=alpine
   VERSION_ID=3.25.1
   ```

   The patch number (`3.25.1`) may be higher when you run it.

3. The files a container sees come from its **image**, not from your machine. Every machine that runs `alpine:3.25`
   gets the same files. That is the main reason containers exist, and the subject of the next level.

</details>
