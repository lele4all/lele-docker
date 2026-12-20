# Git: branches and merges

Branches let you work on a change without disturbing the main line of work, then bring it back with a merge.

## Learning objectives

- Create, switch, and delete branches.
- Merge a branch and recognize a fast-forward merge and a merge commit.
- Resolve a merge conflict.

**Self-check:** if you have resolved a merge conflict before, skip to the [next lesson](04-git-remotes-and-pull-requests.md).

## Explanation

A **branch** is a movable name that points to a commit. `main` is the default branch. When you commit, the current
branch moves forward to the new commit. Creating a branch is instant: Git copies nothing.

A **merge** brings the commits of one branch into another:

- **Fast-forward:** if `main` has no new commits since the branch started, Git just moves `main` forward.
- **Merge commit:** if both branches have new commits, Git creates a commit with two parents.
- **Conflict:** if both branches changed the same lines, Git cannot choose. It marks the lines and asks you to decide.

```mermaid
gitGraph
    commit id: "add README"
    commit id: "describe products"
    branch docs/orders
    commit id: "describe orders"
    checkout main
    merge docs/orders
```

## Example

Continue in the `~/shop-notes` repository from the previous lesson.

Create a branch, commit on it, and merge it:

```bash
git switch -c docs/orders              # create the branch and switch to it
printf '\n## Orders\n\nAn order has one or more products.\n' >> README.md
git commit -am "docs: describe orders" # -a stages every tracked file that changed
git switch main
git merge docs/orders
```

```text
Updating 19de943..0817b4d
Fast-forward
 README.md | 4 ++++
 1 file changed, 4 insertions(+)
```

The branch's work is now in `main`, so delete the branch:

```bash
git branch -d docs/orders
```

### A merge conflict

Change the same line on two branches:

```bash
git switch -c docs/price-currency
sed -i 's/a price\./a price in euros./' README.md
git commit -am "docs: set price currency to euros"

git switch main
sed -i 's/a price\./a price in US dollars./' README.md
git commit -am "docs: set price currency to US dollars"

git merge docs/price-currency
```

> **macOS:** the built-in `sed` needs an empty argument after `-i`: `sed -i '' 's/.../.../' README.md`.
> You can also edit the file in your editor.

```text
Auto-merging README.md
CONFLICT (content): Merge conflict in README.md
Automatic merge failed; fix conflicts and then commit the result.
```

Git marks the conflict in the file:

```text
# Shop notes
<<<<<<< HEAD
- Products have a name and a price in US dollars.
=======
- Products have a name and a price in euros.
>>>>>>> docs/price-currency
```

The part between `<<<<<<< HEAD` and `=======` is what `main` has; the rest is what the branch has.
Edit the file so it contains the text you want and no markers, for example keep the euros line. Then finish the merge:

```bash
git add README.md
git commit -m "Merge branch 'docs/price-currency'"
git branch -d docs/price-currency
git log --oneline --graph
```

```text
*   a4b5e8f Merge branch 'docs/price-currency'
|\
| * 7f6a52d docs: set price currency to euros
* | 1661fd2 docs: set price currency to US dollars
|/
* 0817b4d docs: describe orders
* 19de943 docs: describe products
* 079f315 docs: add README
```

If you start a merge and want to undo it, `git merge --abort` returns to the state before the merge.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--branches-and-merges).

## Further reading

- [Pro Git, chapter 3: Git Branching](https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell).
