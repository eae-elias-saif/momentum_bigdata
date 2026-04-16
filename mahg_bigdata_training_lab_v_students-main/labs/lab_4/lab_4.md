MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 4 — ManTradeCoin: Spark Fundamentals with Customer Master Data

## Objective of the lab

In this lab you will learn the core Spark DataFrame and RDD operations using the customer master dataset.
By the end of the lab, you will be able to:

* create a Spark Session
* load a CSV into a DataFrame
* inspect schema and columns
* select, filter, transform, aggregate, sort, join and cache data
* run Spark SQL
* write Parquet files
* use foundational RDD operations such as `parallelize`, `take`, `map`, `filter`, `groupByKey`, value flipping, list aggregation, and average calculation

This lab is the mandatory bridge between:

* **LAB 3 — Docker Compose + Platform Provisioning**
  and
* **LAB 5 — Medallion Design + Batch Bronze + Historic + Catalog + Schema**

---

## Pre-requisites of the lab

Before starting, confirm all LAB 3 services are up.

### Action to run

From **Visual Studio Code terminal**, in the folder containing `docker-compose.yml`:

```bash
docker compose up --build -d
```

### Expected outcome

Containers should start successfully, especially:

* `spark-master`
* `spark-worker-1`
* `spark-worker-2`
* `jupyter`

### Why it matters

LAB 4 depends on the Spark cluster and Jupyter environment created in LAB 3. You can do the labs in colab (see: [Colab](colab.md) or [Colab with VSC](colab_vsc.md)).


### Validate step

Run:

```bash
docker ps
```

### Must see

Containers similar to:

* `mahg_bigdata_lab-spark-master`
* `mahg_bigdata_lab-spark-worker-1`
* `mahg_bigdata_lab-spark-worker-2`
* `mahg_bigdata_lab-jupyter`

### What you achieved

You confirmed the lab platform is running and ready for Spark work.

---

## Dataset explanation: `clients_master_data.csv`

This dataset contains customer master information that can later be used as a dimension source for the Medallion architecture in future labs.

### Business meaning of the columns

* `client_id`: unique customer identifier
* `name`, `surname`: customer identity
* `country`: country of residence
* `gender`: customer gender
* `age`: age in years
* `email`: unique email
* `marital_status`: marital category
* `has_children`: boolean flag
* `economic_social_status`: segmentation level (`Low`, `Middle`, `High`)
* `income_eur_year`: annual income in euros
* `preferred_food`: customer preference example attribute

### Why this dataset is good for LAB 4

It has:

* strings
* integers
* boolean-like business data
* segmentation fields
* enough variety for filtering, grouping, SQL and joins

### Important profiling observations

From the provided file:

* total rows: **200**
* total columns: **12**
* no nulls detected
* no duplicates detected
* unique `client_id`: **200**
* `economic_social_status` values:

  * `Low`
  * `Middle`
  * `High`

### Income range by status observed in the file

Raw observed ranges:

* `Low`: 9000 to 35000
* `Middle`: 25000 to 110000
* `High`: 80000 to 292363

You can see the raw ranges overlap. For the educational join exercise, we will create a **cleaned bandwidth table** with non-overlapping limits.

---

# Step-by-step LAB 4 guide

Create a new notebook, for example:

```text
notebooks/lab_4_spark_fundamentals.ipynb
```

---

## Step 1 — Create a Spark Session

### Action to run

```python
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("LAB_4_ManTradeCoin_Spark_Fundamentals")
    .master("spark://spark-master:7077")
    .getOrCreate()
)

spark
```

### Expected outcome

A Spark session object is created and connected to the Spark master.

### Why it matters

The Spark Session is the entry point for:

* DataFrames
* SQL
* file reads/writes
* RDD access

### Validate step

```python
spark.version
```

```python
spark.sparkContext.master
```

### Must see

* a Spark version string
* master similar to:

```text
spark://spark-master:7077
```

### What you achieved

You connected your notebook to the distributed Spark environment.

---

## Step 2 — Read the CSV file into `df_clients_master_data`

### Action to run

```python
file_path = "data/data_source/customers/clients_master_data.csv"

df_clients_master_data = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv(file_path)
)
```

