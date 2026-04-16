MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---
This lab **does not introduce new architecture**.
Instead it **breaks the platform intentionally** and forces students to recover it, exactly what real data platform engineers do.

---

# LAB 10.2 — Chaos Engineering for Data Platforms

## Resilience, Failure Simulation, and Platform Recovery

---

# 1. Lab Objective

In this lab we intentionally introduce **failures and instability** into the **ManTradeCoin data platform**.

Students will learn how to:

* diagnose platform failures
* analyze Spark cluster behavior
* recover streaming pipelines
* detect corrupted data
* manage duplicated ingestion
* stabilize distributed data systems

This lab simulates **real production incidents** that occur in enterprise data platforms.

Instead of building pipelines, students will learn how to **keep the platform alive when things break**.

---

# 2. Why This Lab Matters

Real data platforms fail.

Typical incidents include:

* compute node crashes
* corrupted data files
* duplicated ingestion
* delayed streaming events
* extreme spikes in data volume
* job restarts after crashes

A strong platform must **continue operating despite failures**.

This lab introduces the concept of:

```
Chaos Engineering for Data Platforms
```

Where engineers **intentionally break systems** to understand their resilience.

---

# 3. Platform Context

The ManTradeCoin platform already includes the following architecture.

```
Streaming Producer
        │
        ▼
Structured Streaming
        │
        ▼
Bronze Layer
        │
        ▼
Silver Layer
        │
        ▼
Gold Star Schema
        │
        ▼
Spark Thrift Server
        │
        ▼
Power BI
```

Students already implemented:

| Lab   | Capability                                        |
| ----- | ------------------------------------------------- |
| LAB 3 | Spark cluster with Docker                         |
| LAB 5 | Bronze ingestion                                  |
| LAB 6 | Silver transformations                            |
| LAB 7 | Gold dimensional model                            |
| LAB 8 | BI connectivity                                   |
| LAB 9 | Streaming ingestion + Auto Loader style ingestion |

LAB 10 focuses on **platform resilience**.

---

# 4. Chaos Engineering Philosophy

Chaos engineering intentionally introduces **controlled failures**.

Instead of waiting for systems to fail in production, engineers simulate failure scenarios to understand:

* system recovery behavior
* fault tolerance
* operational weaknesses

In this lab students will simulate:

```
node failures
corrupted files
duplicate ingestion
late streaming events
market volatility shocks
```

---

# 5. Chaos Scenario 1 — Spark Worker Failure

## Situation

One Spark worker node crashes unexpectedly.

This simulates:

* infrastructure failure
* container crash
* compute resource interruption

---

## Step 1 — Start the platform

```
docker compose up -d
```

Verify the cluster is running.

```
docker ps
```

You should see:

```
spark-master
spark-worker-1
spark-worker-2
```

---

## Step 2 — Kill a worker

Stop one worker container.

```
docker stop mahg_bigdata_lab-spark-worker-1
```

---

## Step 3 — Run a Spark job

Execute a transformation on the Bronze dataset.

Example inside Jupyter:

```python
df = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/transactions")
df.groupBy("coin_pair").count().show()
```

---

## Step 4 — Investigate Spark UI

Open:

```
http://spark.lab.manuelhernandezgiuliani.com
```

Observe:

* executor loss
* task reallocation
* stage retry behavior

---

## Step 5 — Recover the worker

Restart the worker.

```
docker start mahg_bigdata_lab-spark-worker-1
```

Verify that Spark automatically re-adds the executor.

---

# 6. Chaos Scenario 2 — Corrupted Bronze Data

## Situation

A corrupted file arrives in the ingestion folder.

This simulates:

* broken partner feeds
* partially uploaded files
* malformed CSV records

---

## Step 1 — Create a corrupted file

Create a file in:

```
/home/jovyan/work/data/data_source/trades/
```

Example content:

```
BROKEN LINE
THIS IS NOT A TRADE
123;BAD;FORMAT
```

---

## Step 2 — Run ingestion

Execute the ingestion pipeline.

```
python spark_jobs/run_pipeline_advanced.py
```

