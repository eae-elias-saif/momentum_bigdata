MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# ManTradeCoin

## Enterprise Data Platform Simulation

---
# LAB 3 — Build the Docker Compose File Incrementally (VS Code + Terminal)

## Goal state (what they will reach)

At the end, running:

```bash
docker compose up -d --build
docker compose ps
```

Must show:

* `spark-master` → `7077, 8080`
* `spark-worker-1` → `8081`
* `spark-worker-2` → `8082`
* `jupyter` → `8888`
* `spark-history` → `18080`
* `webapp` → `5000`

---

## Prerequisite gate (must pass before starting)

In VS Code Terminal:

```bash
docker --version
docker compose version
docker ps
```

**They must see**:

* versions printed
* `docker ps` returns a table (empty is fine)

If `docker ps` fails → **stop and pair with a partner**.

---

# Part 0 — Prepare workspace & scaffolding

## Step 0.1 — Open repo in VS Code

* File → Open Folder… → select repo
* Terminal → New Terminal

## Step 0.2 — Create required folders (for mounts)

```bash
mkdir -p data notebooks runtime/metastore_db runtime/spark-warehouse runtime/spark-events
chmod -R 777 runtime notebooks data
```

**What this achieves**

* persistent storage for notebooks, Spark warehouse, metastore, event logs

---

# Part 1 — Create the Compose file skeleton

## Step 1.1 — Create `docker-compose.yml`

In VS Code Explorer → New File → `docker-compose.yml`

Paste **only this**:

```yaml
name: mahg_bigdata_lab

networks:
  mahg_bigdata_lab:
    driver: bridge

services: {}
```

### Validate YAML parses

Run:

```bash
docker compose config
```

✅ **Must see**: rendered config output (no YAML errors)

**What you achieved**

* a valid Compose project with a custom network, ready for services

---

# Part 2 — Add Spark Master (first real service)

## Step 2.1 — Add `spark-master`

Replace `services: {}` with:

```yaml
services:
  spark-master:
    image: apache/spark:4.0.0
    container_name: mahg_bigdata_lab-spark-master
    command: >
      bash -lc "/opt/spark/sbin/start-master.sh
      --host spark-master
      --port 7077
      --webui-port 8080
      && tail -f /opt/spark/logs/*"
    ports:
      - "7077:7077"
      - "8080:8080"
    networks:
      - mahg_bigdata_lab
    volumes:
      - ./data:/home/jovyan/work/data
    restart: unless-stopped
```

### What each key means

* **image**: download prebuilt Spark image (no Dockerfile needed)
* **container_name**: stable name (easier to exec/log)
* **command**:

  * `start-master.sh` starts Spark Master
  * `--host spark-master` makes the Master advertise itself with the name that workers can resolve on the Docker network
  * `--port 7077` is the cluster endpoint workers connect to
  * `--webui-port 8080` is the Master UI
  * `tail -f ...` prevents container from exiting (keeps it running)
* **ports**: exposes container ports to your laptop
* **networks**: puts it on the shared lab network
* **volumes**: shares local `./data` into container
* **restart**: auto-restart on crashes

### Validate step

```bash
docker compose up -d spark-master
docker compose ps
```

**Must see**

