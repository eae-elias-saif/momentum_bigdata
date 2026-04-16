MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 7 — ManTradeCoin: Silver to Gold Dimensions

## Overview

In this lab, students build the **Gold dimensional layer** from the existing **Silver parquet tables** created in previous labs.

This lab follows the ManTradeCoin sequence and must **not** reorder the progression:

- LAB 5 — Bronze batch layer
- LAB 6 — Silver Layer Engineering
- LAB 7 — **Gold dimensions**
- LAB 8 — Gold fact tables

The main goal of LAB 7 is to create business-friendly, reusable, analytics-ready dimensions that will support the Gold star schema.

---

## Lab Objective

Build the Gold dimensional layer from these Silver tables:

- `tbl_customer`
- `tbl_transaction`
- `tbl_coin`

Create these Gold outputs:

- `dim_date`
- `dim_customer`
- `dim_economic`
- `dim_coin_type`
- `dim_country`
- `dim_food_preference`
- `dim_marital_status`

Also understand how these future fact tables will use them:

- `fact_transaction`
- `fact_coin_market`

---

## Dependencies

This lab depends on outputs from previous labs, especially:

- LAB 5 Bronze batch layer
- LAB 6 Silver Layer Engineering
- Silver database already created at:

```text
/home/jovyan/work/data/data_lake/silver
````

Expected Silver tables:

* `tbl_customer`
* `tbl_transaction`
* `tbl_coin`

---

## Start the Platform

From **Visual Studio Code**, open the repository and start the LAB 3 environment the same way as in previous labs:

```bash
docker compose up -d
```

Then open the Jupyter environment already used in earlier labs.

---

## Recommended Folder Structure

```text
mahg_bigdata_training_lab/
│
├── data/
│   └── data_lake/
│       ├── bronze/
│       ├── silver/
│       └── gold/
│           ├── dim_date/
│           ├── dim_customer/
│           ├── dim_economic/
│           ├── dim_coin_type/
│           ├── dim_country/
│           ├── dim_food_preference/
│           └── dim_marital_status/
│
├── notebooks/
│   └── lab_7_silver_to_gold_dimensions.ipynb
│
├── src/
│   └── lab_7/
│       └── build_gold_dimensions.py
│
└── docker-compose.yml
```

---

## Medallion Reminder

* **Bronze** = raw data
* **Silver** = cleaned and standardized data
* **Gold** = business-ready dimensional model

In this lab, Gold is the **business-facing layer**.

Dimensions store descriptive context.
Facts store measurable events.

Fact grain for next lab:

* `fact_transaction` = one customer trade transaction
* `fact_coin_market` = one coin market observation per date

---

## Gold Outputs for LAB 7

### `dim_date`

Source:

* `tbl_transaction`
* `tbl_coin`

Main columns:

* `date_sk`
* `full_date`
* `day`
* `month`
* `month_name`
* `quarter`
* `year`
* `week_of_year`
* `day_of_week`
* `is_weekend`

### `dim_customer`

Source:

* `tbl_customer`

Main columns:

* `customer_sk`
* `customer_id`
* `gender`
* `age_band`
* `has_children`
* `economic_social_status`
* `income_band`
* `country`
* `marital_status`
* `preferred_food`
* `email_missing_flag`
* `record_start_ts`
* `record_end_ts`
* `is_current`
* `change_hash`

### `dim_economic`

Source:

* `tbl_customer`

Main columns:

* `economic_sk`
* `economic_social_status`
* `income_band`
* `economic_description`

### `dim_coin_type`

Source:

* `tbl_coin`

Main columns:

* `coin_type_sk`
* `coin_symbol`
* `coin_name`
* `coin_type`
* `classification_rule`

Suggested business mapping:

* Stablecoins
* FIAT
* DeFi Tokens
* NFTs
* Coins
* Tokens
* Other

### `dim_country`

Source:

* `tbl_customer`

Main columns:

* `country_sk`
* `country_name`

### `dim_food_preference`

Source:

* `tbl_customer`

Main columns:

* `food_preference_sk`
* `preferred_food`
* `food_category_description`

### `dim_marital_status`

Source:

* `tbl_customer`

Main columns:

* `marital_status_sk`
* `marital_status`
* `marital_status_description`

---

## Key Concepts

### Dimension Conformance

Gold dimensions must be:

* business-approved
* business-friendly
* reusable across analytics
* aligned to a common glossary

### SCD Type 2

Gold is where historical dimension tracking belongs.

Important columns:

* `record_start_ts`
* `record_end_ts`
* `is_current`
* `change_hash`

In this lab, the implementation is simplified, but the design prepares the model for production-grade historization.

### Surrogate Keys

Gold dimensions use surrogate keys such as:

* `customer_sk`
* `country_sk`
* `coin_type_sk`

Why:

* improve referential integrity
* support SCD history
* keep fact joins stable
* separate warehouse identity from source identity

### Attribute Enrichment

Gold can derive business-friendly values such as:

* age groups
* income bands
* descriptive categories
* classification rollups

---

## PySpark Implementation Outline

### 1. Start Spark

```python
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("LAB_7_ManTradeCoin_Silver_to_Gold_Dimensions")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.driver.memory", "2g")
    .config("spark.executor.memory", "2g")
    .enableHiveSupport()
    .getOrCreate()
)
```

### 2. Read Silver parquet tables

```python
silver_base_path = "/home/jovyan/work/data/data_lake/silver"