---

## Step 3 — Observe failure

Students should inspect:

* Spark job errors
* ingestion logs
* malformed row detection

---

## Investigation Questions

Students must answer:

* What caused the ingestion failure?
* Where should corrupted data be stored?
* How can the pipeline isolate bad records?

---

# 7. Chaos Scenario 3 — Duplicate Ingestion

## Situation

The same trade file is ingested twice.

This simulates:

* upstream retries
* manual reprocessing
* ingestion script errors

---

## Step 1 — Generate a batch file

Run:

```
python generate_random_trades.py
```

A file will appear in:

```
/home/jovyan/work/data/data_source/trades/
```

---

## Step 2 — Run ingestion

```
python spark_jobs/run_pipeline_advanced.py
```

---

## Step 3 — Copy the same file again

Duplicate the file.

Example:

```
cp trades_20260315_101500.csv trades_duplicate.csv
```

---

## Step 4 — Run ingestion again

```
python spark_jobs/run_pipeline_advanced.py
```

---

## Investigation

Students must check whether duplicates propagate into:

```
silver.tbl_transaction
```

Verify using Spark:

```python
df = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")
df.count()
```

---

# 8. Chaos Scenario 4 — Late Streaming Events

## Situation

Streaming events arrive late.

This simulates:

* network delays
* asynchronous event delivery
* system backlog

---

## Step 1 — Start streaming producer

```
python trade_stream_producer.py
```

---

## Step 2 — Start streaming ingestion job

```
python spark_jobs/lab_9_advanced_streaming.py
```

---

## Step 3 — Simulate delay

Stop the producer for a few minutes.

Then restart it.

Late events will arrive.

---

## Investigation

Students must analyze:

* watermark behavior
* event-time handling
* duplicate event detection

---

# 9. Chaos Scenario 5 — Market Shock Event

## Situation

Extreme trading events occur.

This simulates:

* panic selling
* speculative market pumps
* sudden spikes in trading volume

---

## Step 1 — Run shock generator

```
python generate_market_shocks.py
```

The script will create extreme trading files.

Example file:

```
market_shock_crash_btc_usd_20260314_113210.csv
```

---

## Step 2 — Run ingestion pipeline

```
python spark_jobs/run_pipeline_advanced.py
```

---

## Investigation

Students analyze:

* ingestion performance
* skewed data distribution
* partition imbalance
* shuffle behavior

---

# 10. Observability Tools

Students must use the following tools to investigate the platform.

---

## Spark UI

Used to inspect:

* job execution
* stage performance
* shuffle operations
* executor usage

---

## Data Validation Queries

Example validation:

```python
spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/transactions").count()
```

Check distribution by source:

```python
df = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/transactions")
df.groupBy("record_source").count().show()
```

---

## File System Inspection

Students should inspect:

```
/home/jovyan/work/data/data_source/trades/
/home/jovyan/work/data/data_source/trades_processed/
```

---

# 11. Platform Recovery Strategies

Students must propose improvements including:

### Data Quality Controls

* schema validation
* ingestion quarantine zones
* error logging

---

### Streaming Stability

* checkpoint monitoring
* watermark configuration
* idempotent writes

---

### Infrastructure Stability

* container restart policies
* executor resource tuning
* cluster health monitoring

---

# 12. Final Assignment

Students must produce a **Platform Resilience Report**.

The report must include:

1. description of each simulated failure
2. investigation steps
3. Spark UI observations
4. data validation results
5. recovery strategy proposal

---

# 13. What Students Learn

After completing LAB 10 students understand:

* distributed system failure behavior
* Spark fault tolerance
* ingestion reliability patterns
* streaming resilience
* operational data engineering

---

# 14. Platform Maturity Achieved

After LAB 10 the ManTradeCoin platform demonstrates:

```
Distributed Spark cluster
Streaming ingestion
Batch ingestion
Medallion architecture
Dimensional analytics model
BI connectivity
Streaming fault tolerance
Platform resilience engineering
```

Students now understand **how to build and operate a real data platform**.