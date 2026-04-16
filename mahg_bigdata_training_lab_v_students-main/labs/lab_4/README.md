MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 4 — ManTradeCoin: Spark Fundamentals with Customer Master Data

## Overview

This lab introduces the Spark fundamentals required to begin building the ManTradeCoin data platform. Using the dataset `clients_master_data.csv`, you will learn how to connect to the Spark cluster, read and inspect data, perform DataFrame transformations, run Spark SQL, write Parquet files, and practice core RDD operations.

LAB 4 is the transition point between:

- **LAB 3 — Docker Compose + Platform Provisioning**
- **LAB 5 — ManTradeCoin: Medallion Design + Batch Bronze + Historic + Catalog + Schema**

---

## Lab Title

**LAB 4 — ManTradeCoin: Spark Fundamentals with Customer Master Data**

---

## Objective

The objective of this lab is to build hands-on Spark skills using a real customer master dataset inside the Docker-based lab environment.

By the end of this lab, you will be able to:

- Create a Spark Session
- Read CSV data into a Spark DataFrame
- Inspect data with `show()`, `printSchema()`, and `columns`
- Select, filter, sort, and aggregate data
- Add, rename, and drop columns
- Simulate and remove duplicates
- Create a reference DataFrame with an explicit schema
- Join DataFrames using different join types
- Register temporary views and run Spark SQL
- Cache a DataFrame
- Write data to Parquet
- Use Spark RDD fundamentals including:
  - `parallelize`
  - `take`
  - `map`
  - `filter`
  - key/value flipping
  - `groupByKey`
  - list aggregation
  - grouped average calculation

---

## Prerequisites

Before starting this lab, make sure:

- LAB 3 has been completed successfully
- Docker Desktop is running
- Visual Studio Code is installed
- The lab repository is opened in Visual Studio Code
- The Docker services are started with:

```bash
docker compose up --build -d
```

---
# LAB ENVIRONMENT SUMMARY

## Data Sources

**Dataset used in this lab:** `clients_master_data.csv`
**Location:** `data/data_source/customers/clients_master_data.csv`

**Detected schema**

* `client_id` → string
* `name` → string
* `surname` → string
* `country` → string
* `gender` → string
* `age` → integer
* `email` → string
* `marital_status` → string
* `has_children` → boolean
* `economic_social_status` → string
* `income_eur_year` → integer
* `preferred_food` → string

**Primary key candidate**

* `client_id`

**Other strong unique field**

* `email`

**Time fields**

* No business date/time field exists in this dataset.

**Data quality observations**

* 200 rows, 12 columns
* No nulls detected
* No full-row duplicates detected
* No duplicate `client_id` detected
* `economic_social_status` has 3 values: `Low`, `Middle`, `High`
* `income_eur_year` ranges from **9000** to **292363**

## Platform Services

From the LAB 3 docker-compose stack:

* **Spark Master** → yes
* **Spark Workers** → yes, 2 workers
* **Jupyter** → yes
* **Spark History Server** → yes
* **LocalStack** → yes
* **Web application** → yes
* **Traefik** → yes
* **Shared storage volume** → yes, `./data` mounted into Spark and Jupyter

## Available Capabilities

* Batch processing → yes
* Distributed Spark computation → yes
* Jupyter notebook execution → yes
* Spark SQL → yes
* Parquet write/read → yes


For **LAB 4**, the most relevant working areas are:

* `data/`
* `notebooks/`
* output folder: `data/lab_4/`