### Expected outcome

Spark loads the CSV into a DataFrame named `df_clients_master_data`.

### Why it matters

This is the foundation for every next transformation in the lab.

### Parameter explanation

* `header=True` → tells Spark the first row contains column names
* `inferSchema=True` → Spark attempts to detect numeric, boolean and string types
* `.csv(file_path)` → reads a CSV file from the mounted Jupyter path

### Validate step

```python
type(df_clients_master_data)
```

### Must see

A result like:

```text
pyspark.sql.dataframe.DataFrame
```

### What you achieved

You imported the customer master dataset into Spark.

---

## Step 3 — Show data from `df_clients_master_data`

### Action to run

```python
df_clients_master_data.show(10, truncate=False)
```

### Expected outcome

The first 10 rows display in tabular form.

### Why it matters

You visually confirm the file loaded correctly and the values look usable.

### Parameter explanation

* `10` → number of rows to display
* `truncate=False` → shows full text without cutting values

### Validate step

Check whether columns such as `client_id`, `economic_social_status`, and `income_eur_year` appear correctly.

### Must see

A table with customer rows.

### What you achieved

You performed the first data inspection.

---

## Step 4 — Print schema of `df_clients_master_data`

### Action to run

```python
df_clients_master_data.printSchema()
```

### Expected outcome

Spark prints the DataFrame schema.

### Why it matters

Schema inspection is essential before filtering, joining, aggregating and writing data.

### Validate step

Confirm:

* `age` is numeric
* `income_eur_year` is numeric
* `has_children` is boolean

### Must see

A schema similar to:

```text
root
 |-- client_id: string (nullable = true)
 |-- name: string (nullable = true)
 |-- surname: string (nullable = true)
 |-- country: string (nullable = true)
 |-- gender: string (nullable = true)
 |-- age: integer (nullable = true)
 |-- email: string (nullable = true)
 |-- marital_status: string (nullable = true)
 |-- has_children: boolean (nullable = true)
 |-- economic_social_status: string (nullable = true)
 |-- income_eur_year: integer (nullable = true)
 |-- preferred_food: string (nullable = true)
```

### What you achieved

You verified Spark interpreted the file correctly.

---

## Step 5 — List columns of `df_clients_master_data`

### Action to run

```python
df_clients_master_data.columns
```

### Expected outcome

A Python list with all column names.

### Why it matters

Listing columns helps when selecting, renaming, dropping and joining.

### Validate step

Check that there are 12 columns.

### Must see

A list containing:
`client_id`, `name`, `surname`, `country`, `gender`, `age`, `email`, `marital_status`, `has_children`, `economic_social_status`, `income_eur_year`, `preferred_food`

### What you achieved

You now know the exact structure of the dataset.

---

## Step 6 — Create `dataEconomic` sample data from `economic_social_status` and `income_eur_year`

Because the raw file has overlapping income ranges between statuses, we will create a **cleaned bandwidth reference table** for teaching joins.

### Action to run

```python
dataEconomic = [
    ("Low", 9000, 24999),
    ("Middle", 25000, 79999),
    ("High", 80000, 292363)
]
```

### Expected outcome

A Python list of tuples is created.

### Why it matters

This gives us a compact business lookup table to join against the customer dataset.

### Why these limits

The original dataset has overlapping status ranges:

* Low: 9000–35000
* Middle: 25000–110000
* High: 80000–292363

To create a cleaner educational reference:

* `Low` ends at `24999`
* `Middle` becomes `25000–79999`
* `High` starts at `80000`

This avoids overlap and makes the range table easier to interpret.

### Validate step

```python
dataEconomic
```

### Must see

Three tuples for `Low`, `Middle`, `High`.

### What you achieved

You created a small reference dataset for income bands.

---

## Step 7 — Define a schema for `dataEconomic`

### Action to run

```python
from pyspark.sql.types import StructType, StructField, StringType, IntegerType

schema = StructType([
    StructField("economic_social_status", StringType(), True),
    StructField("income_min", IntegerType(), True),
    StructField("income_max", IntegerType(), True)
])
```

### Expected outcome

