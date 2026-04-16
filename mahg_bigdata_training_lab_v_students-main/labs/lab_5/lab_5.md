MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 5 — ManTradeCoin: Medallion Architecture + Bronze Batch

---

# 2. Lab objective

In this lab, you will build the **Bronze layer** of the ManTradeCoin platform using:

* **Visual Studio Code**
* **Docker Compose**
* the **LAB 3 environment**
* **Spark + Jupyter** running inside Docker

The focus of this lab is to build a **raw landing layer** using the **Medallion Architecture**, with one very important design rule:

**Bronze will not enforce business schema types.**

That means:

* Bronze will ingest source files with minimal interpretation
* Bronze will preserve raw structure as closely as possible
* Bronze will add ingestion metadata
* Bronze will store the results in **Parquet**
* real type enforcement, normalization, cleansing, and key standardization will be done later in **Silver**

By the end of this lab, you should be able to:

* explain Bronze, Silver, and Gold in a practical way
* ingest customers, coins, and trades into Bronze
* preserve one dataset per coin in Bronze
* read trades without schema enforcement and assign only column names
* add ingestion metadata for lineage
* register Bronze datasets in the Spark SQL catalog
* validate Bronze with DataFrame and SQL queries
* understand why schema enforcement belongs in Silver for this lab design

## Data Privacy and PII Handling in Bronze

Customer datasets may contain Personally Identifiable Information (PII) such as:

- name
- surname
- email

Other attributes may also be sensitive or allow indirect identification:

- age
- country
- marital_status
- income_eur_year
- economic_social_status

The Bronze layer never modifies raw data.

Its responsibility is to:
- store raw data exactly as received
- capture lineage metadata
- classify sensitive information
- prepare downstream governance

Bronze classifies PII fields but does NOT anonymize them.
Anonymization is performed later in Silver.

---

## PII Classification Strategy

| Column | Classification | Action |
|------|------|------|
| client_id | Link Key | retained |
| name | Direct PII | protected in Silver |
| surname | Direct PII | protected in Silver |
| email | Direct PII | protected in Silver |
| country | Quasi Identifier | retained |
| gender | Quasi Identifier | retained |
| age | Quasi Identifier | generalized in Silver |
| marital_status | Quasi Identifier | retained |
| has_children | Quasi Identifier | retained |
| economic_social_status | Sensitive Attribute | retained |
| income_eur_year | Sensitive Attribute | generalized in Silver |
| preferred_food | Non Sensitive | retained |

---

## Bronze Metadata Enrichment

During ingestion we add metadata columns:

| Column | Description |
|------|------|
| record_source | dataset origin |
| ingestion_timestamp | ingestion time |
| source_file | file path |
| contains_pii | dataset contains PII |
| pii_columns | direct identifiers |
| sensitive_columns | quasi identifiers |

---

# 3. Prerequisites

Before starting, make sure you already have:

* the **LAB 3 environment** working
* **Docker** installed and running
* **Visual Studio Code** installed
* access to the ManTradeCoin lab repository
* the source data copied into the expected folders
* **Spark master**, **Spark workers**, and **Jupyter** running in Docker

You are also expected to know the basics of:

* opening a project in Visual Studio Code
* using the integrated terminal
* starting Docker Compose
* opening Jupyter in the browser
* running notebook cells
* basic Spark DataFrame operations

---

# 4. Repository / folder structure

Use a structure similar to this:

```text
mahg_bigdata_training_lab/
├─ docker-compose.yml
├─ data/
│  ├─ data_source/
│  │  ├─ customers/
│  │  │  └─ clients_master_data.csv
│  │  ├─ coins_source_data_sets/
│  │  │  ├─ BTC.csv
│  │  │  ├─ ETH.csv
│  │  │  ├─ ADA.csv
│  │  │  └─ ...
│  │  └─ trades/
│  │     ├─ trades_01.csv
│  │     ├─ trades_02.csv
│  │     └─ ...
│  └─ data_lake/
│     ├─ bronze/
│     │  ├─ coins/
│     │  ├─ customers/
│     │  └─ transactions/
│     ├─ silver/
│     └─ gold/
├─ notebooks/
│  └─ LAB_5_ManTradeCoin_Medallion.ipynb
├─ spark_jobs/
│  ├─ lab_5_bronze_batch.py
│  └─ lab_5_bronze_catalog.py
└─ docs/
   └─ LAB
      └─ LAB_5.md
```

## Why folder organization matters

A Big Data platform becomes easier to understand and maintain when each area has a clear responsibility:

* `data_source/` holds the original files
* `data_lake/bronze/` holds raw ingested parquet data
* `data_lake/silver/` will later hold standardized and typed data
* `data_lake/gold/` will later hold analytics-ready data
* `notebooks/` are for interactive work
* `spark_jobs/` are reusable scripts
* `docs/` contains the written guide

In this lab, some folders under `data_lake/` may be created automatically the first time Spark writes output. That is expected.

---

# 5. Step-by-step implementation

---

## STEP 1 — Open the project in Visual Studio Code

Open the project in **Visual Studio Code**.

### What to do

1. Open **Visual Studio Code**
2. Go to **File > Open Folder**
3. Select the root folder of your project, for example:

```text
mahg_bigdata_training_lab/
```

### Where `docker-compose.yml` is located

It should be located in the root of the project:

```text
mahg_bigdata_training_lab/docker-compose.yml
```

### Where the `data` folder should exist

It should also be located in the root of the project:

```text
mahg_bigdata_training_lab/data/
```

### How the shared mounted folder is used by Spark and Jupyter

The local `data/` folder is mounted into the Jupyter container, usually under:

```text
/home/jovyan/work/data/
```

That means:

* Jupyter can read and write there
* Spark code executed from notebooks can use the same paths
* Bronze outputs written by Spark become visible inside the notebook and also in your local project folder

### Why this step exists

You need the correct root folder open so that:

* Docker Compose runs from the correct location
* notebooks, data, and scripts stay aligned
* mounted paths work correctly

### What problem it solves

It prevents path confusion and avoids starting the lab from the wrong folder.

### What you should observe

In the VS Code Explorer you should see at least:

* `docker-compose.yml`
* `data/`
* `notebooks/`
* `spark_jobs/`
* `docs/`

### How to validate success

Confirm that these paths exist:

```text
data/data_source/customers/clients_master_data.csv
data/data_source/coins_source_data_sets/
data/data_source/trades/
```

### Common mistakes

* opening only the `data/` folder
* opening the wrong parent folder
* not checking where `docker-compose.yml` is

---

## STEP 2 — Start the platform using VS Code terminal

Open the integrated terminal in VS Code and run:

```bash
docker compose up --build
```

### What this command does

* `docker compose up` starts the services defined in `docker-compose.yml`
* `--build` rebuilds images if needed before starting the containers

### Which services should come up

From LAB 3, you should expect at least:

* `spark-master`
* `spark-worker-1`
* `spark-worker-2`
* `jupyter`
* `spark-history`
* `webapp`

### Why this step exists

You need the platform running before you can use Jupyter and Spark.

### What problem it solves

Without the environment running:

* Spark cannot process data
* Jupyter cannot connect to Spark
* mounted folders are not available inside the container

### What you should observe

You should see logs showing containers starting.

### How to validate the containers are running

In another terminal, run:

```bash
docker ps
```

You should see the lab containers running.

### How to stop the environment when needed

To stop it:

1. press `Ctrl + C` in the terminal running Docker Compose
2. if needed, run:

```bash
docker compose down
```

### Common mistakes

* running the command outside the project folder
* Docker not running
* port conflicts
* expecting Kafka in this lab, when Kafka is not part of LAB 5

---

## STEP 3 — Validate the platform

Before writing Spark code, verify the environment.

### Verify Spark master

Open the Spark Master UI using the URL exposed by your LAB 3 platform.

You should see:

* Spark master active
* worker nodes connected

### Verify Spark workers

In the Spark Master UI, confirm:

* `spark-worker-1`
* `spark-worker-2`

### Verify Jupyter access

Open the Jupyter interface in the browser.

You should be able to navigate to:

```text
/home/jovyan/work
```

### Verify mounted shared folders

Run this in a notebook cell:

```python
import os

print(os.listdir("/home/jovyan/work"))
print(os.listdir("/home/jovyan/work/data"))
print(os.listdir("/home/jovyan/work/data/data_source"))
```

### Verify source data visibility from the notebook environment

Run:

```python
print(os.listdir("/home/jovyan/work/data/data_source/customers"))
print(os.listdir("/home/jovyan/work/data/data_source/coins_source_data_sets"))
print(os.listdir("/home/jovyan/work/data/data_source/trades"))
```

### Why this step exists

This confirms that:

* the cluster is working
* Jupyter works
* the mounted folders are visible
* the source files are reachable from the notebook

### What problem it solves

It avoids wasting time debugging Spark logic when the real issue is a missing mount or bad path.

### What you should observe

You should see the real files and folders listed.

### How to validate success

Run:

```python
print(os.path.exists("/home/jovyan/work/data/data_source/customers/clients_master_data.csv"))
```

Expected output:

```python
True
```

### Common mistakes

* using host paths inside the container
* assuming the file exists without checking
* forgetting that container paths differ from local Windows paths

---

## STEP 4 — The LAB 5 folder structure, folders will be created automatically once first command executed

Use the following logical structure:

```text
mahg_bigdata_training_lab/
├─ data/
│  ├─ data_source/
│  │  ├─ customers/
│  │  ├─ coins_source_data_sets/
│  │  └─ trades/
│  └─ data_lake/
│     ├─ bronze/
│     │  ├─ coins/
│     │  ├─ customers/
│     │  └─ transactions/
│     ├─ silver/
│     └─ gold/
├─ notebooks/
│  └─ LAB_5_ManTradeCoin_Medallion.ipynb
├─ spark_jobs/
│  ├─ lab_5_bronze_batch.py
│  └─ lab_5_bronze_catalog.py
└─ docs/
   └─ LAB
      └─ LAB_5.md
```

### Important note

The folders below may appear automatically after the first successful Spark write:

```text
data/data_lake/bronze/
data/data_lake/silver/
data/data_lake/gold/
```

That is normal.

### Why folder organization matters

It clearly separates:

* raw source files
* Bronze outputs
* future Silver outputs
* future Gold outputs
* notebooks
* reusable Spark jobs
* documentation

### Why this step exists

Students need to understand where files come from and where Spark writes outputs.

### What problem it solves

It avoids mixing raw files with processed outputs.

### What you should observe

At minimum, `data_source/` should already exist, and `data_lake/bronze/` should appear after the first write.

### How to validate success

After the first Bronze write, run:

