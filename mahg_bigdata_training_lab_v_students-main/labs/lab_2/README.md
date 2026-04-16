MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# ManTradeCoin

## Enterprise Data Platform Simulation

---

# LAB 2 — ManTradeCoin: GitHub Foundations + Backlog + Project Setup (Fork-First)

## Goal

Prepare the engineering collaboration setup required to build the ManTradeCoin platform.

By the end of this lab you will have:

- Access to the private upstream repo in the **MAHG-Enterprise-Data-Lab** organization
- Your own **fork** under your personal GitHub account (or an optional team org)
- A `dev` branch (never work on `main`)
- A PI-1 backlog created as GitHub Issues (with acceptance criteria + story points)
- A GitHub Project board to manage your work

---

## IMPORTANT: Upstream Repository is Private

The upstream repository is:

- Organization: `MAHG-Enterprise-Data-Lab`
- Repository: `mahg_bigdata_training_lab` (Private)

Because it is **private**, you **cannot fork it** until you are granted access.

---

# Step 0 — Provide Your GitHub Username (Access Request)

### Student Action (Required)

Send your **GitHub username** to Manuel via the channel indicated in class (Blackboard / message / email).

Use this exact format:

- Full Name:
- GitHub Username:
- Preferred mode:
  - Individual fork (recommended)
  - Group/Team collaboration (optional)

Example:

- Full Name: Jane Doe  
- GitHub Username: janedoe  
- Preferred mode: Individual fork

### Instructor Action (Manuel)

Manuel will:

- Invite you to the `MAHG-Enterprise-Data-Lab` organization OR directly to the private repository
- Confirm when access has been granted

---

# Step 1 — Accept the Organization / Repository Invitation

### Student Action (Required)

1. Open GitHub
2. Go to the top-right profile icon → **Your organizations**
3. Check **Invitations**
4. Accept the invitation to **MAHG-Enterprise-Data-Lab**

If you received a direct repo invitation instead, accept it in your GitHub notifications/email.

✅ You are ready when you can open the repo page:

`MAHG-Enterprise-Data-Lab/mahg_bigdata_training_lab`

---

# Step 2 — Fork the Repository into Your Own Account

### Individual Mode (Default)

1. Open the upstream repository:
   `MAHG-Enterprise-Data-Lab/mahg_bigdata_training_lab`
2. Click **Fork** (top-right)
3. Owner: select your GitHub personal account
4. Repository name: keep it or rename (recommended):
   `mahg_bigdata_training_lab_<yourname>`
5. Keep: **Copy the default branch only** ✅
6. Click **Create fork**

✅ Result:
You now have your own fork under your account.

---

## Optional: Team Mode (Fork into a Student Organization)

If you want to work as a group:

1. One student creates a GitHub Organization (free)
2. That student invites the rest of the team
3. Fork the repository into the organization (Owner = your org)

Important:
- All team members must have access
- One repository, shared issues, shared project board

---

# Step 3 — Clone Your Fork Locally

In your terminal:

```bash
git clone https://github.com/<YOUR_GITHUB_USERNAME>/<YOUR_FORK_REPO>.git
cd <YOUR_FORK_REPO>
````

---

# Step 4 — Add Upstream Remote (Required)

This allows you to sync updates from the instructor repo.

```bash
git remote add upstream https://github.com/MAHG-Enterprise-Data-Lab/mahg_bigdata_training_lab.git
git remote -v
```

You should see both:

* `origin` → your fork
* `upstream` → instructor repo

---

# Step 5 — Create a Development Branch (Never Work on main)

Create and push `dev`:

```bash
git checkout -b dev
git push -u origin dev
```

Rule:

* `main` is protected (or treated as protected)
* all work goes into `dev` and feature branches

---

# Step 6 — Adopt Branch Naming (Required for the whole course)

Use this naming pattern:

* `feature/lab-03-docker`
* `feature/lab-04-spark-rdd`
* `feature/lab-05-bronze-batch`
* `feature/lab-06-silver`
* `feature/lab-07-gold-dims`
* `feature/lab-08-gold-fact`
* `feature/lab-09-streaming`
* `feature/lab-10-optimization`
* `feature/lab-11-rag`
* `feature/lab-12-agent-mcp`

---

# Step 7 — Create Labels (Workstream + Type + Priority)

In your fork:

Go to **Issues → Labels** and create the following labels.

### Workstreams

* `workstream:devops`
* `workstream:architecture`
* `workstream:data-engineering`
* `workstream:ai`

### Type

* `type:epic`
* `type:feature`
* `type:story`
* `type:task`
* `type:bug`

### Priority

* `priority:high`
* `priority:medium`
* `priority:low`

---

# Step 8 — Create the PI-1 Issues (Full Backlog)

Go to **Issues → New Issue** and create the following as Issues.

> Tip: Use story points (1,2,3,5,8,13).
> Put story points in the title or as a field in the issue body.

[PI 1 Backlog](../lab_1/pi_1_backlog.md)

---

# Step 9 — Create a GitHub Project Board (PI-1)

In your fork:

1. Go to **Projects**
2. Click **New Project**
3. Name it: `ManTradeCoin PI-1`
4. Select **Board**

Create columns:

* Backlog
* Ready
* In Progress
* Review
* Done

Add all issues to the board.

---

# Step 10 — Prepare Folder Structure (Required for Next Labs)

In your local repo:

```bash
mkdir -p docs/course docs/labs docs/architecture
mkdir -p infra/docker
mkdir -p data_sources
mkdir -p spark_jobs streaming notebooks rag agents
mkdir -p data_lake/bronze data_lake/silver data_lake/gold
```

Commit and push:

```bash
git add .
git commit -m "LAB 2 - GitHub setup, PI-1 backlog, repo structure"
git push origin dev
```

---

# Deliverables (What You Must Submit)

1. Your GitHub username (already sent for access)
2. Link to your forked repository
3. Link to your GitHub Project board
4. Screenshot showing:

   * issues created
   * project board columns
   * at least 5 issues in Backlog

---

# Validation Checklist

You are done when:

* you can access the private upstream repo
* your fork exists under your account (or team org)
* `dev` branch exists and is pushed
* PI-1 issues exist with story points + acceptance criteria
* project board exists with correct columns
* repo structure exists and is committed to `dev`

---

# Why This Matters (Real Enterprise)

This lab simulates what happens before engineering starts:

* teams align on work
* work is managed via backlog
* quality gates are defined early
* collaboration structure exists before coding

Without this, large data platform programs fail.

---

# Next Lab

LAB 3 — Docker Foundations + Version Control Discipline + Platform Provisioning

In LAB 3 we will start implementing the infrastructure work items created today.