A Spark schema object named `schema`.

### Why it matters

Explicit schemas are better than relying on inference when you control the structure.

### Validate step

```python
schema.simpleString()
```

### Must see

A schema description including:

* `economic_social_status`
* `income_min`
* `income_max`

### What you achieved

You defined the structure of the lookup table.

---

## Step 8 — Create DataFrame with schema: `dfdataEconomic`

### Action to run

```python
dfdataEconomic = spark.createDataFrame(dataEconomic, schema=schema)
```

### Expected outcome

A Spark DataFrame is created from the Python list.

### Why it matters

Now the economic band data can participate in joins and SQL.

### Validate step

```python
dfdataEconomic.show()
dfdataEconomic.printSchema()
```

### Must see

A table like:

```text
+----------------------+----------+----------+
|economic_social_status|income_min|income_max|
+----------------------+----------+----------+
|Low                   |9000      |24999     |
|Middle                |25000     |79999     |
|High                  |80000     |292363    |
+----------------------+----------+----------+
```

### What you achieved

You converted reference business logic into a Spark DataFrame.

---

## Step 9 — Select columns from `df_clients_master_data`

### Action to run

```python
df_clients_master_data.select(
    "client_id",
    "country",
    "economic_social_status",
    "income_eur_year"
).show(10, truncate=False)
```

### Expected outcome

Only the selected columns are displayed.

### Why it matters

Selection reduces clutter and improves performance in downstream steps.

### Validate step

Confirm only 4 columns appear.

### Must see

A smaller, more focused table.

### What you achieved

You learned column projection.

---

## Step 10 — Filter rows from `df_clients_master_data`

### Action to run

```python
df_clients_master_data.filter(
    (df_clients_master_data.country == "Spain") &
    (df_clients_master_data.income_eur_year >= 80000)
).show(10, truncate=False)
```

### Expected outcome

Only Spanish customers with annual income at least 80,000 are shown.

### Why it matters

Filtering is one of the most common Spark operations for analytics and cleansing.

### Validate step

```python
df_clients_master_data.filter(df_clients_master_data.country == "Spain").count()
```

### Must see

A subset of rows matching the condition.

### What you achieved

You learned row-level filtering with multiple conditions.

---

## Step 11 — Add a column to `df_clients_master_data`

### Action to run

```python
from pyspark.sql.functions import when, col

df_clients_master_data = df_clients_master_data.withColumn(
    "income_level",
    when(col("income_eur_year") >= 80000, "High Income")
    .when(col("income_eur_year") >= 25000, "Middle Income")
    .otherwise("Low Income")
)
```

### Expected outcome

A new column `income_level` is added.

### Why it matters

Derived columns are central in transformation pipelines.

### Validate step

```python
df_clients_master_data.select(
    "client_id", "income_eur_year", "income_level"
).show(10, truncate=False)
```

### Must see

Three income labels based on annual income.

### What you achieved

You created a business classification column.

---

## Step 12 — Rename a column in `df_clients_master_data`

### Action to run

```python
df_clients_master_data = df_clients_master_data.withColumnRenamed(
    "preferred_food",
    "food_preference"
)
```

### Expected outcome

The column name changes from `preferred_food` to `food_preference`.

### Why it matters

Renaming improves readability and standardization.

### Validate step

```python
df_clients_master_data.columns
```

### Must see

`food_preference` instead of `preferred_food`.

### What you achieved

You learned schema refactoring without changing the data itself.

---

## Step 13 — Drop a column from `df_clients_master_data`

### Action to run

```python
df_clients_master_data = df_clients_master_data.drop("food_preference")
```

### Expected outcome

The `food_preference` column is removed.

### Why it matters

Dropping columns is useful when cleaning or simplifying datasets.

### Validate step

```python
df_clients_master_data.columns
```

### Must see

`food_preference` no longer appears.

### What you achieved

You learned how to remove unnecessary columns.

---

## Step 14 — Add duplicates to `df_clients_master_data`

### Action to run

```python
df_duplicates = df_clients_master_data.limit(5)

df_clients_with_duplicates = df_clients_master_data.union(df_duplicates)
```

### Expected outcome

