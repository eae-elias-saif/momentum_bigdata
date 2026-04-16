MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 9 — Part 2: Advanced Streaming Engineering

---

# 1. Lab Objective

In this advanced part of LAB 9, you will evolve the ManTradeCoin ingestion platform from basic streaming and file ingestion into a more **production-oriented streaming architecture**.

You will implement three important enterprise patterns:

* **Auto Loader style ingestion** for newly arrived trade files
* **incremental watermark processing** for late and duplicate streaming events
* **exactly-once style guarantees** using checkpoints and idempotent write logic

This lab does **not replace** LAB 9 Part 1.

It extends it.

Part 1 introduced:

* streaming ingestion from a socket producer
* batch file ingestion from the trades folder
* orchestration from Bronze to Silver to Gold

Part 2 makes the ingestion process more robust, more scalable, and closer to how modern data platforms work in production.

---

# 2. Why This Lab Matters

In real enterprise environments, simple ingestion is not enough.

A serious platform must answer questions like:

* What happens if the same file arrives twice?
* What happens if streaming events arrive late?
* What happens if the streaming job restarts?
* How do we avoid duplicate records after a crash?
* How do we process only new data incrementally?

This lab introduces the engineering discipline needed to answer those questions.

That is what separates a demo pipeline from a platform-grade ingestion design.

---

# 3. Learning Objectives

By the end of this lab, students should be able to:

* explain what **Auto Loader style ingestion** means
* implement a **file discovery and incremental ingestion mechanism**
* apply **watermarking** to streaming events
* understand **late-arriving data**
* use **checkpoints** for restart-safe streaming
* implement an **idempotent Bronze-to-Silver strategy**
* explain the practical meaning of **exactly-once processing guarantees**

---

# 4. Platform Context

This lab builds on previous work:

| Lab          | Scope                                   |
| ------------ | --------------------------------------- |
| LAB 3        | Docker + Spark platform                 |
| LAB 5        | Bronze layer                            |
| LAB 6        | Silver layer                            |
| LAB 7        | Gold layer                              |
| LAB 9 Part 1 | basic streaming + batch event ingestion |
| LAB 9 Part 2 | advanced streaming engineering          |

This lab must respect the existing Bronze structure already created in LAB 5:

```text
data/data_lake/bronze/transactions/
```

And the existing Bronze transaction schema:

```text
trade_timestamp
client_id
transaction_type
quantity
price
coin_pair
record_source
ingestion_timestamp
source_file
```

We do not change prior labs.
We improve the ingestion mechanism around them.

---

# 5. Advanced Concepts Introduced

---

## 5.1 Auto Loader Style Ingestion

In enterprise platforms, file ingestion often works like this:

* a landing folder receives new files continuously
* the platform detects only new files
* already processed files are not re-read
* ingestion state is persisted

Databricks calls this pattern **Auto Loader**.

In this lab, we implement an **Auto Loader style design** using open Spark capabilities:

* monitored landing folder
* checkpoint/state folder
* processed file registry
* append-only Bronze landing
* post-processing archive move

It is not the proprietary Databricks feature, but it teaches the same architectural idea.

---

## 5.2 Incremental Watermark Processing

Streaming systems do not always receive records in perfect order.

Some events arrive late.

For example:

* a trade happened at 10:01
* but the event only reaches Spark at 10:10

Without proper control:

* aggregates may become inconsistent
* duplicates may appear
* old events may continue reopening already computed windows

A **watermark** tells Spark:

> accept late data only within a controlled delay window

Example:

```text
allow events up to 10 minutes late
```

This is one of the core ideas in production streaming.

---

## 5.3 Exactly-Once Style Guarantees

In distributed systems, “exactly once” is a nuanced concept.

In practice, what we want is:

* restart-safe ingestion
* checkpointed progress
* no file double processing
* deduplication for repeated events
* idempotent downstream writes

In this lab, students will implement **practical exactly-once behavior** through:

* Spark checkpoints
* deterministic event keys
* deduplication rules
* append-only Bronze
* controlled Silver incremental merge logic

This is the correct teaching approach because it is realistic.

---

# 6. Target Architecture