df_customer = spark.read.parquet(f"{silver_base_path}/tbl_customer")
df_transaction = spark.read.parquet(f"{silver_base_path}/tbl_transaction")
df_coin = spark.read.parquet(f"{silver_base_path}/tbl_coin")
```

### 3. Build dimensions

Create PySpark transformations for:

* `dim_date`
* `dim_customer`
* `dim_economic`
* `dim_coin_type`
* `dim_country`
* `dim_food_preference`
* `dim_marital_status`

### 4. Write Gold parquet outputs

```python
gold_base_path = "/home/jovyan/work/data/data_lake/gold"

dim_date.write.mode("overwrite").parquet(f"{gold_base_path}/dim_date")
dim_customer.write.mode("overwrite").parquet(f"{gold_base_path}/dim_customer")
dim_economic.write.mode("overwrite").parquet(f"{gold_base_path}/dim_economic")
dim_coin_type.write.mode("overwrite").parquet(f"{gold_base_path}/dim_coin_type")
dim_country.write.mode("overwrite").parquet(f"{gold_base_path}/dim_country")
dim_food_preference.write.mode("overwrite").parquet(f"{gold_base_path}/dim_food_preference")
dim_marital_status.write.mode("overwrite").parquet(f"{gold_base_path}/dim_marital_status")
```

### 5. Optional table registration

```python
spark.sql("CREATE DATABASE IF NOT EXISTS gold LOCATION '/home/jovyan/work/data/data_lake/gold'")
```

Register Gold tables if your Spark catalog is enabled.

---

## Validation Checklist

After each major transformation, validate:

* `show()`
* `printSchema()`
* record counts
* null checks
* duplicate checks on business keys
* parquet folders created in Gold
* table visibility in Spark SQL if registered

Examples:

```python
dim_customer.show(10, truncate=False)
dim_customer.printSchema()
dim_customer.groupBy("customer_id").count().where("count > 1").show()
```

```python
spark.sql("SHOW TABLES IN gold").show(truncate=False)
```

---

## Expected Gold Folder Layout

```text
data_lake/
  gold/
    dim_date/
    dim_customer/
    dim_economic/
    dim_coin_type/
    dim_country/
    dim_food_preference/
    dim_marital_status/
```

Future Gold outputs:

* `fact_transaction`
* `fact_coin_market`

---

## Business Value

These dimensions support:

* customer segmentation
* geographic analysis
* coin classification analysis
* economic segmentation
* time-based reporting
* reusable analytics models and dashboards

Gold dimensions must be:

* business-friendly
* reusable
* analytics-ready

---

## Wrap-Up

In LAB 7, students transform Silver parquet datasets into the Gold dimensional foundation of the ManTradeCoin analytical model.

They learn how to:

* design business-ready dimensions
* apply conformed dimensional thinking
* prepare surrogate keys
* introduce SCD concepts
* enrich attributes for analytics
* publish reusable Gold parquet tables

---

## Next Session

**Next session: LAB 8 — ManTradeCoin: Gold Fact Table**