A new DataFrame is created with 5 duplicate rows added.

### Why it matters

This simulates real-world data quality issues so you can practice deduplication.

### Validate step

```python
df_clients_master_data.count(), df_clients_with_duplicates.count()
```

### Must see

The second count should be 5 rows larger.

### What you achieved

You created a realistic duplicate-handling scenario.

---

## Step 15 — Remove duplicates on `df_clients_master_data`

### Action to run

```python
df_clients_no_duplicates = df_clients_with_duplicates.dropDuplicates()
```

### Expected outcome

Duplicates are removed.

### Why it matters

Deduplication is a key cleansing step before Silver and Gold modeling in later labs.

### Validate step

```python
df_clients_with_duplicates.count(), df_clients_no_duplicates.count()
```

### Must see

The deduplicated count should return to the original row count.

### What you achieved

You learned how to remove duplicate records.

---

## Step 16 — Group By aggregation from `df_clients_master_data`

### Action to run

```python
from pyspark.sql.functions import count, avg, min, max

df_clients_master_data.groupBy("economic_social_status").agg(
    count("*").alias("total_clients"),
    avg("income_eur_year").alias("avg_income"),
    min("income_eur_year").alias("min_income"),
    max("income_eur_year").alias("max_income")
).show(truncate=False)
```

### Expected outcome

You get one row per `economic_social_status`.

### Why it matters

Grouping lets you summarize customer segments.

### Validate step

Check that the groups are `Low`, `Middle`, and `High`.

### Must see

3 grouped rows.

### What you achieved

You created segment-level metrics.

---

## Step 17 — Aggregations from `df_clients_master_data`

### Action to run

```python
df_clients_master_data.agg(
    count("*").alias("total_rows"),
    avg("income_eur_year").alias("avg_income_all"),
    min("income_eur_year").alias("min_income_all"),
    max("income_eur_year").alias("max_income_all")
).show()
```

### Expected outcome

A single summary row for the whole dataset.

### Why it matters

Global aggregations are basic profiling operations.

### Validate step

Confirm row count is 200 before duplicate simulation.

### Must see

One-row output with totals and statistics.

### What you achieved

You summarized the full dataset.

---

## Step 18 — Sort data from `df_clients_master_data`

### Action to run

```python
df_clients_master_data.orderBy(col("income_eur_year").desc()).show(10, truncate=False)
```

### Expected outcome

The highest income customers appear first.

### Why it matters

Sorting is useful for ranking and quality review.

### Validate step

Check that incomes are descending.

### Must see

Top income values at the top of the output.

### What you achieved

You learned ordered result exploration.

---

## Step 19 — Join `df_clients_master_data` and `dfdataEconomic`

### Action to run

```python
df_join_inner = df_clients_master_data.join(
    dfdataEconomic,
    on="economic_social_status",
    how="inner"
)

df_join_inner.select(
    "client_id",
    "economic_social_status",
    "income_eur_year",
    "income_min",
    "income_max"
).show(10, truncate=False)
```

### Expected outcome

The customer rows gain `income_min` and `income_max` from the reference table.

### Why it matters

Joins combine master data with lookup/reference data.

### Validate step

```python
df_join_inner.count()
```

### Must see

All customer rows should match because all statuses exist in the lookup table.

### What you achieved

You enriched the customer dataset with economic band metadata.

---

## Step 20 — Explain join types: inner, left, right, outer

### Action to run

```python
df_inner = df_clients_master_data.join(dfdataEconomic, on="economic_social_status", how="inner")
df_left = df_clients_master_data.join(dfdataEconomic, on="economic_social_status", how="left")
df_right = df_clients_master_data.join(dfdataEconomic, on="economic_social_status", how="right")
df_outer = df_clients_master_data.join(dfdataEconomic, on="economic_social_status", how="outer")
```

### Expected outcome

Four DataFrames with different join semantics.

### Why it matters

Join type controls which records survive when matches do or do not exist.

### Explanation

* **inner** → only matching rows from both DataFrames
* **left** → all rows from `df_clients_master_data`, matched rows from `dfdataEconomic`
* **right** → all rows from `dfdataEconomic`, matched rows from `df_clients_master_data`
* **outer** → all rows from both sides, matched where possible