```text
Streaming Producer
        ↓
Structured Streaming
        ↓
Bronze.transactions
        ↓
Checkpoint + Watermark + Dedup
        ↓

Batch File Generator
        ↓
data/data_source/trades/
        ↓
Auto Loader style file discovery
        ↓
Bronze.transactions
        ↓
Processed file registry + archive
        ↓

Pipeline Orchestration
        ↓
Silver incremental processing
        ↓
Gold refresh
```

---

# 7. Folder Structure for This Part

Add these folders:

```text
mahg_bigdata_training_lab/
├─ data/
│  ├─ data_source/
│  │  ├─ trades/
│  │  └─ trades_processed/
│  ├─ checkpoints/
│  │  ├─ stream_transactions/
│  │  └─ autoload_trades/
│  ├─ ingestion_state/
│  │  └─ processed_trade_files/
│  └─ data_lake/
│     ├─ bronze/
│     │  └─ transactions/
│     ├─ silver/
│     └─ gold/
├─ spark_jobs/
│  ├─ lab_9_advanced_streaming.py
│  ├─ lab_9_autoload_style_ingestion.py
│  ├─ lab_9_silver_incremental.py
│  └─ run_pipeline_advanced.py
```

---

# 8. STEP 1 — Create Required State Folders

Inside Jupyter or your container terminal, create the required folders.

```python
import os

folders = [
    "/home/jovyan/work/data/checkpoints/stream_transactions",
    "/home/jovyan/work/data/checkpoints/autoload_trades",
    "/home/jovyan/work/data/ingestion_state/processed_trade_files",
    "/home/jovyan/work/data/data_source/trades_processed"
]

for folder in folders:
    os.makedirs(folder, exist_ok=True)
    print("Created:", folder)
```

---

# 9. STEP 2 — Advanced Streaming Ingestion with Watermarking

Create this script:

```text
spark_jobs/lab_9_advanced_streaming.py
```

## Script: advanced streaming ingestion

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    current_timestamp,
    lit,
    split,
    to_timestamp,
    concat_ws,
    sha2
)

spark = (
    SparkSession.builder
    .appName("LAB_9_Advanced_Streaming")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)

bronze_transactions_path = "/home/jovyan/work/data/data_lake/bronze/transactions/"
checkpoint_path = "/home/jovyan/work/data/checkpoints/stream_transactions/"

stream_df = (
    spark.readStream
    .format("socket")
    .option("host", "host.docker.internal")
    .option("port", 9999)
    .load()
)

parsed = stream_df.select(
    split(col("value"), ";").getItem(0).alias("trade_timestamp_raw"),
    split(col("value"), ";").getItem(1).alias("client_id"),
    split(col("value"), ";").getItem(2).alias("transaction_type"),
    split(col("value"), ";").getItem(3).alias("quantity"),
    split(col("value"), ";").getItem(4).alias("price"),
    split(col("value"), ";").getItem(5).alias("coin_pair")
)

typed_stream = (
    parsed
    .withColumn("trade_event_time", to_timestamp("trade_timestamp_raw"))
    .withColumn(
        "event_id",
        sha2(
            concat_ws(
                "||",
                col("trade_timestamp_raw"),
                col("client_id"),
                col("transaction_type"),
                col("quantity"),
                col("price"),
                col("coin_pair")
            ),
            256
        )
    )
)

deduplicated_stream = (
    typed_stream
    .withWatermark("trade_event_time", "10 minutes")
    .dropDuplicates(["event_id"])
)

bronze_stream = (
    deduplicated_stream
    .select(
        col("trade_timestamp_raw").alias("trade_timestamp"),
        col("client_id"),
        col("transaction_type"),
        col("quantity"),
        col("price"),
        col("coin_pair")
    )
    .withColumn("record_source", lit("streaming_socket"))
    .withColumn("ingestion_timestamp", current_timestamp())
    .withColumn("source_file", lit("stream_stream"))
)

query = (
    bronze_stream.writeStream
    .format("parquet")
    .option("path", bronze_transactions_path)
    .option("checkpointLocation", checkpoint_path)
    .outputMode("append")
    .start()
)

query.awaitTermination()
```

---

## What this script teaches

This script introduces four important ideas:

### A. Event-time column

We convert the trade timestamp into a real event-time field:

```python
to_timestamp("trade_timestamp_raw")
```

This allows time-aware streaming logic.

### B. Deterministic event key

We generate a stable `event_id` from the event payload.

This helps deduplicate repeated events.

### C. Watermark

We allow late events only up to 10 minutes:

```python
.withWatermark("trade_event_time", "10 minutes")
```

### D. Checkpointing

The checkpoint stores streaming progress and state.

If the job restarts, Spark can resume safely.

---

# 10. STEP 3 — Auto Loader Style Batch Ingestion

Create this script:

```text
spark_jobs/lab_9_autoload_style_ingestion.py
```

## Script: Auto Loader style file ingestion

```python
import os
import json
import shutil

