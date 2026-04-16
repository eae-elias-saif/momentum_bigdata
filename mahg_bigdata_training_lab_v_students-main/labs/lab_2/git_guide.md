# Git Basics Guide (ManTradeCoin Lab)

This guide covers the **basic Git operations** you will use throughout the ManTradeCoin labs:

- clone, status, add, commit
- branch creation and switching (checkout / switch)
- pull, push, fetch
- merge
- resolving basic conflicts
- syncing your fork with the instructor repository (upstream)

If you need more advanced workflows (rebase, cherry-pick, interactive staging, advanced conflict resolution), use the official GitHub documentation.

---

## 0) Core Rules for This Course

1. **Never work directly on `main`**  
   Use `dev` and feature branches.

2. **One change = one branch = one Pull Request**  
   Keep changes small and traceable.

3. **Commit frequently**  
   Small commits are easier to review and fix.

4. **Push daily**  
   Your work must exist in GitHub, not only on your laptop.

5. **If you are stuck, check status first**  
   `git status` is your best friend.

---

## 1) Basic Setup (Clone + Remotes)

### Clone your fork
```bash
git clone https://github.com/<YOUR_USERNAME>/<YOUR_REPO>.git
cd <YOUR_REPO>
````

### Add upstream (instructor repository)

This is how you sync updates from the instructor repo into your fork.

```bash
git remote add upstream https://github.com/MAHG-Enterprise-Data-Lab/mahg_bigdata_training_lab.git
git remote -v
```

---

## 2) Daily Workflow (The One You Should Follow)

### Step A — Sync your local branch

Before starting work:

```bash
git checkout dev
git pull origin dev
```

### Step B — Create a feature branch

```bash
git checkout -b feature/lab-05-bronze-batch
```

### Step C — Work and commit

```bash
git status
git add .
git commit -m "LAB 5 - Bronze batch ingestion pipeline"
```

### Step D — Push your branch

```bash
git push -u origin feature/lab-05-bronze-batch
```

### Step E — Open a Pull Request (PR) on GitHub

Create a PR:

* from `feature/...` → `dev`

After review, merge to `dev`.

---

## 3) Most Used Commands (What They Do + When to Use)

### `git status`

Shows what changed and what is staged.
Use it:

* before committing
* after pulling
* when you feel lost

```bash
git status
```

---

### `git log`

Shows commit history.
Use it:

* to confirm your commits exist
* to find commit messages

```bash
git log --oneline --decorate -n 15
```

---

### `git add`

Stages changes for commit.
Use it:

* right before committing

Stage everything:

```bash
git add .
```

Stage a single file:

```bash
git add path/to/file.py
```

---

### `git commit`

Creates a snapshot with a message.
Use it:

* after you finish a logical change

```bash
git commit -m "Short meaningful message"
```

---

### `git push`

Uploads your commits to GitHub.
Use it:

* after committing (especially at end of day)

```bash
git push
```

First push of a new branch:

```bash
git push -u origin feature/lab-06-streaming
```

---

### `git pull`

Downloads changes from the remote and merges them into your current branch.
Use it:

* at the start of the day
* before opening a PR
* when teammates have merged changes into dev

```bash
git pull origin dev
```

---

### `git fetch`

Downloads remote updates WITHOUT merging.
Use it:

* when you want to inspect changes before merging
* when you want to sync upstream safely

```bash
git fetch --all
```

---

### `git checkout` / `git switch`

Changes branches.

Switch to an existing branch:

```bash
git checkout dev
```

Create and switch:

```bash
git checkout -b feature/lab-07-silver
```

Modern equivalent:

```bash
git switch dev
git switch -c feature/lab-07-silver
```

---

### `git merge`

Combines another branch into your current branch.
Use it:

* to bring feature work into `dev`
* to bring latest `dev` into your feature branch when needed

Merge feature into dev (local approach):

```bash
git checkout dev
git pull origin dev
git merge feature/lab-07-silver
git push origin dev
```

But in this course, we prefer:
✅ merge via Pull Request on GitHub (reviewable).

---

## 4) Sync Your Fork With Instructor Updates (Upstream)

Sometimes the instructor will push fixes to the upstream repo.
To bring those changes into your fork:

### Step A — Fetch upstream

```bash
git fetch upstream
```

### Step B — Merge upstream main into your local main (or dev)

If your fork uses `main` as baseline:

```bash
git checkout main
git merge upstream/main
git push origin main
```

If your main work happens in `dev`:

```bash
git checkout dev
git merge upstream/main
git push origin dev
```

---

## 5) Conflict Resolution (Basic)

A conflict happens when Git cannot automatically merge changes.

If you run `pull` or `merge` and see conflicts:

1. Run:

```bash
git status
```

2. Open the conflicted files and look for markers like:

```text
<<<<<<< HEAD
your changes
=======
incoming changes
>>>>>>> branch-name
```

3. Keep the correct final version, remove the markers.

4. Stage the resolved files:

```bash
git add <file>
```

5. Finish merge commit:

```bash
git commit -m "Resolve merge conflict"
```

6. Push:

```bash
git push
```

If you feel uncertain, stop and ask for help before committing incorrect merges.

---

## 6) Undo / Recovery (Safe Basics)

### Undo staged changes (keep your edits)

```bash
git reset
```

### Discard local edits to a file (dangerous)

This will erase your local changes:

```bash
git checkout -- path/to/file
```

### If you committed but not pushed

You can undo last commit but keep changes:

```bash
git reset --soft HEAD~1
```

If you need advanced undo (revert, rebase, force push), use GitHub documentation and ask before doing it.

---

## 7) Git + Pull Requests (How We Work Here)

Rule:

* feature branches go into `dev`
* PR required
* keep PRs small
* write clear PR description
* link the PR to an Issue

Suggested PR checklist:

* code runs locally
* output files produced
* docs updated (if needed)
* no secrets committed

---

## 8) When You Need Something More Advanced

Do not improvise advanced Git operations in this course without guidance.

If you need:

* rebase
* cherry-pick
* squash
* interactive staging
* rewriting history
* force push
* submodules

Use the official GitHub documentation (Git + GitHub topics) and ask for confirmation before applying.

---

## Quick Command Cheat Sheet

```bash
git status
git add .
git commit -m "message"
git push
git pull

git checkout dev
git checkout -b feature/name

git fetch upstream
git merge upstream/main
```

---

## Recommended Habit

Before ending your work session, always run:

```bash
git status
git push
```

If `git status` shows uncommitted work, commit it or stash it before leaving.