### Validate step

```python
df_inner.count(), df_left.count(), df_right.count(), df_outer.count()
```

### Must see

With the current clean data, counts will likely be very similar because every status matches.

### What you achieved

You learned the conceptual and practical meaning of Spark join types.

---

## Step 21 — Register temporary SQL tables

### Action to run

```python
df_clients_master_data.createOrReplaceTempView("vw_clients_master_data")
dfdataEconomic.createOrReplaceTempView("vw_data_economic")
```

### Expected outcome

Both DataFrames become temporary SQL views.

### Why it matters

This enables SQL queries on top of DataFrames.

### Validate step

```python
spark.catalog.listTables()
```

### Must see

Views including:

* `vw_clients_master_data`
* `vw_data_economic`

### What you achieved

You prepared the datasets for Spark SQL.

---

## Step 22 — Run Spark SQL on `df_clients_master_data`

### Action to run

```python
spark.sql("""
    SELECT
        country,
        economic_social_status,
        COUNT(*) AS total_clients,
        ROUND(AVG(income_eur_year), 2) AS avg_income
    FROM vw_clients_master_data
    GROUP BY country, economic_social_status
    ORDER BY country, economic_social_status
""").show(50, truncate=False)
```

### Expected outcome

A grouped SQL summary by country and social status.

### Why it matters

Spark SQL is widely used because many engineers and analysts already know SQL.

### Validate step

Confirm rows are grouped and ordered.

### Must see

An aggregated SQL output table.

### What you achieved

You successfully queried Spark DataFrames using SQL syntax.

---

## Step 23 — Cache data on `df_clients_master_data`

### Action to run

```python
df_clients_master_data.cache()
df_clients_master_data.count()
```

### Expected outcome

The DataFrame is cached in memory after the first action.

### Why it matters

Caching improves performance when the same DataFrame is reused many times.

### Validate step

```python
df_clients_master_data.is_cached
```

### Must see

`True`

### What you achieved

You optimized reuse of the dataset for the remaining steps.

---

## Step 24 — Write data to Parquet in folder `data/lab_4`

### Action to run

```python
output_path = "data/lab_4/clients_master_data_parquet"

(
    df_clients_master_data.write
    .mode("overwrite")
    .parquet(output_path)
)
```

### Expected outcome

Parquet files are written under `data/lab_4/clients_master_data_parquet`.

### Why it matters

Parquet is a columnar format and is much better suited for analytics than raw CSV.

### Parameter explanation

* `mode("overwrite")` → replaces existing output
* `.parquet(output_path)` → writes in Parquet format

### Validate step

```python
import os
os.listdir("data/lab_4")
```

Or from notebook:

```python
spark.read.parquet(output_path).count()
```

### Must see

A folder with Parquet part files and Spark metadata.

### What you achieved

You persisted transformed data in an analytics-friendly format.

---

## Step 25 — Count rows from `df_clients_master_data`

### Action to run

```python
df_clients_master_data.count()
```

### Expected outcome

Total row count is returned.

### Why it matters

Counting is a simple but essential validation step.

### Validate step

The original dataset should return **200**.

### Must see

`200`

### What you achieved

You confirmed source record volume.

---

## Step 26 — Distinct values from `df_clients_master_data`

### Action to run

```python
df_clients_master_data.select("economic_social_status").distinct().show()
```

### Expected outcome

The unique values of the status column are displayed.

### Why it matters

Distinct checks are basic profiling operations.

### Validate step

Confirm there are 3 values.

### Must see

`Low`, `Middle`, `High`

### What you achieved

You identified the unique business categories.

---

## Step 27 — Describe statistics from `df_clients_master_data`

### Action to run

```python
df_clients_master_data.select("age", "income_eur_year").describe().show()
```

### Expected outcome

Count, mean, stddev, min and max are displayed.

### Why it matters

Descriptive statistics provide a quick quantitative profile of numeric data.

### Validate step

Check that:

* `age` min is around 19
* `income_eur_year` min is 9000
* `income_eur_year` max is 292363

### Must see

A statistics table.

### What you achieved

