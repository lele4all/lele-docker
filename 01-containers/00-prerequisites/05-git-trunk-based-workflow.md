# Git: a trunk-based workflow

A workflow is the set of rules a team follows for branches and merges. LeLe and many high-performing teams use
**trunk-based development**: everyone integrates small changes into `main` (the trunk) at least daily.

## Learning objectives

- Explain trunk-based development and why teams prefer short-lived branches.
- Follow the daily loop: update `main`, branch, commit, push, pull request, merge, clean up.
- Clean up a local branch after a squash merge.

**Self-check:** if you know why `git branch -d` refuses to delete a branch after a squash merge, skip to the
[next lesson](06-git-ignore-and-secrets.md).

## Explanation

Long-lived branches drift away from `main`. The longer they live, the bigger and riskier the final merge.
Trunk-based development avoids that:

- `main` is always releasable, protected by automated checks.
- Branches are short-lived: hours or a day or two, one small change each.
- Every change reaches `main` through a reviewed pull request with green checks.
- Unfinished features hide behind configuration or feature flags instead of waiting on a branch.

```mermaid
gitGraph
    commit id: "A"
    branch docs/orders
    commit id: "orders"
    checkout main
    merge docs/orders
    branch docs/payments
    commit id: "payments"
    checkout main
    merge docs/payments
    commit id: "B"
```

Many teams, LeLe included, merge pull requests with **Squash and merge**: GitHub combines the branch's commits into
one new commit on `main`. History stays linear and each commit on `main` is one reviewed change.

Branch names in LeLe say what kind of change it is: `docs/<topic>`, `feat/<topic>`, `fix/<topic>`, `ci/<topic>`.

## Example

The daily loop, continuing from the `docs/payments` pull request of the previous lesson:

```bash
# 1. Start from an up-to-date main
git switch main
git pull

# 2. Branch, commit, push, open a pull request (done in the previous lesson)

# 3. After the pull request is merged on GitHub with "Squash and merge"
git switch main
git pull --prune        # --prune also forgets remote branches deleted on GitHub
```

```text
From github.com:<your-user>/shop-notes
 - [deleted]         (none)     -> origin/docs/payments
   60a2553..a614523  main       -> origin/main
Updating 60a2553..a614523
Fast-forward
 README.md | 4 ++++
 1 file changed, 4 insertions(+)
```

Now delete the local branch:

```bash
git branch -d docs/payments
```

```text
error: the branch 'docs/payments' is not fully merged.
If you are sure you want to delete it, run 'git branch -D docs/payments'
```

This is expected. A squash merge creates a **new** commit on `main`, so Git does not see the branch's own commits
in `main`. You checked on GitHub that the pull request was merged, so force the deletion:

```bash
git branch -D docs/payments
git log --oneline -1    # a614523 docs: describe payments (#1)
```

GitHub adds the pull request number, `(#1)`, to the squashed commit message, so you can always find the review.

## Exercise

Do [exercise 5](exercises/README.md#exercise-5--trunk-based-workflow).

## Further reading

- [Trunk Based Development](https://trunkbaseddevelopment.com/).
- [About merge methods on GitHub](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github).
- LeLe's own decision: [ADR-0007, trunk-based development](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0007-trunk-based-development.md).