```python
import os

print(os.path.exists("/home/jovyan/work/data/data_lake/bronze"))
print(os.path.exists("/home/jovyan/work/data/data_lake/bronze/customers"))
print(os.path.exists("/home/jovyan/work/data/data_lake/bronze/transactions"))
```

### Common mistakes

* writing Bronze outputs into `data_source/`
* using inconsistent folder names
* mixing notebook scratch files with data lake outputs

---

## STEP 5 — The Medallion Naming Convention Design

The **Medallion Architecture** organizes data into layers according to quality and purpose.

## Bronze

Bronze is the **raw ingestion layer**.

For this lab, Bronze will store raw parquet versions of:

* customers
* transactions
* coins, with one parquet dataset per coin

### Bronze rules

Bronze preserves raw customer data, including PII, but must tag or document sensitive fields for downstream protection in Silver.

* keep data as close to the source as possible
* preserve original structure
* do not enforce business schema types
* add technical metadata:

  * `ingestion_timestamp`
  * `source_file`

### Expected Bronze layout

```text
data_lake/
  bronze/
    coins/
      AAVE/
      BTC/
      ETH/
      ADA/
      ...
    customers/
    transactions/
```

### Why Bronze stays close to raw data

Bronze is designed to preserve the raw arrival pattern of the data. That is important because:

* it preserves lineage
* it keeps the original source structure visible
* it makes reprocessing easier
* it avoids early transformation mistakes

### Why we are not enforcing schema in Bronze

In this lab design, Bronze is not the place for:

* type casting
* business validation
* normalization
* cleansing
* business join correction

Those responsibilities belong to Silver.

Bronze should focus on:

* reading the files
* preserving their structure
* storing them in a better format
* attaching ingestion metadata

### Why coins remain separated in Bronze

There is one source CSV per coin. Bronze should preserve that structure because:

* it matches the source delivery pattern
* it improves traceability
* it makes debugging easier
* it supports reprocessing one coin at a time if needed

### Why transactions still need column naming

Trades do **not** have headers.

So even though we are not enforcing schema in Bronze, Spark still needs to know what each position represents. For that reason, we will:

* read the trade files without type schema enforcement
* assign **column names only**

That is not business schema enforcement. It is only structural labeling so the dataset is usable.

## Silver

Silver is the **standardized and cleaned layer**.

Later, Silver will contain:

* `tbl_coin`
* `tbl_customer`
* `tbl_transaction`

### Silver responsibilities

* enforce schema
* normalize data types
* remove duplicates if needed
* clean invalid records
* normalize customer IDs for joins

## Gold

Gold is the **analytics-ready layer**.

Later, Gold will contain curated structures such as:

* fact tables
* dimension tables
* KPI-ready datasets
* reporting-ready models

## Bronze vs Silver vs Gold

* **Bronze** = raw and traceable
* **Silver** = standardized and integrated
* **Gold** = curated and analytics-ready

### Why this step exists

You need to understand what belongs in Bronze and what belongs in Silver.

### What problem it solves

It prevents you from over-transforming Bronze and mixing responsibilities between layers.

### What you should observe

You should now understand that:

* Bronze stores raw structure
* Silver performs schema enforcement
* Gold supports analytics

### How to validate success

You should be able to explain:

* why Bronze does not enforce business schema types
* why one coin remains separate in Bronze
* why trade files need column names even without schema enforcement

### Common mistakes

* trying to cast data types in Bronze
* unifying all coins in Bronze
* fixing business key issues in Bronze

---

## STEP 6 — Define Bronze schema strategy

In this lab, **Bronze does not use schema enforcement**.

That means:

* customers are read without explicit schema
* coins are read without explicit schema
* trades are read without explicit schema
* trades receive **column names only** because the source files do not contain headers

We still import some common Spark types because they are part of the broader learning journey, but we do **not** use them to enforce Bronze business typing.
Bronze preserves raw customer data, including PII, but must tag or document sensitive fields for downstream protection in Silver.

## Why Bronze is not enforcing schema

Because Bronze is intended to be a raw landing layer.

If you cast too early in Bronze, you risk:

* introducing conversion errors
* losing raw details
* mixing Bronze and Silver responsibilities
* making raw data recovery harder

## Why Silver will do the data type change

Silver is where we will:

* enforce data types
* cast numeric and date columns
* clean malformed values
* normalize business keys
* standardize datasets for downstream use

## Why trades still require structural control

Trades have:

* no header row
* semicolon separator

If you do nothing, Spark will create generic columns like `_c0`, `_c1`, `_c2`, and so on.

So for trades we will do only this:

* read without schema enforcement
* assign proper column names

That is structural labeling, not business schema enforcement.

## Example structural logic for trades

```python
df_trades = (
    spark.read
    .option("header", False)
    .option("sep", ";")
    .option("inferSchema", False)
    .csv(trades_path)
    .toDF(
        "trade_timestamp",
        "client_id",
        "transaction_type",
        "quantity",
        "price",
        "coin_pair"
    )
)
```

### Why `sep=';'` matters

If you forget the separator, Spark may read the full row incorrectly.

### Why schema control still matters conceptually

Even though we are not enforcing business types in Bronze, we still need structural discipline:

* correct file options
* correct header handling
* correct column naming for trades
* consistent metadata columns

### Why this step exists

Students need to understand the difference between:

* schema enforcement
* structural labeling

### What problem it solves

It keeps Bronze simple while still making the datasets usable.

### What you should observe

Later, Bronze DataFrames will have readable column names and raw-friendly content.

### How to validate success

Use:

```python
df.show()
df.printSchema()
```

### Common mistakes

* thinking that naming trade columns is the same as schema enforcement
* using `inferSchema=True` and accidentally moving type logic into Bronze
* forgetting `sep=';'` for trades

---

## STEP 7 — Create the Spark session

Create the Spark session inside your notebook or script.

### Executable PySpark code

```python
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("LAB_5_ManTradeCoin_Medallion_Bronze")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.driver.memory", "2g")
    .config("spark.executor.memory", "2g")
    .getOrCreate()
)

print("Spark version:", spark.version)
print("Spark master:", spark.sparkContext.master)
print("Spark app name:", spark.sparkContext.appName)
```

### Why this step exists

SparkSession is the entry point to Spark.

### What problem it solves

It connects your notebook or script to the Spark cluster from LAB 3.

### What you should observe

You should see:

* Spark version
* Spark master URL
* application name

### How to validate success

The master should look like:

```text
spark://spark-master:7077
```

### Common mistakes

* using the wrong master URL
* trying to create the session before the cluster is ready
* accidentally running a local Spark session instead of the Docker cluster

---

## STEP 8 — Implement Bronze batch load

This is the main implementation of the lab.

You will:

* read customers without schema enforcement
* read each coin CSV separately without schema enforcement
* read all trade files without schema enforcement
* assign trade column names only
* add metadata columns
* write parquet outputs to Bronze

## Full script in `spark_jobs/lab_5_bronze_batch.py`

### Spark session

```python
import os
import glob

from pyspark.sql import SparkSession, Row
from pyspark.sql.functions import current_timestamp, input_file_name, lit

# --------------------------------------------------
# Spark session
# --------------------------------------------------
spark = (
    SparkSession.builder
    .appName("LAB_5_ManTradeCoin_Bronze_Batch")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.driver.memory", "2g")
    .config("spark.executor.memory", "2g")
    .getOrCreate()
)
```

### Paths
```python
# --------------------------------------------------
# Paths
# --------------------------------------------------
customers_path = "/home/jovyan/work/data/data_source/customers/clients_master_data.csv"
coins_path = "/home/jovyan/work/data/data_source/coins_source_data_sets/"
trades_path = "/home/jovyan/work/data/data_source/trades/"

bronze_base_path = "/home/jovyan/work/data/data_lake/bronze/"
bronze_customers_path = f"{bronze_base_path}customers/"
bronze_transactions_path = f"{bronze_base_path}transactions/"
bronze_coins_path = f"{bronze_base_path}coins/"
```

### PII and Sensitivy Columns

```python
PII_COLUMNS = ["name", "surname", "email"]
SENSITIVE_COLUMNS = [
    "country",
    "gender",
    "age",
    "marital_status",
    "has_children",
    "economic_social_status",
    "income_eur_year",
    "preferred_food"
]
```
### 1. Read customers WITHOUT schema enforcement

```python
# --------------------------------------------------
# 1. Read customers WITHOUT schema enforcement
# --------------------------------------------------
df_customers = (
    spark.read
    .option("header", True)
    .option("inferSchema", False)
    .csv(customers_path)
    .withColumn("record_source", lit("customers_csv"))
    .withColumn("ingestion_timestamp", current_timestamp())
    .withColumn("source_file", input_file_name())
    .withColumn("contains_pii", lit(True))
    .withColumn("pii_columns", lit(",".join(PII_COLUMNS)))
    .withColumn("sensitive_columns", lit(",".join(SENSITIVE_COLUMNS)))
)
```

### Preview and write customers to Bronze

```python
print("Customers preview")
df_customers.show(5, truncate=False)
df_customers.printSchema()
print("Customers count:", df_customers.count())

(
    df_customers.write
    .mode("overwrite")
    .parquet(bronze_customers_path)
)

print(f"Customers written to: {bronze_customers_path}")

```

### 2. Read trades WITHOUT schema enforcement 
#### Only assign column names because source has no header

```python

# --------------------------------------------------
# 2. Read trades WITHOUT schema enforcement
# Only assign column names because source has no header
# --------------------------------------------------
df_trades = (
    spark.read
    .option("header", False)
    .option("sep", ";")
    .option("inferSchema", False)
    .csv(trades_path)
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
```

### Preview and write trades to Bronze

```python
print("Trades preview")
df_trades.show(5, truncate=False)
df_trades.printSchema()
print("Trades count:", df_trades.count())

(
    df_trades.write
    .mode("overwrite")
    .parquet(bronze_transactions_path)
)

print(f"Transactions written to: {bronze_transactions_path}")

```

### 3. Read each coin CSV separately WITHOUT schema enforcement

```python

# --------------------------------------------------
# 3. Read each coin CSV separately WITHOUT schema enforcement
# --------------------------------------------------
coin_files = glob.glob(f"{coins_path}*.csv")

for coin_file in coin_files:
    coin_name = os.path.splitext(os.path.basename(coin_file))[0].upper()

    df_coin = (
        spark.read
        .option("header", True)
        .option("inferSchema", False)
        .csv(coin_file)
        .withColumn("record_source", lit("coin_csv"))
        .withColumn("bronze_dataset", lit(coin_name))
        .withColumn("ingestion_timestamp", current_timestamp())
        .withColumn("source_file", input_file_name())
    )

    coin_output_path = f"{bronze_coins_path}{coin_name}/"

    print(f"Processing coin dataset: {coin_name}")
    df_coin.show(5, truncate=False)
    df_coin.printSchema()
    print(f"{coin_name} count:", df_coin.count())

    (
        df_coin.write
        .mode("overwrite")
        .parquet(coin_output_path)
    )

    print(f"Coin dataset written to: {coin_output_path}")

print("Bronze batch load completed successfully.")
```