from pyspark.sql import SparkSession
from pyspark.sql.functions import current_timestamp, input_file_name, lit

spark = (
    SparkSession.builder
    .appName("LAB_9_Autoload_Style_Ingestion")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)

source_folder = "/home/jovyan/work/data/data_source/trades/"
processed_folder = "/home/jovyan/work/data/data_source/trades_processed/"
bronze_transactions_path = "/home/jovyan/work/data/data_lake/bronze/transactions/"
state_file = "/home/jovyan/work/data/ingestion_state/processed_trade_files/processed_files.json"

os.makedirs(processed_folder, exist_ok=True)
os.makedirs(os.path.dirname(state_file), exist_ok=True)

if os.path.exists(state_file):
    with open(state_file, "r", encoding="utf-8") as f:
        processed_files = set(json.load(f))
else:
    processed_files = set()

current_files = sorted([
    f for f in os.listdir(source_folder)
    if f.endswith(".csv")
])

new_files = [f for f in current_files if f not in processed_files]

print("Detected new files:", new_files)

for file in new_files:
    file_path = os.path.join(source_folder, file)

    df_trades = (
        spark.read
        .option("header", False)
        .option("sep", ";")
        .option("inferSchema", False)
        .csv(file_path)
        .toDF(
            "trade_timestamp",
            "client_id",
            "transaction_type",
            "quantity",
            "price",
            "coin_pair"
        )
        .withColumn("record_source", lit("trades_csv"))
        .withColumn("ingestion_timestamp", current_timestamp())
        .withColumn("source_file", input_file_name())
    )

    df_trades.write.mode("append").parquet(bronze_transactions_path)

    shutil.move(file_path, os.path.join(processed_folder, file))
    processed_files.add(file)

with open(state_file, "w", encoding="utf-8") as f:
    json.dump(sorted(processed_files), f, indent=2)

print("Auto Loader style batch ingestion completed.")
```

---

## Why this is “Auto Loader style”

This script behaves like a simplified Auto Loader because it:

* detects only new files
* keeps ingestion state
* avoids reprocessing previous files
* appends only new records
* archives processed files

This is much better than a naive folder scan that reprocesses everything every time.

---

# 11. STEP 4 — Silver Incremental Processing

Now create a Silver job that behaves incrementally and idempotently.

Create:

```text
spark_jobs/lab_9_silver_incremental.py
```

## Script: incremental Silver processing

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, concat_ws, sha2

spark = (
    SparkSession.builder
    .appName("LAB_9_Silver_Incremental")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)

bronze_transactions_path = "/home/jovyan/work/data/data_lake/bronze/transactions/"
silver_transactions_path = "/home/jovyan/work/data/data_lake/silver/tbl_transaction/"

df_bronze = spark.read.parquet(bronze_transactions_path)

df_silver_ready = (
    df_bronze
    .withColumn(
        "transaction_id",
        sha2(
            concat_ws(
                "||",
                col("trade_timestamp"),
                col("client_id"),
                col("transaction_type"),
                col("quantity"),
                col("price"),
                col("coin_pair"),
                col("record_source"),
                col("source_file")
            ),
            256
        )
    )
)

df_silver_dedup = df_silver_ready.dropDuplicates(["transaction_id"])

df_silver_dedup.write.mode("overwrite").parquet(silver_transactions_path)

print("Silver incremental processing completed.")
```

---

## Why this matters

In a real platform, Bronze may contain retries or repeated arrivals.

Silver must behave more carefully.

This script teaches:

* stable transaction key generation
* deduplication
* idempotent Silver reconstruction

It is a simple but strong teaching pattern.

---

# 12. STEP 5 — Advanced Pipeline Orchestration

Create:

```text
spark_jobs/run_pipeline_advanced.py
```

## Script: orchestration