You profiled the main numeric fields.

---

# RDD section of LAB 4

---

## Step 28 — Parallelize from `df_clients_master_data`

We will convert selected data into Python tuples and parallelize them.

### Action to run

```python
sample_rows = df_clients_master_data.select(
    "economic_social_status",
    "income_eur_year"
).collect()

sample_tuples = [(row["economic_social_status"], row["income_eur_year"]) for row in sample_rows]

rdd_clients = spark.sparkContext.parallelize(sample_tuples)
```

### Expected outcome

An RDD is created.

### Why it matters

`parallelize` is one of the simplest ways to create an RDD from Python data.

### Validate step

```python
type(rdd_clients)
rdd_clients.getNumPartitions()
```

### Must see

An RDD object and partition information.

### What you achieved

You created a distributed RDD from customer data.

---

## Step 29 — `take` from `df_clients_master_data` RDD

### Action to run

```python
rdd_clients.take(5)
```

### Expected outcome

The first 5 RDD elements are returned.

### Why it matters

`take` is the quickest way to inspect RDD content.

### Validate step

Confirm the output contains tuples like:

```python
[('Middle', 67179), ('Middle', 62299), ...]
```

### Must see

A list of tuples.

### What you achieved

You previewed RDD data safely.

---

## Step 30 — `map` with lambda from `df_clients_master_data`

### Action to run

```python
rdd_income_thousands = rdd_clients.map(lambda x: (x[0], round(x[1] / 1000, 2)))
rdd_income_thousands.take(5)
```

### Expected outcome

Income is transformed into thousands of euros.

### Why it matters

`map` applies a transformation to every record.

### Lambda explanation

* `x[0]` → `economic_social_status`
* `x[1]` → `income_eur_year`

### Validate step

Check that incomes are divided by 1000.

### Must see

Tuples like:

```python
[('Middle', 67.18), ('Middle', 62.3), ...]
```

### What you achieved

You transformed every RDD record with `map`.

---

## Step 31 — `filter` with lambda from `df_clients_master_data`

### Action to run

```python
rdd_high_income = rdd_clients.filter(lambda x: x[1] >= 80000)
rdd_high_income.take(10)
```

### Expected outcome

Only tuples with income at least 80,000 remain.

### Why it matters

`filter` keeps only the elements that satisfy a condition.

### Validate step

```python
rdd_high_income.count()
```

### Must see

Only high-income tuples.

### What you achieved

You applied conditional selection using RDDs.

---

## Step 32 — Flip key/value with `lambda x: (x[1], x[0])`

### Action to run

```python
rdd_flipped = rdd_clients.map(lambda x: (x[1], x[0]))
rdd_flipped.take(5)
```

### Expected outcome

The tuple order changes from:

* `(economic_social_status, income_eur_year)`
  to
* `(income_eur_year, economic_social_status)`

### Why it matters

Key/value flipping is useful when you need to regroup or sort by a different key.

### Validate step

Confirm the first element in each tuple is now income.

### Must see

Tuples like:

```python
[(67179, 'Middle'), (62299, 'Middle'), ...]
```

### What you achieved

You changed the key structure of the RDD.

---

## Step 33 — `groupByKey` from `df_clients_master_data`

### Action to run

```python
rdd_grouped = rdd_clients.groupByKey()
```

### Expected outcome

The RDD is grouped by `economic_social_status`.

### Why it matters

`groupByKey` collects all values for each key.

### Validate step

```python
rdd_grouped.mapValues(lambda v: list(v)[:5]).collect()
```

### Must see

Each status mapped to a group of incomes.

### What you achieved

You grouped incomes by economic status.

---

## Step 34 — Convert grouped values to list

### Action to run

```python
rdd_grouped_list = rdd_grouped.mapValues(list)
rdd_grouped_list.collect()
```

### Expected outcome

The iterator of grouped values becomes a real Python list per key.

### Why it matters

Lists make grouped values easier to inspect and reuse.

### Validate step

Each key should have a list of incomes.

### Must see

A structure similar to:

```python
[
  ('Middle', [67179, 62299, ...]),
  ('Low', [ ... ]),
  ('High', [ ... ])
]
```