### 4. Add an optional Bronze data dictionary / classification table

```python
from pyspark.sql import Row

pii_inventory_rows = [
    Row(column_name="client_id", classification="LINK_KEY", action_in_silver="retain_normalized"),
    Row(column_name="name", classification="DIRECT_PII", action_in_silver="move_to_restricted_table"),
    Row(column_name="surname", classification="DIRECT_PII", action_in_silver="move_to_restricted_table"),
    Row(column_name="email", classification="DIRECT_PII", action_in_silver="move_to_restricted_table"),
    Row(column_name="country", classification="QUASI_IDENTIFIER", action_in_silver="retain_or_generalize"),
    Row(column_name="gender", classification="QUASI_IDENTIFIER", action_in_silver="retain"),
    Row(column_name="age", classification="QUASI_IDENTIFIER", action_in_silver="generalize_to_age_band"),
    Row(column_name="marital_status", classification="QUASI_IDENTIFIER", action_in_silver="retain"),
    Row(column_name="has_children", classification="QUASI_IDENTIFIER", action_in_silver="retain"),
    Row(column_name="economic_social_status", classification="SENSITIVE_ATTRIBUTE", action_in_silver="retain_or_generalize"),
    Row(column_name="income_eur_year", classification="SENSITIVE_ATTRIBUTE", action_in_silver="generalize_to_income_band"),
    Row(column_name="preferred_food", classification="SENSITIVE_ATTRIBUTE", action_in_silver="retain")
]

df_customer_pii_inventory = spark.createDataFrame(pii_inventory_rows)

(
    df_customer_pii_inventory.write
    .mode("overwrite")
    .parquet("/home/jovyan/work/data/data_lake/bronze/metadata/customer_pii_inventory/")
)

```

### Why this step exists

This step builds the Bronze layer in Parquet.

### What problem it solves

It converts the source files into a better storage format while preserving raw structure and avoiding business type enforcement.

### Why Parquet is used

Parquet is used because it is:

* columnar
* compressed
* efficient for Spark
* well suited for data lake processing
* better than CSV for downstream reads

### Why one-coin-per-dataset is useful in Bronze

It supports:

* raw lineage
* source traceability
* easier debugging
* easier partial reload by coin

### What you should observe

After the code runs, you should have folders like:

```text
/home/jovyan/work/data/data_lake/bronze/customers/
/home/jovyan/work/data/data_lake/bronze/transactions/
/home/jovyan/work/data/data_lake/bronze/coins/BTC/
/home/jovyan/work/data/data_lake/bronze/coins/ETH/
```

### How to validate success

Run:

```python
import os

print(os.listdir("/home/jovyan/work/data/data_lake/bronze"))
print(os.listdir("/home/jovyan/work/data/data_lake/bronze/coins"))
```

### Common mistakes

* forgetting `header=True` for customers and coins
* forgetting `header=False` for trades
* forgetting `sep=';'` for trades
* using `inferSchema=True`
* trying to unify all coins in Bronze

---

## STEP 9 — Bronze catalog

Now register Bronze datasets in the Spark SQL catalog.

In this context, the catalog gives logical SQL names to the datasets so they are easier to explore.

This step creates the following catalog objects:

* Bronze database creation
* tables inside database `bronze`:

  * `customers`
  * `transactions`
  * `coin_btc`
  * `coin_eth`

We will do both:

* temporary views for quick notebook exploration
* Spark SQL tables in the `bronze` database for structured access

## Full script in `spark_jobs/lab_5_bronze_catalog.py`

```python
import os

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("LAB_5_ManTradeCoin_Bronze_Catalog")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)

bronze_customers_path = "/home/jovyan/work/data/data_lake/bronze/customers/"
bronze_customers_pii_path = "/home/jovyan/work/data/data_lake/bronze/metadata/customer_pii_inventory/"
bronze_transactions_path = "/home/jovyan/work/data/data_lake/bronze/transactions/"
bronze_coins_base_path = "/home/jovyan/work/data/data_lake/bronze/coins/"

```

### Create Bronze database

```python

# --------------------------------------------------
# Create Bronze database
# --------------------------------------------------
spark.sql("CREATE DATABASE IF NOT EXISTS bronze")
spark.sql("SHOW DATABASES").show(truncate=False)

```

### Create Bronze tables

```python
# --------------------------------------------------
# Load Bronze datasets
# --------------------------------------------------
df_bronze_customers = spark.read.parquet(bronze_customers_path)
df_bronze_transactions = spark.read.parquet(bronze_transactions_path)

```

### Temp views for interactive exploration

```python

# --------------------------------------------------
# Temp views for interactive exploration
# --------------------------------------------------
df_bronze_customers.createOrReplaceTempView("bronze_customers")
df_bronze_transactions.createOrReplaceTempView("bronze_transactions")

```

### Spark SQL table customer in the `bronze` database

```python
# --------------------------------------------------
# Database tables customers
# --------------------------------------------------
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS bronze.customers
    USING PARQUET
    LOCATION '{bronze_customers_path}'
""")

spark.sql(f"""
    CREATE TABLE IF NOT EXISTS bronze.customer_pii_inventory
    USING PARQUET
    LOCATION '{bronze_customers_pii_path}'
""")

```

