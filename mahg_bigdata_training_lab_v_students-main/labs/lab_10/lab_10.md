MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 10 — Part 1

# Spark Performance Engineering

## Exercises 1–15 with detailed scripts

---

## Common setup for all exercises

Students should start from the same setup.

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, sum as spark_sum, avg, broadcast, to_date
import time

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

transaction_path = f"{silver_base}/tbl_transaction"
coin_path = f"{silver_base}/tbl_coin"

df_tx = spark.read.parquet(transaction_path)
df_coin = spark.read.parquet(coin_path)

print("Transaction rows:", df_tx.count())
print("Coin rows:", df_coin.count())

df_tx.printSchema()
df_coin.printSchema()
```

---

## Exercise 1 — Inspect dataset size

### Objective

Understand the scale of the Silver transaction dataset before any optimization.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

total_rows = df_tx.count()
print("Total rows in Silver transactions:", total_rows)

df_tx.show(10, truncate=False)
```

### What students should observe

* total row count
* first rows
* whether the dataset is small, medium, or large for their environment

---

## Exercise 2 — Inspect partition count

### Objective

Check how many partitions Spark created for the dataset.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

num_partitions = df_tx.rdd.getNumPartitions()
print("Number of partitions:", num_partitions)
```

### What students should observe

* current number of partitions
* whether it looks too low or too high for the local lab cluster

---

## Exercise 3 — Inspect schema and data types

### Objective

Verify whether the dataset has efficient analytical types.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

df_tx.printSchema()

for field in df_tx.schema.fields:
    print(f"{field.name}: {field.dataType}")
```

### What students should observe

* whether numeric fields are numeric
* whether dates are strings or real date/timestamp types
* whether wrong types could hurt performance or correctness

---

## Exercise 4 — Inspect a simple execution plan

### Objective

Inspect how Spark plans a simple aggregation.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

query_df = df_tx.groupBy("coin_pair").count()

print("Execution plan:")
query_df.explain("extended")
```

### What students should observe

* physical plan
* whether an Exchange appears
* whether Spark introduces shuffle for the aggregation

---

## Exercise 5 — Measure execution time baseline

### Objective

Measure the runtime of a simple query before optimization.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

start = time.time()

result = df_tx.groupBy("coin_pair").count()
result.show()

end = time.time()

print("Baseline execution time (seconds):", round(end - start, 4))
```

### What students should observe

* baseline runtime
* this will be used later to compare improvements

---

## Exercise 6 — Repartition to 2, 8, and 32 partitions

### Objective

Understand how partition count affects execution time.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

for n in [2, 8, 32]:
    df_test = df_tx.repartition(n)

    print(f"\nTesting with {n} partitions")
    print("Actual partitions:", df_test.rdd.getNumPartitions())

    start = time.time()
    df_test.groupBy("coin_pair").count().show()
    end = time.time()

    print(f"Execution time with {n} partitions:", round(end - start, 4), "seconds")
```

### What students should observe

* too few partitions can reduce parallelism
* too many partitions can add overhead
* there is no single magic number

---

## Exercise 7 — Compare repartition vs coalesce

### Objective

Understand the difference between repartitioning and coalescing.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

df_rep = df_tx.repartition(4)
df_coa = df_tx.coalesce(4)

print("Repartition partitions:", df_rep.rdd.getNumPartitions())
print("Coalesce partitions:", df_coa.rdd.getNumPartitions())

print("\nRepartition execution")
start = time.time()
df_rep.groupBy("coin_pair").count().show()
end = time.time()
print("Repartition time:", round(end - start, 4), "seconds")

print("\nCoalesce execution")
start = time.time()
df_coa.groupBy("coin_pair").count().show()
end = time.time()
print("Coalesce time:", round(end - start, 4), "seconds")
```

### What students should observe

* repartition usually triggers a full shuffle
* coalesce reduces partitions with less movement when possible
* coalesce is usually cheaper for reducing partition count

---

## Exercise 8 — Repartition by coin_pair

### Objective

See how repartitioning on a business key affects processing.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

df_partitioned = df_tx.repartition("coin_pair")

print("Partitions after repartition by coin_pair:", df_partitioned.rdd.getNumPartitions())

start = time.time()
df_partitioned.groupBy("coin_pair").count().show()
end = time.time()

print("Execution time:", round(end - start, 4), "seconds")
```

### What students should observe

* repartitioning by key may improve some aggregations
* performance depends on data distribution
* skew can still remain if one key dominates

---

## Exercise 9 — Analyze partition size distribution

### Objective

Inspect how evenly data is distributed across partitions.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction").repartition(8, "coin_pair")

partition_sizes = df_tx.rdd.mapPartitions(lambda it: [sum(1 for _ in it)]).collect()

print("Partition sizes:")
for i, size in enumerate(partition_sizes):
    print(f"Partition {i}: {size} rows")
```

