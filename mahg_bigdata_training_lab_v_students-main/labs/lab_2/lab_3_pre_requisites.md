# LAB 3 Prerequisites (non-negotiable)

Before coming to class, you **must** have these working on your laptop:

1. **Docker Desktop / Docker Engine installed**
2. **Docker service running** (Docker must be started, not just installed)
3. **Git installed**
4. **Visual Studio Code installed**

If you arrive without Docker running and validated, **doing LAB 3 in class is basically worthless** (you will spend the entire time on setup issues).
If your machine isn’t ready, it’s **preferable you pair with a partner** who has everything working so you can still complete the lab.

### Quick validation checklist (do this at home)

Run these commands in a terminal:

```bash
docker --version
docker compose version
docker ps
git --version
code --version
```

* If `docker ps` fails, Docker is not running (or not installed properly). Fix it before class.

---

## Step-by-step: Open your fork in VS Code

### 1) Fork the instructor repository (GitHub)

1. Go to the instructor lab repo link (provided by your instructor).
2. Click **Fork** (top-right).
3. Make sure the fork is created under **your GitHub account**.

### 2) Clone your fork locally

In a terminal (choose a workspace folder you like):

```bash
cd ~/projects
git clone <YOUR_FORK_URL>
cd <repo-folder-name>
```

> Your fork URL looks like: `https://github.com/<your-user>/<repo>.git`

### 3) Open the repo in VS Code

From inside the repo folder:

```bash
code .
```

Or open VS Code → **File → Open Folder…** and select the repo folder.

---

## Step-by-step: Switch to `dev` or a feature branch

### Option A (recommended): Use terminal commands inside VS Code

Open VS Code → **Terminal → New Terminal** and run:

1. Fetch latest branches:

```bash
git fetch --all --prune
```

2. List branches (local + remote):

```bash
git branch -a
```

3. Switch to `dev` (if it exists):

```bash
git checkout dev
```

If `dev` exists only on the remote, create a local tracking branch:

```bash
git checkout -b dev origin/dev
```

4. Switch to a feature branch you choose (example: `feature/lab3-local-mode`)

* If it already exists locally:

```bash
git checkout feature/lab3-local-mode
```

* If it exists only on the remote:

```bash
git checkout -b feature/lab3-local-mode origin/feature/lab3-local-mode
```

* If you need to create it:

```bash
git checkout -b feature/lab3-local-mode
git push -u origin feature/lab3-local-mode
```

### Option B: Use VS Code UI (no terminal)

1. Look at the bottom-left of VS Code status bar (you’ll see a branch name, e.g. `main`).
2. Click the branch name.
3. Select **`dev`** or choose **Create new branch…** to make your feature branch.

---

## Step-by-step: Sync your fork with instructor updates (optional but recommended)

Add the instructor repo as `upstream` once:

```bash
git remote add upstream <INSTRUCTOR_REPO_URL>
git remote -v
```

When you want updates:

```bash
git fetch upstream
git checkout dev
git merge upstream/main
git push
```

(If your instructor uses `dev` instead of `main`, replace accordingly.)

---

## Step-by-step: Make sure Docker is running before LAB 3

### 1) Start Docker

* **Windows/macOS:** Open **Docker Desktop** and wait until it says “Running”.
* **Linux:** start the daemon (varies by distro):

```bash
sudo systemctl start docker
```

### 2) Verify Docker is actually usable

```bash
docker ps
```

If that works, you’re ready.

---

## Step-by-step: Start the LAB 3 stack from VS Code

From VS Code terminal at repo root (where `docker-compose.yml` is):

```bash
docker compose up -d --build
docker compose ps
```

If you used a local override file, make sure it’s present (`docker-compose.override.yml`) in the repo root.

---

## In-class rule of thumb (important)

If you cannot:

* open the repo in VS Code,
* switch branches,
* run `docker ps` successfully,

then **pair with a partner** immediately. The lab depends on a working Docker environment; without it, you will not reach the Spark/Jupyter/Docker outcomes.