### Spark SQL table transactions in the `bronze` database

```python
# --------------------------------------------------
# Database tables transactions
# --------------------------------------------------
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS bronze.transactions
    USING PARQUET
    LOCATION '{bronze_transactions_path}'
""")
```

### Spark SQL tables coins in the `bronze` database

```python
# --------------------------------------------------
# Database tables coins
# --------------------------------------------------
coin_dirs = [
    d for d in os.listdir(bronze_coins_base_path)
    if os.path.isdir(os.path.join(bronze_coins_base_path, d))
]

for coin_dir in coin_dirs:
    coin_path = os.path.join(bronze_coins_base_path, coin_dir)
    temp_view_name = f"bronze_coin_{coin_dir.lower()}"
    table_name = f"bronze.coin_{coin_dir.lower()}"

    df_coin = spark.read.parquet(coin_path)
    df_coin.createOrReplaceTempView(temp_view_name)

    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {table_name}
        USING PARQUET
        LOCATION '{coin_path}'
    """)

    print(f"Temp view created: {temp_view_name}")
    print(f"Catalog table created: {table_name}")

```

### Showing tables in the `bronze` database

```python

print("Tables inside bronze database:")
spark.sql("SHOW TABLES IN bronze").show(truncate=False)
```

### Sample queries in the `bronze` database

```python

print("Sample queries")
spark.sql("SELECT COUNT(*) AS total_customers FROM bronze.customers").show()
spark.sql("SELECT COUNT(*) AS total_transactions FROM bronze.transactions").show()
```

### What catalog means in this context

It means assigning SQL names to datasets so you can query them as tables instead of always using file paths.

### Why catalog objects help exploration and validation

They help because:

* SQL becomes easier to read
* validation becomes faster
* datasets become easier to discover
* the platform starts to look more like a real analytical environment

### Why this step exists

The data is already loaded, but catalog registration makes inspection much easier.

### What problem it solves

It avoids repeated manual file loading and makes SQL validation easier.

### What you should observe

You should be able to query:

* `bronze.customers`
* `bronze.transactions`
* `bronze.coin_btc`
* `bronze.coin_eth`

### How to validate success

Run:

```python
spark.sql("SHOW TABLES IN bronze").show(truncate=False)
```

### Common mistakes

* confusing temp views with persistent database tables
* forgetting to create the `bronze` database
* using the wrong location path for Bronze tables

---

## STEP 10 — Bronze schema inspection

Now inspect the Bronze schemas carefully.

Even though Bronze does not enforce business types, you still need to inspect its structure.

### Bronze database tables

First inspect the Bronze catalog:

```python
spark.sql("SHOW TABLES IN bronze").show(truncate=False)
```

Expected examples include:

* `customers`
* `transactions`
* `coin_btc`
* `coin_eth`

### Bronze customers schema

```python
df_bronze_customers = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/customers/")
df_bronze_customers.printSchema()
df_bronze_customers.describe().show()
df_bronze_customers.show(5, truncate=False)
```

You should see:

* customer business columns
* metadata columns such as:

  * `record_source`
  * `ingestion_timestamp`
  * `source_file`

### Bronze trades schema

```python
df_bronze_transactions = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/transactions/")
df_bronze_transactions.printSchema()
df_bronze_transactions.describe().show()
df_bronze_transactions.show(5, truncate=False)
```

You should verify:

* the trade column names were assigned correctly
* metadata columns exist
* the structure is readable

### Bronze coin schema

```python
df_bronze_btc = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/coins/BTC/")
df_bronze_btc.printSchema()
df_bronze_btc.describe().show()
df_bronze_btc.show(5, truncate=False)
```

You should verify:

* original coin columns are present
* `bronze_dataset` exists
* metadata columns exist

### Spark SQL sample queries

```python
spark.sql("SELECT * FROM bronze.customers LIMIT 5").show(truncate=False)
spark.sql("SELECT * FROM bronze.transactions LIMIT 5").show(truncate=False)
spark.sql("SELECT Symbol, MIN(Date), MAX(Date) FROM bronze.coin_btc GROUP BY Symbol").show()
```

### Why this step exists

Schema inspection confirms that Bronze preserved the structure correctly and that column names and metadata are present.

### What problem it solves

It helps detect:

* wrong file parsing
* missing metadata
* misnamed trade columns
* wrong separator behavior
* unexpected schema drift

### What you should observe

You should see a simple, raw-friendly Bronze structure.

### How to validate success

Use:

* `printSchema()`
* `describe()`
* `show()`
* `spark.sql(...)`

### Common mistakes

* expecting Silver-like typed schema in Bronze
* not checking that trade files split into the correct six columns
* ignoring metadata columns

---

## STEP 11 — Bronze validation

Now validate the Bronze layer thoroughly.

### Count customers

```python
spark.sql("SELECT COUNT(*) AS total_customers FROM bronze.customers").show()

df_bronze_customers.select(
    "contains_pii",
    "pii_columns",
    "sensitive_columns"
).show(truncate=False)

df_bronze_customers.printSchema()

```

### Count transactions

```python
spark.sql("SELECT COUNT(*) AS total_transactions FROM bronze.transactions").show()
```

### Count rows for one Bronze coin dataset

```python
spark.sql("SELECT COUNT(*) AS total_btc_rows FROM bronze.coin_btc").show()
```

### Show distinct transaction types

