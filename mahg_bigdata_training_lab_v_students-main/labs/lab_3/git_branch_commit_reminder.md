## If you don’t have a feature branch yet: create it (VS Code or GitHub) and use it in VS Code

You have two good workflows. Pick **A (VS Code only)** or **B (GitHub first, then VS Code)**.

---

# A) Create a feature branch using **Visual Studio Code** (recommended)

### Step A1 — Open the repository in VS Code

* VS Code → **File → Open Folder…**
* Select your cloned repo folder
* Make sure the repo is a Git repo (you should see the **Source Control** icon on the left sidebar)

### Step A2 — Check what branch you are currently on

Look at the **bottom-left** of VS Code (Status Bar).
You’ll see something like `main` or `dev`.

### Step A3 — Create a new branch

1. Click the branch name in the bottom-left (e.g., `main`)
2. Select **Create new branch…**
3. Enter a branch name, for example:

   * `feature/lab3-environment`
   * `feature/<yourname>-lab3`
4. When asked “Create branch from…”, select:

   * **`dev`** (if your lab uses dev as base), or
   * **`main`** (if that’s your base branch)

✅ **What you must see after**

* The branch name in the bottom-left updates to:

  * `feature/lab3-environment`

### Step A4 — Publish the branch to GitHub (push)

1. VS Code will usually show a button like **Publish Branch**

   * Click **Publish Branch**
2. Or go Source Control → `…` menu → **Push**

✅ **What you achieved**

* The branch now exists both **locally** and on **your GitHub fork**.

---

# B) Create the feature branch on **GitHub**, then use it in **VS Code**

### Step B1 — Create the branch on GitHub

1. Open your **fork** on GitHub
2. Click the branch selector (usually says `main` or `dev`)
3. Type your branch name, e.g. `feature/lab3-environment`
4. Click **Create branch: feature/lab3-environment from main/dev**

✅ **What you achieved**

* Branch exists on GitHub (remote), but not necessarily on your laptop yet.

### Step B2 — Pull the new branch into VS Code

In VS Code terminal:

```bash
git fetch --all --prune
```

### Step B3 — Switch to that branch in VS Code

**Option 1 (UI):**

1. Click the branch name (bottom-left)
2. Select `feature/lab3-environment` from the list

**Option 2 (terminal):**

```bash
git checkout feature/lab3-environment
```

If the branch exists only on remote and you need to track it:

```bash
git checkout -b feature/lab3-environment origin/feature/lab3-environment
```

✅ **What you must see**

* Bottom-left shows `feature/lab3-environment`
* `git status` says you’re on that branch

---

# Quick sanity check (always do this)

In VS Code terminal:

```bash
git branch
```

✅ You must see a `*` next to your feature branch, like:

```
* feature/lab3-environment
  dev
  main
```

---

# Next step (after branch exists): commit your LAB 3 work

Once your `docker-compose.yml` is created/updated:

### Using VS Code UI

* Source Control → Stage file(s) → write message → **Commit** → **Sync/Push**

### Using terminal

```bash
git add docker-compose.yml
git commit -m "LAB 3: create local docker compose environment"
git push -u origin feature/lab3-environment
```

## 📌 Step — Commit Your Work to Your Feature Branch

At this point in the lab you should have:

* Created the **`docker-compose.yml`** step by step
* Added the services:

  * `spark-master`
  * `spark-worker-1`
  * `spark-worker-2`
  * `jupyter`
  * `spark-history`
  * `webapp`
* Verified that the environment runs with `docker compose`

Now you must **save your progress in your Git feature branch**.

This is important because it:

* Creates a **version checkpoint** of your work
* Allows your instructor to **review your progress**
* Protects you from losing work
* Follows **good engineering practice (small commits)**

---

# 1️⃣ Verify You Are in Your Feature Branch

In the VS Code terminal run:

```bash
git branch
```

### Expected output example

```
* feature/lab3-environment
  dev
  main
```

The `*` indicates your **current branch**.

If you are not in your feature branch:

```bash
git checkout feature/lab3-environment
```

---

# 2️⃣ Check What Files Changed

Run:

```bash
git status
```

### Expected output example

