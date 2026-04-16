MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---
**First you learn how Spark actually works and how to optimize it**
**Then you stress the system and recover it**

# LAB 10 — Platform Performance, Optimization, and Resilience

This lab is divided into two major sections:

```
LAB 10 Part 1 — Spark Performance Engineering
LAB 10 Part 2 — Chaos Engineering for Data Platforms
```

Students will learn both:

• **how to make Spark fast**
• **how to recover when the platform breaks**

This lab simulates the real responsibilities of **Data Platform Engineers and Data Architects**.

---

# LAB 10 — Part 1

# Spark Performance Engineering and Optimization

---

# 1. Lab Objective

In this part of the lab students will explore **how Spark executes queries internally** and how to optimize data pipelines.

Students will learn how to:

• measure execution time
• inspect query execution plans
• understand shuffle operations
• optimize joins
• design partition strategies
• improve file layout in the data lake
• use caching correctly
• analyze execution behavior using the Spark UI

This lab provides a **deep understanding of what happens under the hood in Spark**.

---

# 2. Learning Topics

This part introduces the following core engineering concepts.

```
Understanding Spark Execution
Partitioning Fundamentals
Data Lake Partitioning Strategy
Shuffle Optimization
Caching and Persistence
Query Plan Optimization
Broadcast Joins
File Size Optimization
Execution Time Measurement
Spark UI Deep Dive
```

---

# 3. Platform Context

Students will use the existing ManTradeCoin platform.

Relevant datasets:

```
Bronze
/home/jovyan/work/data/data_lake/bronze/transactions

Silver
/home/jovyan/work/data/data_lake/silver/tbl_transaction

Gold
fact_customer_transaction
fact_crypto_market
dim_customer
dim_date
dim_coin_type
```

These datasets were produced in previous labs.

---

# 4. Measuring Execution Time

Before optimizing anything we must measure performance.

Example:

```python
import time

start = time.time()

df = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")
df.groupBy("coin_pair").count().show()

end = time.time()

print("Execution time:", end - start)
```

Students must record:

```
Execution time before optimization
Execution time after optimization
```

---

# 5. Inspecting Execution Plans

Spark creates an execution plan for every query.

Students inspect plans using:

```python
df.explain("extended")
```

Important sections include:

```
Logical Plan
Optimized Logical Plan
Physical Plan
```

Students must identify:

• scans
• filters
• joins
• shuffle exchanges

---

# 6. Understanding Shuffle Operations

Shuffle is one of the most expensive operations in Spark.

Typical shuffle triggers include:

```
groupBy
join
orderBy
distinct
repartition
```

Example shuffle operation:

```python
df.groupBy("coin_pair").count()
```

Students should analyze:

• number of shuffle partitions
• shuffle read/write size
• stage boundaries in Spark UI

---

# 7. Partitioning Fundamentals

Spark distributes data into partitions.

Students inspect partitions:

```python
df.rdd.getNumPartitions()
```

Repartition example:

```python
df = df.repartition(8)
```

Coalesce example:

```python
df = df.coalesce(4)
```

Students must analyze:

• how partition count affects performance
• how skewed partitions slow down jobs

---

# 8. Data Lake Partitioning Strategy

Partitioning also exists at the **storage layer**.

Example:

```
data_lake/gold/fact_customer_transaction/
    coin_pair=BTC_USD
    coin_pair=ETH_USD
```

Students will write a partitioned dataset:

```python
df.write.partitionBy("coin_pair").parquet("optimized_dataset")
```

Students must analyze:

• how partition pruning improves performance

---

# 9. Broadcast Joins

When joining a large dataset with a small dimension table, Spark can broadcast the smaller dataset.

Example:

```python
from pyspark.sql.functions import broadcast

fact.join(broadcast(dim_coin), "coin_pair")
```

Students compare performance with:

```
normal join
broadcast join
```

---

# 10. Caching and Persistence

Repeated queries on the same dataset can be optimized with caching.

Example:

```python
df.cache()
df.count()
```

Students inspect Spark UI storage tab to see cached datasets.

---

# 11. File Size Optimization

Too many small files reduce performance.

Students inspect files:

```python
spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/transactions").inputFiles()
```

Optimization example:

```python
df.repartition(8).write.parquet("optimized_bronze")
```

Students compare:

```
many small files
fewer large files
```

---

# 12. Spark UI Deep Dive

Students open Spark UI.

```
http://spark.lab.manuelhernandezgiuliani.com
```

They analyze:

```
Jobs
Stages
Tasks
Executors
Storage
SQL
```

Students must identify:

• slow stages
• shuffle-heavy operations
• executor imbalance

---

# 13. Performance Optimization Challenge

Students must optimize a slow query:

```
calculate total traded value per coin and per day
```

They must apply:

```
partition optimization
broadcast join
caching
shuffle tuning
```

Students measure performance improvement.

---

# LAB 10 — Part 2

# Chaos Engineering for Data Platforms

---

# 14. Lab Objective

In this part students will simulate **real production failures** and recover the platform.

They will investigate failures including:

```
node failures
corrupted data files
duplicate ingestion
late streaming events
market volatility spikes
```

Students must diagnose the problem and recover the platform.

---

# 15. Chaos Scenario 1 — Spark Worker Failure

Students simulate compute node failure.

```
docker stop mahg_bigdata_lab-spark-worker-1
```

Students observe Spark recovering tasks and redistributing workload.

---

# 16. Chaos Scenario 2 — Corrupted Data

Students introduce malformed files into:

```
/home/jovyan/work/data/data_source/trades
```

They analyze ingestion failure and propose data quarantine strategies.

---

# 17. Chaos Scenario 3 — Duplicate Ingestion

Students ingest the same file twice.

They verify that deduplication prevents duplicates in Silver.

---

# 18. Chaos Scenario 4 — Late Streaming Events

Students pause the streaming producer and restart it.

They analyze how watermark logic handles late events.

---

# 19. Chaos Scenario 5 — Market Shock Event

Students run the shock generator:

```
python generate_market_shocks.py
```

This introduces extreme trading behavior.

Students investigate:

```
data skew
shuffle imbalance
pipeline performance
```

---

# 20. Observability Tools

Students must use:

```
Spark UI
execution plans
data validation queries
log inspection
```

to diagnose failures.

---

# 21. Final Assignment

Students produce a **Platform Engineering Report** including:

```
performance optimizations implemented
execution plan analysis
Spark UI screenshots
failure investigations
platform recovery strategies
```

---

# 22. What Students Achieve

After LAB 10 students understand:

```
Spark internals
performance engineering
distributed system failures
data platform resilience
```

This knowledge moves them from **data engineers to platform engineers**.
