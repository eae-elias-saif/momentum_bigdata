MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# ManTradeCoin

## Enterprise Data Platform Simulation

---

# ✅ ManTradeCoin Laboratory — Student Setup Checklist

Before starting **LAB 3 – Platform Provisioning & Environment Setup**, you **must verify that your development environment is ready**.

⚠️ **Important**

If the prerequisites below are not working on your laptop **before class**, you will spend the entire session troubleshooting instead of learning.

If your system is not ready, it is **strongly recommended that you pair with another student** who already has a working environment.

---

# 1️⃣ Required Software

Install the following tools on your machine:

| Tool                               | Purpose                         |
| ---------------------------------- | ------------------------------- |
| **Docker Desktop / Docker Engine** | Run the lab platform containers |
| **Docker Compose v2**              | Start the lab environment       |
| **Git**                            | Clone and manage the repository |
| **Visual Studio Code**             | Development environment         |

---

# 2️⃣ Verify Docker Installation

Open a terminal and run:

```bash
docker --version
```

### Expected output (example)

```
Docker version 26.x.x, build xxxxx
```

If you see:

```
command not found: docker
```

Docker is **not installed**.

---

# 3️⃣ Verify Docker Compose

Run:

```bash
docker compose version
```

### Expected output

```
Docker Compose version v2.x.x
```

If this command fails, update Docker Desktop or install Docker Compose.

---

# 4️⃣ Verify Docker Service is Running

Run:

```bash
docker ps
```

### Expected output

```
CONTAINER ID   IMAGE   COMMAND   CREATED   STATUS   PORTS   NAMES
```

Even if the list is empty, **this means Docker is running correctly**.

If you see an error like:

```
Cannot connect to the Docker daemon
```

Docker is **not running**.

### How to fix

**Windows / macOS**

Start **Docker Desktop** and wait until it says:

```
Docker Desktop is running
```

**Linux**

Start the Docker daemon:

```bash
sudo systemctl start docker
```

---

# 5️⃣ Verify Git Installation

Run:

```bash
git --version
```

### Expected output

```
git version 2.x.x
```

If Git is missing, install it from:

[https://git-scm.com](https://git-scm.com)

---

# 6️⃣ Verify Visual Studio Code

Run:

```bash
code --version
```

### Expected output

```
1.xx.x
xxxxxxxx
x64
```

If `code` is not recognized, enable the **VS Code CLI command**.

In VS Code:

```
Command Palette → Shell Command: Install 'code' command in PATH
```

---

# 7️⃣ Fork the Laboratory Repository

Go to the instructor repository on GitHub.

Click:

```
Fork
```

This creates a copy under **your GitHub account**.

Example:

```
Instructor repo:
https://github.com/MAHG-Enterprise-Data-Lab/mahg_bigdata_training_lab.git

Your fork:
https://github.com/<your-user>/mahg_bigdata_training_lab.git
```

---

# 8️⃣ Clone Your Fork

Choose a workspace folder on your machine.

Example:

```bash
cd ~/projects
```

Clone your fork:

```bash
git clone https://github.com/<your-user>/mahg_bigdata_training_lab.git
```

Enter the project directory:

```bash
cd mahg_bigdata_training_lab
```

---

# 9️⃣ Open the Repository in Visual Studio Code

From the project folder:

```bash
code .
```

### Expected result

VS Code opens with the repository structure visible in the **Explorer panel**.

---

# 🔟 Switch to the Development Branch

Open the **VS Code terminal**.

Run:

```bash
git fetch --all
```

List branches:

```bash
git branch -a
```

Example output:

```
main
remotes/origin/dev
remotes/origin/feature/lab-03-docker
```

Checkout the `dev` branch:

```bash
git checkout dev
```

If it only exists remotely:

```bash
git checkout -b dev origin/dev
```

---

# 1️⃣1️⃣ Create or Switch to a Feature Branch

Students may work in their own feature branch.

Example:

```bash
git checkout -b feature/lab3-environment
```

Push the branch:

```bash
git push -u origin feature/lab3-environment
```

---

# 1️⃣2️⃣ Verify Repository Structure

Your project should contain folders similar to:

```
mantradecoin-lab/

infra/
terraform/

data_sources/

spark_jobs/

streaming/

data_lake/
bronze/
silver/
gold/

notebooks/

rag/
agents/

docs/
```

If files are missing, re-clone the repository.

---

# 1️⃣3️⃣ Start the LAB 3 Environment

From the repository root (where `docker-compose.yml` exists):

```bash
docker compose up --build
```

Or run in detached mode:

```bash
docker compose up -d --build
```

---

# 1️⃣4️⃣ Verify Running Services

Run:

```bash
docker compose ps
```

Example output:

```
NAME                    STATUS          PORTS
spark-master            running         7077, 8080
spark-worker-1          running         8081
spark-worker-2          running         8082
jupyter                 running         8888
spark-history           running         18080
webapp                  running         5000
```

---

# 1️⃣5️⃣ Verify Web Interfaces

Open these in your browser:

| Service         | URL                                              |
| --------------- | ------------------------------------------------ |
| Spark Master UI | [http://localhost:8080](http://localhost:8080)   |
| Spark Worker 1  | [http://localhost:8081](http://localhost:8081)   |
| Spark Worker 2  | [http://localhost:8082](http://localhost:8082)   |
| Jupyter Lab     | [http://localhost:8888](http://localhost:8888)   |
| Spark History   | [http://localhost:18080](http://localhost:18080) |
| Web Application | [http://localhost:5000](http://localhost:5000)   |

If these open successfully, **your LAB environment is ready**.

---

# 🚨 If Something Does Not Work

Do **not wait until class** to fix environment problems.

Ask for help early or **work with a partner whose environment works**.

The ManTradeCoin labs depend on a **fully working Docker environment**.

---

✅ **Once all checks pass, you are ready to start LAB 3.**