### What you achieved

You transformed grouped iterators into usable lists.

---

## Step 35 — Calculate average from grouped values

### Action to run

```python
rdd_avg_income = rdd_grouped_list.mapValues(lambda incomes: sum(incomes) / len(incomes))
rdd_avg_income.collect()
```

### Expected outcome

Average income is calculated per `economic_social_status`.

### Why it matters

This shows how to perform custom grouped analytics with RDDs.

### Validate step

You should see averages close to:

* `Low` ≈ 19859.26
* `Middle` ≈ 48847.27
* `High` ≈ 131775.89

### Must see

A list of averages by status.

### What you achieved

You completed the full RDD learning path:

* parallelize
* take
* map
* filter
* flip key/value
* groupByKey
* list aggregation
* average calculation

---

# Full notebook script version

If you want the students to copy everything in one sequence, use this consolidated version:

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import when, col, count, avg, min, max
from pyspark.sql.types import StructType, StructField, StringType, IntegerType

# 1. Spark Session
spark = (
    SparkSession.builder
    .appName("LAB_4_ManTradeCoin_Spark_Fundamentals")
    .master("spark://spark-master:7077")
    .getOrCreate()
)

# 2. Read CSV
file_path = "data/data_source/customers/clients_master_data.csv"
df_clients_master_data = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv(file_path)
)

# 3. Show data
df_clients_master_data.show(10, truncate=False)

# 4. Print schema
df_clients_master_data.printSchema()

# 5. List columns
print(df_clients_master_data.columns)

# 6. Create economic band sample data
dataEconomic = [
    ("Low", 9000, 24999),
    ("Middle", 25000, 79999),
    ("High", 80000, 292363)
]

# 7. Define schema
schema = StructType([
    StructField("economic_social_status", StringType(), True),
    StructField("income_min", IntegerType(), True),
    StructField("income_max", IntegerType(), True)
])

# 8. Create DataFrame
dfdataEconomic = spark.createDataFrame(dataEconomic, schema=schema)
dfdataEconomic.show()

# 9. Select columns
df_clients_master_data.select(
    "client_id", "country", "economic_social_status", "income_eur_year"
).show(10, truncate=False)

# 10. Filter rows
df_clients_master_data.filter(
    (col("country") == "Spain") & (col("income_eur_year") >= 80000)
).show(10, truncate=False)

# 11. Add column
df_clients_master_data = df_clients_master_data.withColumn(
    "income_level",
    when(col("income_eur_year") >= 80000, "High Income")
    .when(col("income_eur_year") >= 25000, "Middle Income")
    .otherwise("Low Income")
)

# 12. Rename column
df_clients_master_data = df_clients_master_data.withColumnRenamed(
    "preferred_food", "food_preference"
)

# 13. Drop column
df_clients_master_data = df_clients_master_data.drop("food_preference")

# 14. Add duplicates
df_duplicates = df_clients_master_data.limit(5)
df_clients_with_duplicates = df_clients_master_data.union(df_duplicates)

# 15. Remove duplicates
df_clients_no_duplicates = df_clients_with_duplicates.dropDuplicates()

# 16. Group by aggregation
df_clients_master_data.groupBy("economic_social_status").agg(
    count("*").alias("total_clients"),
    avg("income_eur_year").alias("avg_income"),
    min("income_eur_year").alias("min_income"),
    max("income_eur_year").alias("max_income")
).show()

# 17. Aggregations
df_clients_master_data.agg(
    count("*").alias("total_rows"),
    avg("income_eur_year").alias("avg_income_all"),
    min("income_eur_year").alias("min_income_all"),
    max("income_eur_year").alias("max_income_all")
).show()

# 18. Sort data
df_clients_master_data.orderBy(col("income_eur_year").desc()).show(10, truncate=False)

# 19. Join DataFrames
df_join_inner = df_clients_master_data.join(
    dfdataEconomic,
    on="economic_social_status",
    how="inner"
)
df_join_inner.show(10, truncate=False)

