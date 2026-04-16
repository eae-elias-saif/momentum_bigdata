MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 10 — Part 1

# Spark Performance Engineering

## Exercises 16–30 with detailed scripts

---

## Common setup for these exercises

Students should keep using the same setup.

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, sum as spark_sum, avg, broadcast, to_date
import time
import os

spark = (
    SparkSession.builder
    .appName("LAB_10_ManTradeCoin_Performance")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.driver.memory", "2g")
    .config("spark.executor.memory", "2g")
    .enableHiveSupport()
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

silver_base = "/home/jovyan/work/data/data_lake/silver"
gold_base = "/home/jovyan/work/data/data_lake/gold"
lab10_base = "/home/jovyan/work/data/data_lake/lab10"

transaction_path = f"{silver_base}/tbl_transaction"
coin_path = f"{silver_base}/tbl_coin"

df_tx = spark.read.parquet(transaction_path)
df_coin = spark.read.parquet(coin_path)

print("Transaction rows:", df_tx.count())
print("Coin rows:", df_coin.count())
```

---

## Exercise 16 — Inspect the join strategy in detail

### Objective

Inspect how Spark decides the physical join strategy.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")
df_coin = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_coin")

tx_join_col = "coin_pair" if "coin_pair" in df_tx.columns else df_tx.columns[0]
coin_join_col = "coin_code" if "coin_code" in df_coin.columns else df_coin.columns[0]

joined_df = df_tx.join(df_coin, df_tx[tx_join_col] == df_coin[coin_join_col], "left")

print("Join execution plan:")
joined_df.explain("extended")
```

### What students should observe

* whether Spark uses SortMergeJoin, BroadcastHashJoin, or another strategy
* whether Exchange appears before the join
* how physical plans reveal the real runtime strategy

---

## Exercise 17 — Force a broadcast join with a hint

### Objective

Compare the default join strategy with an explicitly broadcasted dimension table.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")
df_coin = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_coin")

tx_join_col = "coin_pair" if "coin_pair" in df_tx.columns else df_tx.columns[0]
coin_join_col = "coin_code" if "coin_code" in df_coin.columns else df_coin.columns[0]

print("Default join:")
default_join = df_tx.join(df_coin, df_tx[tx_join_col] == df_coin[coin_join_col], "left")
default_join.explain()

print("\nBroadcast join:")
broadcast_join = df_tx.join(broadcast(df_coin), df_tx[tx_join_col] == df_coin[coin_join_col], "left")
broadcast_join.explain()

print("\nMeasuring default join")
start = time.time()
default_join.count()
end = time.time()
print("Default join time:", round(end - start, 4), "seconds")

print("\nMeasuring broadcast join")
start = time.time()
broadcast_join.count()
end = time.time()
print("Broadcast join time:", round(end - start, 4), "seconds")
```

### What students should observe

* whether the broadcast hint changes the physical plan
* whether the join becomes faster
* whether shuffle is reduced or avoided

---

## Exercise 18 — Inspect the auto broadcast threshold

### Objective

Understand the Spark setting that controls automatic broadcast decisions.

### Script

```python
threshold = spark.conf.get("spark.sql.autoBroadcastJoinThreshold")
print("spark.sql.autoBroadcastJoinThreshold =", threshold)
```

### What students should observe

* the configured threshold in bytes
* that Spark automatically broadcasts only when the smaller side is below this limit
* that broadcast behavior is configurable, not magical

---

## Exercise 19 — Disable automatic broadcast joins

### Objective

Observe performance when Spark is not allowed to broadcast small dimension tables automatically.

### Script

```python
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", -1)

df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")
df_coin = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_coin")

tx_join_col = "coin_pair" if "coin_pair" in df_tx.columns else df_tx.columns[0]
coin_join_col = "coin_code" if "coin_code" in df_coin.columns else df_coin.columns[0]

join_df = df_tx.join(df_coin, df_tx[tx_join_col] == df_coin[coin_join_col], "left")

print("Execution plan with auto broadcast disabled:")
join_df.explain()

start = time.time()
join_df.count()
end = time.time()

print("Join time with auto broadcast disabled:", round(end - start, 4), "seconds")

# restore a sensible value afterwards
spark.conf.unset("spark.sql.autoBroadcastJoinThreshold")
```

### What students should observe

* the join strategy after broadcast is disabled
* whether Spark falls back to a heavier join plan
* performance degradation compared with broadcast-enabled runs

---

## Exercise 20 — Compare three join strategies side by side

### Objective

Compare default join, forced broadcast join, and disabled broadcast join in one exercise.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")
df_coin = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_coin")

tx_join_col = "coin_pair" if "coin_pair" in df_tx.columns else df_tx.columns[0]
coin_join_col = "coin_code" if "coin_code" in df_coin.columns else df_coin.columns[0]

results = []

# 1. Default
spark.conf.unset("spark.sql.autoBroadcastJoinThreshold")
start = time.time()
default_join = df_tx.join(df_coin, df_tx[tx_join_col] == df_coin[coin_join_col], "left")
default_join.count()
end = time.time()
results.append(("default_join", round(end - start, 4)))

# 2. Forced broadcast
start = time.time()
forced_broadcast_join = df_tx.join(broadcast(df_coin), df_tx[tx_join_col] == df_coin[coin_join_col], "left")
forced_broadcast_join.count()
end = time.time()
results.append(("forced_broadcast_join", round(end - start, 4)))

# 3. Broadcast disabled
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", -1)
start = time.time()
disabled_broadcast_join = df_tx.join(df_coin, df_tx[tx_join_col] == df_coin[coin_join_col], "left")
disabled_broadcast_join.count()
end = time.time()
results.append(("broadcast_disabled_join", round(end - start, 4)))

spark.conf.unset("spark.sql.autoBroadcastJoinThreshold")

for name, runtime in results:
    print(name, "=>", runtime, "seconds")
```

### What students should observe

* the relative cost of each join strategy
* whether the forced broadcast is fastest
* that default behavior is not always the best or worst, but must be measured

---

## Exercise 21 — Inspect the physical files of a dataset

### Objective

Inspect how many files exist behind a Parquet dataset.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

files = df_tx.inputFiles()

print("Total files:", len(files))
for f in files[:20]:
    print(f)
```

### What students should observe

* the number of physical files
* that a logical dataset may be backed by many small files
* file layout matters for performance

---

## Exercise 22 — Measure approximate file sizes

### Objective

Estimate whether the dataset suffers from the small files problem.

### Script

```python
from urllib.parse import urlparse

df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")
files = df_tx.inputFiles()

sizes = []
for f in files:
    local_path = f.replace("file:", "") if f.startswith("file:") else urlparse(f).path
    if os.path.exists(local_path):
        sizes.append(os.path.getsize(local_path))

if sizes:
    print("Total files measured:", len(sizes))
    print("Min file size (bytes):", min(sizes))
    print("Max file size (bytes):", max(sizes))
    print("Avg file size (bytes):", sum(sizes) / len(sizes))
else:
    print("Could not resolve file sizes from inputFiles().")
```

### What students should observe

* whether average files are very small
* whether there is strong variation in file sizes
* why tiny files create metadata and scheduling overhead

---

## Exercise 23 — Compact small files into fewer larger files

### Objective

Rewrite the dataset with fewer files.

### Script

```python
optimized_path = "/home/jovyan/work/data/data_lake/lab10/optimized_transactions_compacted"

df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

(
    df_tx.repartition(4)
    .write
    .mode("overwrite")
    .parquet(optimized_path)
)

df_optimized = spark.read.parquet(optimized_path)
optimized_files = df_optimized.inputFiles()

print("Compacted dataset file count:", len(optimized_files))
for f in optimized_files[:20]:
    print(f)
```

### What students should observe

* file count should decrease compared with the original layout
* larger files usually improve scan efficiency
* compaction is a physical optimization, not a business transformation

---

## Exercise 24 — Compare read performance before and after compaction

### Objective

Measure whether compaction improves read and aggregation speed.

### Script

```python
original_path = "/home/jovyan/work/data/data_lake/silver/tbl_transaction"
optimized_path = "/home/jovyan/work/data/data_lake/lab10/optimized_transactions_compacted"

print("Original dataset")
start = time.time()
spark.read.parquet(original_path).groupBy("coin_pair").count().show()
end = time.time()
print("Original dataset time:", round(end - start, 4), "seconds")

print("\nCompacted dataset")
start = time.time()
spark.read.parquet(optimized_path).groupBy("coin_pair").count().show()
end = time.time()
print("Compacted dataset time:", round(end - start, 4), "seconds")
```

### What students should observe

* whether fewer files improved performance
* that storage layout can affect query time even if the data content is unchanged

---

## Exercise 25 — Write a partitioned dataset and test partition pruning

### Objective

Understand how storage partitioning improves filtered queries.

### Script

```python
partitioned_path = "/home/jovyan/work/data/data_lake/lab10/optimized_transactions_partitioned"

df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

(
    df_tx.write
    .mode("overwrite")
    .partitionBy("coin_pair")
    .parquet(partitioned_path)
)

df_partitioned = spark.read.parquet(partitioned_path)

print("Partitioned dataset created.")

start = time.time()
df_partitioned.filter(col("coin_pair") == "BTC_USD").count()
end = time.time()

print("Filtered query time on partitioned dataset:", round(end - start, 4), "seconds")

print("\nExecution plan:")
df_partitioned.filter(col("coin_pair") == "BTC_USD").explain("extended")
```

### What students should observe

* the physical directory layout should now include partition folders
* filtered queries on coin_pair may become faster
* the plan should show partition filtering behavior

---

## Exercise 26 — Check whether AQE is enabled

### Objective

Inspect the Adaptive Query Execution setting.

### Script

```python
aqe_enabled = spark.conf.get("spark.sql.adaptive.enabled")
print("spark.sql.adaptive.enabled =", aqe_enabled)
```

### What students should observe

* whether AQE is already active
* AQE can optimize plans at runtime based on observed data characteristics

---

## Exercise 27 — Compare execution with AQE enabled vs disabled

### Objective

Measure the impact of Adaptive Query Execution.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

# adapt the date column if needed
date_col = "trade_timestamp" if "trade_timestamp" in df_tx.columns else df_tx.columns[0]
df_test = df_tx.withColumn("trade_date", to_date(col(date_col)))

# AQE enabled
spark.conf.set("spark.sql.adaptive.enabled", "true")
start = time.time()
(
    df_test.groupBy("coin_pair", "trade_date")
    .count()
    .show()
)
end = time.time()
print("AQE enabled time:", round(end - start, 4), "seconds")

# AQE disabled
spark.conf.set("spark.sql.adaptive.enabled", "false")
start = time.time()
(
    df_test.groupBy("coin_pair", "trade_date")
    .count()
    .show()
)
end = time.time()
print("AQE disabled time:", round(end - start, 4), "seconds")

# restore
spark.conf.set("spark.sql.adaptive.enabled", "true")
```

### What students should observe

* runtime differences with AQE on and off
* AQE may improve performance by adapting shuffle and join behavior at runtime

---

## Exercise 28 — Inspect the execution plan with AQE

### Objective

Observe how plans look when AQE is active.

### Script

```python
spark.conf.set("spark.sql.adaptive.enabled", "true")

df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")
date_col = "trade_timestamp" if "trade_timestamp" in df_tx.columns else df_tx.columns[0]
df_test = df_tx.withColumn("trade_date", to_date(col(date_col)))

query_df = (
    df_test.groupBy("coin_pair", "trade_date")
    .count()
)

query_df.explain("extended")
```

### What students should observe

* AdaptiveSparkPlan may appear in the physical plan
* Spark can change parts of the plan after execution starts
* runtime adaptation is one of Spark’s advanced optimizations

---

## Exercise 29 — Full optimization challenge

### Objective

Optimize a realistic analytical query using multiple techniques together.

### Query goal

Calculate daily traded value per coin pair and enrich the result with coin dimension data.

### Script

```python
spark.conf.set("spark.sql.adaptive.enabled", "true")
spark.conf.set("spark.sql.shuffle.partitions", "16")

df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")
df_coin = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_coin")

# adapt columns if needed
date_col = "trade_timestamp" if "trade_timestamp" in df_tx.columns else df_tx.columns[0]
tx_join_col = "coin_pair" if "coin_pair" in df_tx.columns else df_tx.columns[0]
coin_join_col = "coin_code" if "coin_code" in df_coin.columns else df_coin.columns[0]

df_work = (
    df_tx
    .withColumn("trade_date", to_date(col(date_col)))
)

# add a metric column if available
numeric_cols = df_work.columns
value_expr_col = None
if "gross_value" in numeric_cols:
    value_expr_col = "gross_value"
elif "amount" in numeric_cols:
    value_expr_col = "amount"
elif "price" in numeric_cols:
    value_expr_col = "price"

if value_expr_col is None:
    raise ValueError("No suitable numeric value column found for the challenge.")

baseline_query = (
    df_work.groupBy(tx_join_col, "trade_date")
    .agg(spark_sum(value_expr_col).alias("daily_value"))
    .join(df_coin, col(tx_join_col) == df_coin[coin_join_col], "left")
)

print("Baseline query")
start = time.time()
baseline_query.show(20, truncate=False)
end = time.time()
print("Baseline time:", round(end - start, 4), "seconds")

optimized_tx = df_work.repartition(8, tx_join_col).cache()
optimized_tx.count()

optimized_query = (
    optimized_tx.groupBy(tx_join_col, "trade_date")
    .agg(spark_sum(value_expr_col).alias("daily_value"))
    .join(broadcast(df_coin), col(tx_join_col) == df_coin[coin_join_col], "left")
)

print("\nOptimized query")
start = time.time()
optimized_query.show(20, truncate=False)
end = time.time()
print("Optimized time:", round(end - start, 4), "seconds")

print("\nOptimized execution plan")
optimized_query.explain("extended")
```

### What students should observe

* the optimized version should often outperform the baseline
* combining AQE, tuned partitions, caching, and broadcast joins can significantly improve runtime
* optimization is cumulative and experimental

---

## Exercise 30 — Spark UI deep dive report

### Objective

Use Spark UI as a professional performance investigation tool.

### Script

```python
spark.conf.set("spark.sql.adaptive.enabled", "true")
spark.conf.set("spark.sql.shuffle.partitions", "16")

df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")
date_col = "trade_timestamp" if "trade_timestamp" in df_tx.columns else df_tx.columns[0]

df_test = (
    df_tx
    .withColumn("trade_date", to_date(col(date_col)))
    .repartition(8, "coin_pair")
)

start = time.time()

(
    df_test.groupBy("coin_pair", "trade_date")
    .agg(
        count("*").alias("total_trades")
    )
    .orderBy(col("total_trades").desc())
    .show(50, truncate=False)
)

end = time.time()
print("Execution time:", round(end - start, 4), "seconds")
print("Now inspect Spark UI and prepare the report.")
```

### What students should do in Spark UI

Students must inspect:

* **Jobs tab**

  * how many jobs were created
  * overall job duration

* **Stages tab**

  * which stages were slowest
  * whether shuffle boundaries are visible

* **Tasks tab**

  * whether tasks are balanced or skewed
  * whether one task runs much longer than others

* **SQL tab**

  * query DAG
  * execution details for each operator

* **Executors tab**

  * memory usage
  * task distribution
  * executor imbalance

### What students should submit

A short performance report including:

* query name
* execution time
* partition count
* shuffle partition setting
* whether AQE was enabled
* screenshots from Spark UI
* one identified bottleneck
* one optimization recommendation