```
Changes not staged for commit:
  modified: docker-compose.yml
```

This means Git detected the changes you made during the lab.

---

# 3️⃣ Add Your Changes to the Commit

Stage the compose file:

```bash
git add docker-compose.yml
```

If you created additional folders or files:

```bash
git add .
```

---

# 4️⃣ Create the Commit

Now create a commit describing what you implemented.

```bash
git commit -m "LAB 3: build docker-compose environment with Spark cluster, Jupyter, history server and webapp"
```

### What this does

* Saves a **snapshot** of your work in your local repository
* Creates a **clear history** of the lab progress

---

# 5️⃣ Push Your Feature Branch to GitHub

Send the commit to your fork:

```bash
git push
```

If this is the first time pushing the branch:

```bash
git push -u origin feature/lab3-environment
```

---

# 6️⃣ Verify the Commit on GitHub

Open your fork on GitHub and check:

* Your **feature branch exists**
* The commit appears in the **commit history**
* `docker-compose.yml` is present in the repository


---

Yes — **everything in that step can be done directly inside Visual Studio Code**, and in fact that is the **recommended workflow** because VS Code has built-in Git tools. Students can either use **the VS Code Git interface** or **the integrated terminal**.

Below is a **clean section you can add to the lab instructions** explaining both methods.

---

# Commit Your Work Using Visual Studio Code

You can commit and push your work **entirely from Visual Studio Code** without leaving the editor.

VS Code has a **built-in Git interface** that allows you to stage, commit, and push changes visually.

---

# Option 1 — Commit Using the VS Code Git Interface (Recommended)

## Step 1 — Open the Source Control Panel

In the left sidebar of VS Code, click the **Source Control icon**.

It looks like this:

```
🔀
```

Or press the shortcut:

```
CTRL + SHIFT + G
```

### What you should see

A list of **changed files**, for example:

```
docker-compose.yml
```

These are the files you modified during the lab.

---

# Step 2 — Stage the File

Hover over the file `docker-compose.yml`.

Click the **+ icon**.

This moves the file from **Changes → Staged Changes**.

### What this means

You are telling Git:

> "Include this file in the next commit."

---

# Step 3 — Write the Commit Message

At the top of the Source Control panel there is a message box.

Write a commit message like:

```
LAB 3: build docker-compose environment with Spark cluster, Jupyter, history server and webapp
```

A **good commit message explains what was built or changed**.

---

# Step 4 — Commit the Changes

Click the **✔ Commit button** above the message box.

VS Code will now create the commit.

### What just happened

Git created a **snapshot of your project** containing the changes you staged.

---

# Step 5 — Push the Commit to GitHub

After committing, click:

```
Sync Changes
```

or

```
Push
```

in the bottom-left of VS Code.

### What this does

VS Code will run the equivalent of:

```bash
git push
```

and upload your commit to your **feature branch in your GitHub fork**.

---

# Step 6 — Verify Your Branch

Look at the **bottom-left corner of VS Code**.

You should see something like:

```
feature/lab3-environment
```

This indicates the branch you are working on.

If it shows `main` or `dev`, switch branches:

Click the branch name → select your **feature branch**.

---

# Option 2 — Commit Using the VS Code Terminal

If you prefer using Git commands, open the **terminal inside VS Code**.

Menu:

```
Terminal → New Terminal
```

Then run:

```bash
git status
git add docker-compose.yml
git commit -m "LAB 3: build docker-compose environment"
git push
```

This performs the same operations as the UI method.

---

# Final Verification

Open your **GitHub fork** in a browser and confirm:

* Your **feature branch exists**
* Your **commit appears in the commit history**
* `docker-compose.yml` is present in the repository

---

# What You Achieved

You now practiced the **standard engineering workflow used in real data platform teams**:
1. Built a **local Spark platform using Docker Compose**
2. Practiced **incremental infrastructure design**
3. Used **Git feature branches correctly**
4. Saved your work to **GitHub**

The workflow:
1. Work in a **feature branch**
2. Implement infrastructure changes
3. **Commit small changes**
4. **Push them to GitHub**

This workflow allows teams to **review, track, and collaborate on platform changes safely**.
This is the same workflow used in **real data platform engineering teams**.
