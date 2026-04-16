MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 6 — ManTradeCoin: Silver Layer Engineering 
## Cleaning, Conformance and Integration

---

# 1. Objective of the Lab

In this lab we will transform **Bronze raw data into trusted Silver datasets** using Apache Spark.

By the end of this lab you will learn how to:

* Read raw Bronze datasets
* Clean and standardize data
* Apply schema and proper data types
* Perform data quality validation
* Integrate datasets across domains
* Produce trusted **Silver tables**

The final Silver datasets will be:

```
tbl_coin
tbl_customer
tbl_transaction
```

These tables will become the **foundation for analytics and dimensional modeling in the Gold layer**.

---

# 2. Architecture Context — Medallion Design

The **ManTradeCoin platform follows the Medallion Architecture**.

This architecture organizes data into layers of increasing trust and usability.

## Bronze Layer — Raw Data

Bronze stores **raw ingested data exactly as it arrives**.

Characteristics:

* Raw ingestion
* Minimal transformation
* Possible duplicates
* Possible inconsistent formats
* Weak typing
* Historical traceability

In this lab the Bronze data is located in:

```
data/data_lake/bronze
```

Available Bronze tables:

```
customers
transactions
coins
```

Special case:

```
coins/
   BTC/
   ETH/
   ADA/
   ...
```

Each coin folder contains its own dataset.

Bronze is **not optimized for analytics**.
It exists mainly for **traceability and recovery**.

---

## Silver Layer — Trusted Data

Silver is where **data engineering happens**.

Silver datasets are:

* Clean
* Typed
* Standardized
* Integrated
* Validated

Silver transforms raw Bronze into **reliable platform data**.

In Silver we perform:

* Schema enforcement
* Data type corrections
* Data cleaning
* Deduplication
* Null handling
* Data standardization
* Dataset integration
* Basic enrichment

Silver creates a **single version of truth** used by downstream layers.

---

# 3. Target Silver Tables

After this lab we will produce:

| Table           | Description                           |
| --------------- | ------------------------------------- |
| tbl_customer    | Cleaned customer master dataset       |
| tbl_transaction | Validated transaction dataset         |
| tbl_coin        | Unified historical coin price dataset |

---

# 4. Prerequisites

You must have completed:

```
LAB 3 — Environment Setup
LAB 4 — Spark Fundamentals
LAB 5 — Bronze Batch Ingestion
```

You must have the Docker lab environment running.

---

# 5. Repository Context

Base repository:

```
mahg_bigdata_training_lab
```

Data lake structure:

```
data/
 └── data_lake/
     ├── bronze/
     │    ├── customers
     │    ├── transactions
     │    └── coins
     │
     └── silver/
```

Silver tables will be written to:

```
data/data_lake/silver
```

---

# 6. Start the Environment

Open **Visual Studio Code**.

Navigate to the project folder.

Start the lab environment.

```bash
docker compose up -d
```

## Why this step exists

This starts the entire Big Data lab environment including:

* Spark cluster
* Jupyter notebooks
* supporting services

Without this environment Spark cannot execute the transformations.

## What you should observe

Docker containers should start.

Run:

```bash
docker ps
```

Expected containers:

```
spark-master
spark-worker-1
spark-worker-2
jupyter
```

## How to validate success

If containers are running and no errors appear, the environment is ready.

## Common mistakes

* Running the command outside the repository
* Docker Desktop not running
* Ports already in use

---

# 7. Open Jupyter

Open your browser:

```
http://localhost:8888
```

Navigate to:

```
notebooks/LAB_6_Silver_Layer.ipynb
```

## Why this step exists

Jupyter provides an interactive environment where we will run PySpark transformations.

---

# 8. Create Spark Session

Run:

```python
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("LAB_6_ManTradeCoin_Silver_Layer")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.driver.memory", "2g")
    .config("spark.executor.memory", "2g")
    .enableHiveSupport()
    .getOrCreate()
)
```

## Why this step exists

The Spark session connects your notebook to the Spark cluster.

Without it Spark cannot read or process data.

## What you should observe

Spark session starts without errors.

## Validation

Run:

```python
spark
```

You should see a Spark session object.

---

# 9. Read Bronze Data

Bronze base path:

```
data/data_lake/bronze
```

Load Bronze tables.

```python
df_bronze_customer = spark.read.parquet(
"/home/jovyan/work/data/data_lake/bronze/customers"
)

df_bronze_transaction = spark.read.parquet(
"/home/jovyan/work/data/data_lake/bronze/transactions"
)

df_bronze_coin = spark.read.parquet(
"/home/jovyan/work/data/data_lake/bronze/coins/*"
)
```

## Why this step exists

Silver must be created **from Bronze datasets**.

This step loads the raw data into Spark.

## What you should observe

Spark DataFrames are created.

## Validate

```python
df_bronze_customer.show()
df_bronze_transaction.show()
df_bronze_coin.show()
```

---

# Next Session

## LAB 7 — ManTradeCoin: Gold Dimensions Table

In the next lab we will build the **Gold analytical layer**.

We will create:

```
dim_date
dim_customer
dim_coin_type
dim_country
dim_marital_status
dim_food_preference

fact_transaction
fact_coin_market
```

You will learn:

* dimensional modeling
* star schema design
* building analytical data products

The final step where **data becomes business insight**.