```python
spark.sql("""
    SELECT DISTINCT transaction_type
    FROM bronze.transactions
    ORDER BY transaction_type
""").show()
```

### Show min/max dates

```python
spark.sql("""
    SELECT MIN(Date) AS min_date, MAX(Date) AS max_date
    FROM bronze.coin_btc
""").show()
```

### Show example customer records

```python
df_bronze_customers = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/customers/")
df_bronze_customers.show(10, truncate=False)
```

### Show example transaction records

```python
df_bronze_transactions = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/transactions/")
df_bronze_transactions.show(10, truncate=False)
```

### Show example coin records

```python
df_bronze_btc = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/coins/BTC/")
df_bronze_btc.show(10, truncate=False)
```

### Validate schema again

```python
df_bronze_customers.printSchema()
df_bronze_transactions.printSchema()
df_bronze_btc.printSchema()
```

### Validate existence of parquet outputs

```python
import os

print(os.path.exists("/home/jovyan/work/data/data_lake/bronze/customers/"))
print(os.path.exists("/home/jovyan/work/data/data_lake/bronze/transactions/"))
print(os.path.exists("/home/jovyan/work/data/data_lake/bronze/coins/BTC/"))
```

### Why this step exists

Validation proves that the Bronze layer was successfully created and is usable.

### What problem it solves

It prevents you from moving to Silver with incomplete or broken Bronze data.

### What you should observe

You should confirm that:

* Bronze customers loaded successfully
* Bronze transactions loaded successfully
* Bronze coin datasets were created successfully
* Bronze catalog objects are accessible
* Bronze schemas are visible and understandable

### Common mistakes

* validating only one dataset
* not checking output folders
* not checking distinct transaction types
* skipping schema inspection

---

## STEP 12 — Common data quality issues

This lab includes realistic ingestion issues. Learn to detect them early.
Bronze preserves raw customer data, including PII, but must tag or document sensitive fields for downstream protection in Silver.

### 1. Wrong separator in trades

#### Symptom

The whole row may appear in one column, or the trade columns may look wrong.

#### Cause

Trades use `;`, but Spark default separator is comma.

#### Fix

```python
.option("sep", ";")
```

#### Validate

```python
df_trades.printSchema()
df_trades.show(5, truncate=False)
```

---

### 2. Missing headers in trades

#### Symptom

Spark creates `_c0`, `_c1`, `_c2`, and so on.

#### Cause

Trades do not have headers.

#### Fix

Read without schema enforcement, then assign column names only:

```python
df_trades = (
    spark.read
    .option("header", False)
    .option("sep", ";")
    .option("inferSchema", False)
    .csv(trades_path)
    .toDF(
        "trade_timestamp",
        "client_id",
        "transaction_type",
        "quantity",
        "price",
        "coin_pair"
    )
)
```

#### Validate

Confirm the columns are:

* `trade_timestamp`
* `client_id`
* `transaction_type`
* `quantity`
* `price`
* `coin_pair`

---

### 3. Type inference problems

#### Symptom

Spark guesses types unexpectedly.

#### Cause

Using `inferSchema=True` or letting early typing influence Bronze.

#### Fix

Use:

```python
.option("inferSchema", False)
```

and leave real schema work for Silver.

#### Validate

```python
df_bronze_btc.printSchema()
df_bronze_transactions.printSchema()
```

---

### 4. ID mismatch between trades and customers

#### Symptom

Future joins fail or return incomplete results.

#### Example

Trades may contain:

```text
cli_07_99
```

Customers may contain:

```text
cli_007_99
```

#### Why this matters

If customer IDs are not normalized, customer-trade joins will fail in Silver and Gold.

#### How to normalize customer IDs later in Silver

In Silver, we will standardize the middle numeric segment, for example:

* `cli_07_99` → `cli_007_99`

This is a Silver responsibility, not a Bronze responsibility.

#### Conceptual example for later Silver work

```python
from pyspark.sql.functions import split, lpad, concat_ws

# split the ID into parts
# pad the middle numeric segment
# rebuild the normalized ID
```

#### Validate the mismatch exists

```python
spark.sql("SELECT client_id FROM bronze.transactions LIMIT 10").show(truncate=False)
spark.sql("SELECT client_id FROM bronze.customers LIMIT 10").show(truncate=False)
```

---

### 5. Null values in numeric fields

#### Symptom

Fields such as `quantity`, `price`, `High`, `Low`, `Volume`, or `Marketcap` may contain null-like or empty values.

#### Cause

Source quality issues or incomplete rows.

#### Fix direction

In Bronze:

* preserve the raw content
* detect the issue
* document it

In Silver:

* cast
* clean
* filter or standardize according to rules

#### Validate

```python
from pyspark.sql.functions import col, sum as spark_sum

df_bronze_transactions.select(
    spark_sum(col("quantity").isNull().cast("int")).alias("null_quantity"),
    spark_sum(col("price").isNull().cast("int")).alias("null_price")
).show()
```

---

### 6. Incorrect mounted folder path

#### Symptom

Spark says the file does not exist, even though you can see it locally.

#### Cause

You are using a host path instead of the container path.

#### Correct path style

```text
/home/jovyan/work/data/data_source/customers/clients_master_data.csv
```

#### Wrong path style

```text
C:\Users\...\data\...
```

#### Validate

```python
import os
print(os.path.exists("/home/jovyan/work/data/data_source/customers/clients_master_data.csv"))
```

---

## STEP 13 — Preview of Silver preparation