* spark-master = running
* Browse: [http://localhost:8080](http://localhost:8080) shows Spark Master UI

**What you achieved**

* Spark Master is live and ready for workers.

---

# Part 3 — Add Worker 1 (scale starts here)

## Step 3.1 — Add `spark-worker-1`

Append under services:

```yaml
  spark-worker-1:
    image: apache/spark:4.0.0
    container_name: mahg_bigdata_lab-spark-worker-1
    depends_on:
      - spark-master
    command: >
      bash -lc "/opt/spark/sbin/start-worker.sh
      spark://spark-master:7077
      --webui-port 8081
      --cores 1
      --memory 6G
      && tail -f /opt/spark/logs/*"
    ports:
      - "8081:8081"
    networks:
      - mahg_bigdata_lab
    volumes:
      - ./data:/home/jovyan/work/data
    restart: unless-stopped
```

### Why it matters

* `depends_on`: worker starts after master (ordering)
* `spark://spark-master:7077`: the worker connects to the master using service name resolution on the Docker network
* `--webui-port 8081`: worker UI
* `--cores 1` / `--memory 6G`: resource limits *inside Spark*, not Docker limits

### Validate step

```bash
docker compose up -d spark-worker-1
docker compose ps
```

**Must see**

* Worker UI: [http://localhost:8081](http://localhost:8081)
* Master UI shows **1 worker registered**

**What you achieved**

* Your cluster now has compute capacity.

---

# Part 4 — Add Worker 2 (show “scaling”)

## Step 4.1 — Add `spark-worker-2`

Add:

```yaml
  spark-worker-2:
    image: apache/spark:4.0.0
    container_name: mahg_bigdata_lab-spark-worker-2
    depends_on:
      - spark-master
    command: >
      bash -lc "/opt/spark/sbin/start-worker.sh
      spark://spark-master:7077
      --webui-port 8082
      --cores 1
      --memory 6G
      && tail -f /opt/spark/logs/*"
    ports:
      - "8082:8082"
    networks:
      - mahg_bigdata_lab
    volumes:
      - ./data:/home/jovyan/work/data
    restart: unless-stopped
```

### Validate

```bash
docker compose up -d spark-worker-2
```

**Must see**

* Worker UI: [http://localhost:8082](http://localhost:8082)
* Master UI: now **2 workers registered**

**What you achieved**

* Students see how to scale horizontally by adding worker services.

---

# Part 5 — Add Jupyter (first service built from a Dockerfile)

## Step 5.1 — Add `jupyter`

Add:

```yaml
  jupyter:
    container_name: mahg_bigdata_lab-jupyter
    build: ./services/jupyter
    ports:
      - "8888:8888"
      - "4040:4040"
    environment:
      - JUPYTER_ENABLE_LAB=yes
      - PYSPARK_PYTHON=python3
      - PYSPARK_DRIVER_PYTHON=jupyter
      - PYSPARK_DRIVER_PYTHON_OPTS=lab --no-browser --ip=0.0.0.0 --allow-root
      - SPARK_LOCAL_IP=jupyter
      - SPARK_EVENTLOG_ENABLED=true
      - SPARK_EVENTLOG_DIR=/home/jovyan/spark-events
      - JUPYTER_TOKEN=mahg_bigdata_lab_2026
    command: >
      start-notebook.sh
      --ServerApp.token=''
      --ServerApp.password=''
      --ServerApp.trust_xheaders=True
      --ServerApp.allow_remote_access=True
    volumes:
      - ./data:/home/jovyan/work/data
      - ./notebooks:/home/jovyan/work
      - ./runtime/metastore_db:/home/jovyan/metastore_db
      - ./runtime/spark-warehouse:/home/jovyan/spark-warehouse
      - ./runtime/spark-events:/home/jovyan/spark-events
    networks:
      - mahg_bigdata_lab
    depends_on:
      - spark-master
    restart: unless-stopped
```

### Why it matters

* `build:` uses the Dockerfile you provide → students learn “custom image creation”
* `ports 8888`: Jupyter UI
* `ports 4040`: Spark app UI when running from notebook (driver UI)
* `SPARK_EVENTLOG_*`: required for Spark History Server to show apps
* `volumes`: makes notebooks and event logs persistent

### Validate

```bash
docker compose up -d --build jupyter
docker compose logs -f jupyter
```

**Must see**

* jupyter running
* open: [http://localhost:8888](http://localhost:8888)

**What you achieved**

* A development workstation container that can drive Spark.

---

# Part 6 — Add Spark History Server (observability)

## Step 6.1 — Add `spark-history`

Add:

```yaml
  spark-history:
    image: apache/spark:4.0.0
    container_name: mahg_bigdata_lab-spark-history
    command: >
      bash -lc "/opt/spark/sbin/start-history-server.sh
      && tail -f /opt/spark/logs/*"
    environment:
      - SPARK_HISTORY_OPTS=-Dspark.history.fs.logDirectory=/home/jovyan/spark-events
    volumes:
      - ./runtime/spark-events:/home/jovyan/spark-events
    networks:
      - mahg_bigdata_lab
    ports:
      - "18080:18080"
    restart: unless-stopped
```

### Why it matters

* History Server reads **event logs** (not “live” data)
* `SPARK_HISTORY_OPTS` points to the log directory
* shares same `runtime/spark-events` directory that Jupyter writes to

### Validate

```bash
docker compose up -d spark-history
```

**Must see**

* [http://localhost:18080](http://localhost:18080) loads (may be empty until you run a job)

---

# Part 7 — Add Webapp (your custom UI)

## Step 7.1 — Add `webapp`

Add:

```yaml
  webapp:
    container_name: mahg_bigdata_lab-webapp
    build: ./services/webapp
    ports:
      - "5000:5000"
    environment:
      - TRADES_FOLDER=/data/trades
    volumes:
      - ./services/webapp:/app
      - ./data:/home/jovyan/work/data
    networks:
      - mahg_bigdata_lab
    restart: unless-stopped
```

### Why it matters

* `build:` creates the webapp image from Dockerfile
* `ports 5000`: Flask app port
* `volumes ./services/webapp:/app`: enables live code iteration
* env var: app configuration

### Validate

```bash
docker compose up -d --build webapp
```

**Must see**

* [http://localhost:5000](http://localhost:5000) loads

---

# Part 8 — Final validation (what they must show you)

## Step 8.1 — Confirm final state

```bash
docker compose ps
```

They must have the 6 services running and exposed ports.

## Step 8.2 — Confirm UIs open

* Spark Master: [http://localhost:8080](http://localhost:8080)
* Worker 1: [http://localhost:8081](http://localhost:8081)
* Worker 2: [http://localhost:8082](http://localhost:8082)
* Jupyter: [http://localhost:8888](http://localhost:8888)
* History: [http://localhost:18080](http://localhost:18080)
* Webapp: [http://localhost:5000](http://localhost:5000)

---

# Optional: “How to scale workers”

Once you understand the pattern, try:

* To add worker-3, copy worker-2 and change:

  * `container_name`
  * `--webui-port`
  * `ports` mapping

Or later, you can try `--scale` once they remove `container_name` (Compose does not allow scaling a service with fixed container_name).



# Part 9 — Extras: Start the full lab stack

```bash
docker compose up -d
```

Check everything is running:

```bash
docker compose ps
```

Tail logs if something fails:

```bash
docker compose logs -f jupyter
docker compose logs -f spark-master
docker compose logs -f webapp
```

---

## Validate each service (LAB 3 “platform is alive” checks)

### Spark Master UI

Open in browser:

* [http://localhost:8080](http://localhost:8080)

Also verify the Spark master container is listening:

```bash
docker exec -it mahg_bigdata_lab-spark-master bash -lc "ps aux | grep -i master | head"
```

### Spark Workers

Open:

* [http://localhost:8081](http://localhost:8081)
* [http://localhost:8082](http://localhost:8082)

### Jupyter Lab

Open:

* [http://localhost:8888](http://localhost:8888)

Your compose sets `JUPYTER_TOKEN=mahg_bigdata_lab_2026` **but** the command also sets:

* `--ServerApp.token=''` and `--ServerApp.password=''`

So in practice, **it should open without a token** in local mode.

### Spark History Server

Open:

* [http://localhost:18080](http://localhost:18080)


### Webapp

Open:

* [http://localhost:5000](http://localhost:5000)

---


## Common student issues + fast fixes

### “Ports already in use”

Stop conflicting services or change port mappings in the override file.

### “Jupyter can not write to runtime/metastore_db”

Fix permissions:

```bash
chmod -R 777 runtime
docker compose restart jupyter
```

###  HTTPS / Let’s Encrypt errors”

Use the **local override** and don’t rely on Traefik for class laptops.

### “Spark jobs don’t show in History UI”

Make sure Spark event logging is enabled and writing to the mounted `runtime/spark-events`.
You already set:

* `SPARK_EVENTLOG_ENABLED=true`
* `SPARK_EVENTLOG_DIR=/home/jovyan/spark-events`

---

## LAB 3 “done” checklist (students must prove)

Students should show Jupyter running and working