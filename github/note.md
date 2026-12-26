# Git & GitHub — Advanced Revision Notes

A practical reference for branching, merging, rebasing, stashing, undoing changes, and recovering lost commits.

---

## 1. Merge vs. Rebase

Both `git merge` and `git rebase` integrate changes from one branch into another, but they handle commit history differently.

### How `git merge` Works
- Combines two branches by creating a **merge commit** (when histories have diverged).
- Preserves the exact chronological and branching history.

```bash
git switch main
git merge feature/docker
```

### How `git rebase` Works
When you run `git rebase main` while on a feature branch (e.g., `feature/docker`):
1. Git temporarily sets aside the commits made on `feature/docker`.
2. It moves `feature/docker` to the latest commit on `main`.
3. It replays your feature commits **on top of** `main`'s latest commits, creating new commit hashes and a **linear history**.

```text
Before rebase:
main:           A --- B --- C
                       \
feature/docker:         D --- E

After `git rebase main` (on feature/docker):
main:           A --- B --- C
                             \
feature/docker:               D' --- E'
```

```bash
git switch feature/docker
git rebase main
```

### When to Use Merge vs. Rebase

| Scenario | Use | Why |
| :--- | :--- | :--- |
| Integrating a finished feature into a shared `main` | **Merge** | Preserves true project history and avoids rewriting shared commits |
| Updating a local feature branch before opening a PR | **Rebase** | Creates a clean, linear history that is easy for the team to review |
| Branch already pushed & used by teammates | **Merge** (never rebase) | Rebase rewrites commit hashes and breaks collaborators' local copies |

> **Golden Rule of Rebase:** Never rebase a branch that other people are working on.

### Interactive Rebase (`git rebase -i`)
Clean up, squash, or reword local commits before opening a Pull Request:

```bash
git rebase -i HEAD~3
```

| Action | Effect |
| :--- | :--- |
| `pick` | Keep commit as-is |
| `reword` | Keep changes, edit commit message |
| `squash` | Combine into previous commit and edit message |
| `fixup` | Combine into previous commit and discard this commit's message |
| `drop` | Remove the commit |

> After rebasing a personal remote branch, push safely with `git push --force-with-lease` instead of `--force` so you don't accidentally overwrite someone else's commits.

---

## 2. `git stash` (Saving Unfinished Work)

Use `git stash` when you are mid-way through work on a branch and need to switch to another branch **without committing incomplete code**.

```bash
git stash push -m "wip: docker notes"   # Save tracked changes to stash stack
git stash -u                            # Include untracked files too
git stash list                          # View saved stashes
git switch main                         # Work on another branch and commit
git switch feature/docker               # Return to your original branch
git stash pop                           # Re-apply latest stash and remove it from stack
```

- `git stash apply` — re-applies the stash **without** deleting it from `stash list`.
- `git stash drop stash@{0}` — deletes a specific stash entry.

---

## 3. `git reset` vs. `git revert`

### `git reset` (Moves Branch Pointer Backward)
`git reset` rewrites history by moving the current branch pointer back to an earlier commit. Its three modes control what happens to the **staging area (index)** and **working directory**:

| Command | Branch Pointer | Staging Area (Index) | Working Directory | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| `git reset --soft HEAD~1` | Moves back | **Kept staged** | Kept | Re-do commit message or combine commits |
| `git reset --mixed HEAD~1` *(default)* | Moves back | **Unstaged** | Kept | Unstage files and edit before recommitting |
| `git reset --hard HEAD~1` | Moves back | **Discarded** | **Discarded** | Completely wipe local commits and changes |

> **Warning:** Avoid `git reset` on commits that are already pushed to a shared branch.

### `git revert` (Safe Undo for Shared Branches)
`git revert` does **not** move the branch pointer backward or erase history. Instead, it creates a **new commit** that applies the inverse of a previous commit.

```bash
git revert <commit-hash>
```

- **Use `git revert`** on `main` or any shared branch so history remains intact for teammates.
- **Use `git reset`** only on local, unpushed commits.

---

## 4. `git reflog` (Recovering Lost Commits)

`git reflog` records every time `HEAD` or a branch tip changes locally—even after `git reset --hard`, a bad `git rebase`, or deleting a branch.

```bash
git reflog                              # Show recent HEAD movements with commit hashes
git reset --hard HEAD@{2}               # Restore current branch to an earlier reflog state
git switch -c recovered-work <hash>     # Or rescue a lost commit onto a new branch
```

> Reflog entries are local to your machine and eventually expire (typically after 90 days for reachable / 30 days for unreachable commits).

---

## 5. Other Useful Advanced Git Commands

| Command | Purpose |
| :--- | :--- |
| `git cherry-pick <hash>` | Copy one specific commit from another branch onto the current branch |
| `git bisect start` / `bad` / `good` | Binary-search commit history to pinpoint which commit introduced a bug |
| `git log --oneline --graph --all` | Visualize branches, merges, and commit history cleanly in the terminal |
| `git show <hash>` | Inspect the metadata and diff of a single commit |
| `git diff --staged` | Preview staged changes before running `git commit` |
| `git fetch --prune` | Download remote updates and clean up deleted remote-tracking branches without merging |
| `git clean -fdn` / `git clean -fd` | Preview (`-n`) and delete untracked files and directories |