# 20. Join types
df_inner = df_clients_master_data.join(dfdataEconomic, on="economic_social_status", how="inner")
df_left = df_clients_master_data.join(dfdataEconomic, on="economic_social_status", how="left")
df_right = df_clients_master_data.join(dfdataEconomic, on="economic_social_status", how="right")
df_outer = df_clients_master_data.join(dfdataEconomic, on="economic_social_status", how="outer")

# 21. Register temp views
df_clients_master_data.createOrReplaceTempView("vw_clients_master_data")
dfdataEconomic.createOrReplaceTempView("vw_data_economic")

# 22. Run SQL
spark.sql("""
    SELECT
        country,
        economic_social_status,
        COUNT(*) AS total_clients,
        ROUND(AVG(income_eur_year), 2) AS avg_income
    FROM vw_clients_master_data
    GROUP BY country, economic_social_status
    ORDER BY country, economic_social_status
""").show(50, truncate=False)

# 23. Cache data
df_clients_master_data.cache()
df_clients_master_data.count()
print(df_clients_master_data.is_cached)

# 24. Write parquet
output_path = "data/lab_4/clients_master_data_parquet"
df_clients_master_data.write.mode("overwrite").parquet(output_path)

# 25. Count rows
print(df_clients_master_data.count())

# 26. Distinct values
df_clients_master_data.select("economic_social_status").distinct().show()

# 27. Describe statistics
df_clients_master_data.select("age", "income_eur_year").describe().show()

# 28. parallelize
sample_rows = df_clients_master_data.select(
    "economic_social_status", "income_eur_year"
).collect()
sample_tuples = [(row["economic_social_status"], row["income_eur_year"]) for row in sample_rows]
rdd_clients = spark.sparkContext.parallelize(sample_tuples)

# 29. take
print(rdd_clients.take(5))

# 30. map with lambda
rdd_income_thousands = rdd_clients.map(lambda x: (x[0], round(x[1] / 1000, 2)))
print(rdd_income_thousands.take(5))

# 31. filter with lambda
rdd_high_income = rdd_clients.filter(lambda x: x[1] >= 80000)
print(rdd_high_income.take(10))

# 32. flip key/value
rdd_flipped = rdd_clients.map(lambda x: (x[1], x[0]))
print(rdd_flipped.take(5))

# 33. groupByKey
rdd_grouped = rdd_clients.groupByKey()

# 34. Convert grouped values to list
rdd_grouped_list = rdd_grouped.mapValues(list)
print(rdd_grouped_list.collect())

# 35. Calculate average
rdd_avg_income = rdd_grouped_list.mapValues(lambda incomes: sum(incomes) / len(incomes))
print(rdd_avg_income.collect())
```

---

# Final validation checklist for LAB 4

At the end of the lab, validate all of the following:

```python
print("Spark master:", spark.sparkContext.master)
print("Rows:", df_clients_master_data.count())
print("Cached:", df_clients_master_data.is_cached)
print("Parquet rows:", spark.read.parquet("data/lab_4/clients_master_data_parquet").count())
print("Distinct statuses:")
df_clients_master_data.select("economic_social_status").distinct().show()
print("RDD sample:", rdd_clients.take(3))
print("RDD averages:", rdd_avg_income.collect())
```

## Must see

* Spark connected to `spark://spark-master:7077`
* row count = `200`
* cache = `True`
* parquet rows = `200`
* distinct statuses = `Low`, `Middle`, `High`
* RDD output with grouped averages

## What you achieved

You completed the full Spark Fundamentals lab and built the exact technical base required for Medallion ingestion in the next lab.

---

# Closing message

Excellent work. In **LAB 4** you moved from environment provisioning into real Spark engineering. You loaded structured data, explored schema, performed DataFrame transformations, built a reference lookup DataFrame, joined datasets, used SQL, cached data, wrote Parquet, and completed the mandatory RDD learning sequence.

This means you are now ready to stop working with isolated transformations and start building the first real Data Lake layers.

# Next session

**LAB 5 — ManTradeCoin: Medallion Design + Batch Bronze + Historic + Catalog + Schema**

In LAB 5, the outputs from this lab become the base for:

* raw ingestion into Bronze
* ingestion metadata
* schema preservation
* historic storage strategy
* first catalog-ready data organization