```python
import subprocess

print("STEP 1 — Running Auto Loader style batch ingestion...")
subprocess.run(["python", "spark_jobs/lab_9_autoload_style_ingestion.py"], check=True)

print("STEP 2 — Run Silver incremental processing...")
subprocess.run(["python", "spark_jobs/lab_9_silver_incremental.py"], check=True)

print("STEP 3 — Run Gold refresh...")
subprocess.run(["python", "spark_jobs/lab_8_gold_facts.py"], check=True)

print("Advanced pipeline completed successfully.")
```

---

# 13. STEP 6 — Run the Lab

## 6.1 Start the environment

```bash
docker compose up -d
```

## 6.2 Run the streaming producer

```bash
python trade_stream_producer.py
```

## 6.3 Start the advanced streaming job

```bash
python spark_jobs/lab_9_advanced_streaming.py
```

## 6.4 Generate batch files

```bash
python generate_random_trades.py
```

## 6.5 Run the advanced orchestration

```bash
python spark_jobs/run_pipeline_advanced.py
```

---

# 14. Validation Checks

---

## 14.1 Bronze transaction count

```python
spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/transactions/").count()
```

---

## 14.2 Check source distribution

```python
df = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/transactions/")
df.groupBy("record_source").count().show()
```

Expected sources:

* `trades_csv`
* `streaming_socket`

---

## 14.3 Check processed files registry

```python
import json

with open("/home/jovyan/work/data/ingestion_state/processed_trade_files/processed_files.json", "r", encoding="utf-8") as f:
    print(json.load(f))
```

---

## 14.4 Check that files were moved

```python
import os

print(os.listdir("/home/jovyan/work/data/data_source/trades_processed/"))
```

---

## 14.5 Check Silver row count

```python
spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction/").count()
```

---

## 14.6 Check Silver deduplication

```python
from pyspark.sql.functions import countDistinct

df_silver = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction/")

df_silver.select(
    countDistinct("transaction_id").alias("distinct_transaction_id_count")
).show()
```

---

# 15. What Students Should Observe

Students should notice the following:

### Basic ingestion is easy

Reading files and streams is the easy part.

### Reliable ingestion is harder

The difficult part is managing:

* late events
* duplicate events
* restart safety
* reprocessing control
* state tracking

### Exactly-once is architectural

It is not just one option or one checkbox.

It comes from combining:

* checkpoints
* event keys
* deduplication
* incremental logic
* controlled writes

That is an important professional lesson.

---

# 16. Common Errors and Fixes

---

## Error: stream restarts and duplicates appear

**Cause:** no deterministic event key or no checkpoint

**Fix:** use:

* `event_id`
* `dropDuplicates`
* checkpoint folder

---

## Error: same batch file processed twice

**Cause:** no processed-file state tracking

**Fix:** keep processed file registry and move files after success

---

## Error: very late streaming records disappear

**Cause:** watermark too strict

**Fix:** increase the watermark window, for example:

```python
.withWatermark("trade_event_time", "30 minutes")
```

---

## Error: Silver still contains repeated data

**Cause:** Bronze retries or duplicate events are not normalized downstream

**Fix:** deduplicate Silver using a deterministic transaction key

---

# 17. Closing Recap

In this lab, you moved from simple ingestion into real streaming engineering.

You implemented:

* a simplified **Auto Loader style ingestion pattern**
* **watermark-based incremental streaming**
* **checkpointed streaming recovery**
* **deduplication using deterministic event keys**
* **idempotent Silver incremental processing**

This is an important evolution in your platform journey.

You are no longer only building a data lake.

You are learning how to make that data lake **operationally reliable**.

That is one of the biggest differences between academic toy pipelines and enterprise-grade data platforms.

---

# 18. Suggested Discussion Questions for Students

1. Why is a watermark necessary in streaming systems?
2. What problem does checkpointing solve?
3. Why is detecting only new files better than scanning all files every time?
4. Why can exactly-once behavior require both streaming logic and downstream deduplication?
5. Why should Bronze remain append-oriented even when duplicates might exist?
6. Why is Silver a better place for idempotent reconciliation?

---

# 19. Optional Enterprise Extension Ideas

For future improvements, students could implement:

* micro-batch monitoring dashboard
* dead-letter queue for malformed records
* quarantine folder for invalid trade files
* audit table for ingestion runs
* job run IDs and orchestration metadata
* partitioned Bronze by ingestion date
* MERGE-based Silver logic with Delta Lake or Iceberg
* SLA monitoring and alerting