# README — LAB 5: ManTradeCoin Medallion Architecture + Bronze Batch

## Overview

In this lab, you will build the **Bronze layer** of the ManTradeCoin data platform using the **LAB 3 Docker environment** with:

* Visual Studio Code
* Docker Compose
* Jupyter
* Spark cluster

This lab follows a **Medallion Architecture** approach and focuses on **raw ingestion into Bronze**.

Important design decision for this lab:

* **Bronze does not enforce business schema types**
* **Silver will do schema enforcement, type normalization, cleansing, and key normalization later**

That means Bronze will:

* read raw files with minimal interpretation
* preserve the original source structure as much as possible
* add ingestion metadata
* store the result in Parquet format
* keep one dataset per coin in Bronze

---

## Lab objective

By the end of this lab, you should be able to:

* explain Bronze, Silver, and Gold in practical terms
* ingest customers, trades, and coin files into Bronze
* preserve one dataset per coin in Bronze
* read trades without schema enforcement and assign only column names
* add ingestion metadata such as `ingestion_timestamp` and `source_file`
* register Bronze datasets in Spark SQL catalog
* validate Bronze datasets with Spark DataFrames and SQL
* understand why schema enforcement belongs in Silver for this lab design

---

## Source data used in this lab

### Customers

Path:

```text
data/data_source/customers/clients_master_data.csv
```

Columns:

* client_id
* name
* surname
* country
* gender
* age
* email
* marital_status
* has_children
* economic_social_status
* income_eur_year
* preferred_food

Business key:

* `client_id`

---

### Coins source data

Path:

```text
data/data_source/coins_source_data_sets/*.csv
```

Important notes:

* one CSV per coin
* Bronze must preserve one dataset per coin
* Silver will unify them later into one table

Common columns:

* SNo
* Name
* Symbol
* Date
* High
* Low
* Open
* Close
* Volume
* Marketcap

---

### Trades

Path:

```text
data/data_source/trades/*.csv
```

Important notes:

* separated by semicolon `;`
* files do not contain headers
* Bronze will not enforce schema
* for trades, we only assign column names after reading

Logical columns:

* trade_timestamp
* client_id
* transaction_type
* quantity
* price
* coin_pair

Important data quality issue:

* trades may contain IDs like `cli_07_99`
* customer master may contain IDs like `cli_007_99`

This mismatch will be solved later in **Silver**, not in Bronze.

---

## LAB 3 platform context

This lab assumes the Docker Compose environment from LAB 3 already exists and works.

Expected services:

* spark-master
* spark-worker-1
* spark-worker-2
* jupyter
* spark-history
* webapp

Supported capabilities:

* batch ingestion
* distributed Spark processing
* Jupyter notebooks

Not present in this lab:

* Kafka

Mounted container paths used in the lab:

```text
/home/jovyan/work/data/data_source/customers/clients_master_data.csv
/home/jovyan/work/data/data_source/coins_source_data_sets/
/home/jovyan/work/data/data_source/trades/
/home/jovyan/work/data/data_lake/bronze/
/home/jovyan/work/data/data_lake/silver/
/home/jovyan/work/data/data_lake/gold/
```

---

## Repository structure

Recommended layout:

```text
mantradecoin-lab/
├─ docker-compose.yml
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

Some folders under `data_lake/` may be created automatically after the first successful Spark write.

---

## Medallion design used in this lab

### Bronze

Bronze is the **raw ingestion layer**.

In this lab, Bronze stores:

* customers
* transactions
* coins, one parquet dataset per coin

Bronze rules:

* keep data close to the source
* preserve original structure
* do not enforce business schema types
* add ingestion metadata:

  * `ingestion_timestamp`
  * `source_file`

Expected layout:

```text
data_lake/
  bronze/
    coins/
      BTC/
      ETH/
      ADA/
      AAVE/
      ...
    customers/
    transactions/
```

Why this matters:

* preserves lineage
* supports reprocessing
* avoids early casting mistakes
* keeps raw truth visible

---

## How to run the lab

### 1. Open the project in Visual Studio Code

Open the project root folder:

```text
mantradecoin-lab/
```

Make sure you can see:

* `docker-compose.yml`
* `data/`
* `notebooks/`
* `spark_jobs/`

---

### 2. Start the platform

From the project root, run:

```bash
docker compose up --build
```

This starts the LAB 3 services.

To validate:

```bash
docker ps
```

To stop the environment:

```bash
docker compose down
```

---

## What comes next in Silver

In the next steps, Silver will:

* unify all coin files into `tbl_coin`
* standardize customer data into `tbl_customer`
* standardize transaction data into `tbl_transaction`
* normalize customer IDs
* enforce proper types
* apply cleansing rules

Example customer ID normalization concept:

* `cli_07_99` → `cli_007_99`

That logic belongs in Silver because Silver is the first conformed layer.

---

## Closing recap

In this lab, you built the first real data lake layer for ManTradeCoin.

You created:

* the Medallion foundation
* a Bronze ingestion process without business schema enforcement
* raw Parquet outputs for customers, trades, and coins
* one Bronze dataset per coin
* Bronze catalog objects for SQL exploration
* validation steps to confirm the raw layer works correctly

You also prepared the platform for Silver, where typing, cleansing, and business key normalization will happen.

---

## Final message

Keep Bronze simple, raw, and trustworthy.

That is the right mindset for a real Big Data platform: preserve the raw truth first, then standardize it in Silver, and finally curate it in Gold.

**Next session: LAB 6 — ManTradeCoin: Silver Implementation + Gold Dimension Tables**