This lab stops at Bronze, but the next logical layer is Silver.
Bronze preserves raw customer data, including PII, but must tag or document sensitive fields for downstream protection in Silver.

### What will happen next in Silver

#### Unify coin files into `tbl_coin`

All separated Bronze coin datasets will be combined into one standardized Silver table:

* `tbl_coin`

#### Standardize customers into `tbl_customer`

Customer records will be standardized into:

* `tbl_customer`

#### Standardize transactions into `tbl_transaction`

Trade records will be standardized into:

* `tbl_transaction`

#### Normalize customer IDs

This is essential for joins.

Example:

* Bronze transaction ID: `cli_07_99`
* Bronze customer ID: `cli_007_99`

In Silver, IDs will be normalized so joins work correctly.

#### Apply cleansing rules

Silver will also handle:

* type conversions
* invalid record cleanup
* duplicate removal if needed
* business key normalization
* schema enforcement

### Why customer ID normalization will be necessary in LAB 6 or later Silver work

Because source systems often disagree on key formatting. Bronze preserves the raw form, but Silver must standardize it so the platform becomes analytically reliable.

### Why this step exists

You need to understand where the next transformation work belongs.

### What problem it solves

It helps separate Bronze responsibilities from Silver responsibilities.

### What you should observe

You should now clearly understand:

* Bronze preserves raw structure
* Silver enforces schema and normalization
* Gold serves analytics

### Common mistakes

* trying to normalize IDs in Bronze
* trying to do final typing in Bronze
* assuming Bronze is analytics-ready

---

# 6. Validation checks

Use this checklist before considering the lab complete.

## Platform validation

```python
print(spark.sparkContext.master)
print(spark.version)
```

## Bronze customers validation

```python
df_bronze_customers = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/customers/")
df_bronze_customers.show(5, truncate=False)
df_bronze_customers.printSchema()
print(df_bronze_customers.count())
```

## Bronze transactions validation

```python
df_bronze_transactions = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/transactions/")
df_bronze_transactions.show(5, truncate=False)
df_bronze_transactions.printSchema()
print(df_bronze_transactions.count())
```

## Bronze coin validation

```python
df_bronze_btc = spark.read.parquet("/home/jovyan/work/data/data_lake/bronze/coins/BTC/")
df_bronze_btc.show(5, truncate=False)
df_bronze_btc.printSchema()
print(df_bronze_btc.count())
```

## Bronze catalog validation

```python
spark.sql("SHOW TABLES IN bronze").show(truncate=False)
spark.sql("SELECT COUNT(*) FROM bronze.customers").show()
spark.sql("SELECT COUNT(*) FROM bronze.transactions").show()
spark.sql("SELECT COUNT(*) FROM bronze.coin_btc").show()
```

## SQL sanity checks

```python
spark.sql("SELECT DISTINCT transaction_type FROM bronze.transactions").show()
spark.sql("SELECT MIN(Date), MAX(Date) FROM bronze.coin_btc").show()
```

## Filesystem validation

```python
import os

print(os.listdir("/home/jovyan/work/data/data_lake/bronze"))
print(os.listdir("/home/jovyan/work/data/data_lake/bronze/coins"))
```

---

# 7. Common errors and fixes

## Error: file not found

**Cause:** wrong mounted path

**Fix:** use container paths like:

```text
/home/jovyan/work/data/...
```

---

## Error: trades read incorrectly

**Cause:** missing `sep=';'`

**Fix:**

```python
.option("sep", ";")
```

---

## Error: trades columns appear as `_c0`, `_c1`, etc.

**Cause:** the source has no headers and you did not rename the columns

**Fix:**

```python
.toDF(
    "trade_timestamp",
    "client_id",
    "transaction_type",
    "quantity",
    "price",
    "coin_pair"
)
```

---

## Error: Bronze starts doing Silver work

**Cause:** using `inferSchema=True` or casting types early

**Fix:** keep Bronze raw and move type enforcement to Silver

---

## Error: no coin Bronze folders created

**Cause:** wrong source path or wrong file pattern

**Fix:**

```python
import glob
print(glob.glob("/home/jovyan/work/data/data_source/coins_source_data_sets/*.csv"))
```

---

## Error: customer-trade joins fail later

**Cause:** inconsistent `client_id` format such as `cli_07_99` vs `cli_007_99`

**Fix direction:** normalize IDs in Silver

---

# 8. Closing recap

In this lab, you built the first real data lake layer for ManTradeCoin.

You created:

* the **Medallion Architecture foundation**
* a **Bronze ingestion design without business schema enforcement**
* a **batch ingestion process** from CSV to Parquet
* metadata columns for traceability
* Bronze catalog objects for SQL exploration
* validation steps for quality control

You also prepared the platform for the future Silver layer, where data types, cleansing, and business key normalization will be applied.

This is an important milestone.

You are no longer just reading files for a small exercise. You are building the raw foundation of a real Big Data platform. That means thinking about lineage, raw preservation, structural discipline, metadata, cataloging, and future standardization.

That is exactly how strong data platform work begins.

Keep Bronze simple, raw, and trustworthy. A strong Silver and a strong Gold depend on a disciplined Bronze foundation.

Next session: LAB 6 — ManTradeCoin: Silver Implementation + Gold Dimension Tables

Silver will split customer data into:

silver.tbl_customer → anonymized analytical dataset

silver.tbl_customer_pii → restricted identity lookup

Both linked through customer_id.