### What students should observe

* whether partitions are balanced
* whether some partitions are much larger than others

---

## Exercise 10 — Detect skew

### Objective

Identify whether one key dominates the workload.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

df_skew = (
    df_tx.groupBy("coin_pair")
    .count()
    .orderBy(col("count").desc())
)

df_skew.show(20, truncate=False)
```

### What students should observe

* which coin pairs dominate the dataset
* whether one value such as BTC_USD or ETH_USD is much larger than the rest
* possible skew risk during grouping and joins

---

## Exercise 11 — Trigger a heavier shuffle

### Objective

Create a wider aggregation and inspect the resulting plan.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

# adapt date column if needed
date_col = "trade_timestamp" if "trade_timestamp" in df_tx.columns else df_tx.columns[0]

df_test = df_tx.withColumn("trade_date", to_date(col(date_col)))

query_df = (
    df_test.groupBy("coin_pair", "trade_date")
    .count()
)

query_df.explain("extended")
query_df.show(20, truncate=False)
```

### What students should observe

* more complex groupBy usually means more shuffle
* physical plan should show Exchange
* grouping by multiple columns often increases cost

---

## Exercise 12 — Observe shuffle in Spark UI

### Objective

Connect the code execution with Spark UI evidence.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

start = time.time()

(
    df_tx.groupBy("coin_pair")
    .agg(
        count("*").alias("total_trades")
    )
    .orderBy(col("total_trades").desc())
    .show()
)

end = time.time()

print("Execution time:", round(end - start, 4), "seconds")
print("Now inspect the Spark UI Jobs, Stages, and SQL tabs.")
```

### What students should observe in Spark UI

* one or more stages
* shuffle read / shuffle write
* task distribution
* stage duration

---

## Exercise 13 — Tune spark.sql.shuffle.partitions

### Objective

Observe how shuffle partition configuration changes runtime.

### Script

```python
for shuffle_parts in [8, 32, 128]:
    spark.conf.set("spark.sql.shuffle.partitions", shuffle_parts)

    print(f"\nTesting spark.sql.shuffle.partitions = {shuffle_parts}")

    df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

    start = time.time()
    (
        df_tx.groupBy("coin_pair")
        .count()
        .show()
    )
    end = time.time()

    print("Execution time:", round(end - start, 4), "seconds")
```

### What students should observe

* low shuffle partitions may reduce parallelism
* excessive shuffle partitions may introduce scheduler overhead
* tuning must be measured, not guessed

---

## Exercise 14 — Rewrite a query to reduce shuffle impact

### Objective

Compare a more expensive workflow with a simpler one.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")

print("Version 1: distinct + groupBy")
start = time.time()
(
    df_tx.select("coin_pair", "customer_id")
    .distinct()
    .groupBy("coin_pair")
    .count()
    .show()
)
end = time.time()
print("Version 1 time:", round(end - start, 4), "seconds")

print("\nVersion 2: direct groupBy")
start = time.time()
(
    df_tx.groupBy("coin_pair")
    .agg(count("customer_id").alias("client_rows"))
    .show()
)
end = time.time()
print("Version 2 time:", round(end - start, 4), "seconds")
```

### What students should observe

* extra `distinct()` often adds unnecessary shuffle
* simpler logic may execute faster
* query design matters as much as infrastructure

---

## Exercise 15 — Standard join vs broadcast join

### Objective

Compare normal join behavior against broadcast join behavior.

### Script

```python
df_tx = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_transaction")
df_coin = spark.read.parquet("/home/jovyan/work/data/data_lake/silver/tbl_coin")

# adapt join columns if needed
tx_join_col = "coin_pair" if "coin_pair" in df_tx.columns else df_tx.columns[0]
coin_join_col = "coin_code" if "coin_code" in df_coin.columns else df_coin.columns[0]

print("Standard join")
start = time.time()
standard_join = df_tx.join(df_coin, df_tx[tx_join_col] == df_coin[coin_join_col], "left")
standard_join.count()
end = time.time()
print("Standard join time:", round(end - start, 4), "seconds")

print("\nBroadcast join")
start = time.time()
broadcast_join = df_tx.join(broadcast(df_coin), df_tx[tx_join_col] == df_coin[coin_join_col], "left")
broadcast_join.count()
end = time.time()
print("Broadcast join time:", round(end - start, 4), "seconds")

print("\nStandard join execution plan")
standard_join.explain()

print("\nBroadcast join execution plan")
broadcast_join.explain()
```

### What students should observe

* broadcast joins usually avoid large shuffle on small dimension tables
* execution plan should show a different join strategy
* small dimensions are good candidates for broadcasting

