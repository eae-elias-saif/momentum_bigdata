MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 7 — ManTradeCoin: Silver to Gold Dimensions

## Short lab overview

In this lab, you will move from the **Silver layer** to the **Gold layer** of the ManTradeCoin platform.
Your mission is to transform already cleaned Silver data into **business-friendly dimensional tables** that can later support analytics, dashboards, and fact tables.

This lab continues the sequence exactly as designed:

* **LAB 5** → Bronze batch layer
* **LAB 6** → Silver Layer Engineering
* **LAB 7** → **Gold dimensions**
* **LAB 8** → Gold fact tables

So in this session, we do **not** jump ahead. We prepare the Gold dimensional foundation first.

---

# SECTION 1 — LAB OBJECTIVE

## What you will build

In LAB 7, you will build the **Gold dimensional layer** from these existing Silver parquet tables:

* `tbl_customer`
* `tbl_transaction`
* `tbl_coin`

You will create these Gold outputs:

* `dim_date`
* `dim_customer`
* `dim_economic`
* `dim_coin_type`
* `dim_country`
* `dim_food_preference`
* `dim_marital_status`

You will also understand how these future fact tables will connect to them:

* `fact_transaction`
* `fact_coin_market`

## Why this matters

The Gold layer is where data becomes truly useful for the business.

Silver data is already cleaner than Bronze, but it is still mostly organized for data processing. Gold reorganizes the data into a shape that supports:

* reporting
* slicing and dicing
* dashboards
* KPIs
* business analysis
* historical tracking
* reusable analytics models

In other words:

* **Silver** helps engineers prepare data correctly
* **Gold** helps the business consume data correctly

In this lab, the main focus is on **dimensions**, because good fact tables depend on good dimensions.

---

# SECTION 2 — PREREQUISITES

At this point, students should already know how to work in the ManTradeCoin labs.

Please review the **same prerequisites from the previous lab**. By LAB 7, you should already be comfortable with:

* opening the repository in Visual Studio Code
* using the Docker Compose environment created in LAB 3
* accessing Jupyter inside the lab environment
* running PySpark code
* reading parquet datasets
* understanding the Bronze, Silver, and Gold progression
* using Spark DataFrames and basic transformations
* validating outputs in folders and tables

## LAB 7 dependencies

This lab depends on outputs from previous labs, especially:

* **LAB 5 Bronze batch layer**
* **LAB 6 Silver Layer Engineering**
* the **Silver database already created**
* Silver location already available at:

```text
/home/jovyan/work/data/data_lake/silver
```

Expected Silver tables already existing:

* `tbl_customer`
* `tbl_transaction`
* `tbl_coin`

If these Silver outputs are not available, LAB 7 cannot be completed correctly.

---

# SECTION 3 — STARTING THE PLATFORM FROM VISUAL STUDIO CODE

At this point, you should perform the same startup process used in previous labs.

## Step 1 — Open the repository in Visual Studio Code

Open the project folder:

```text
mahg_bigdata_training_lab
```

## Step 2 — Open the integrated terminal

From Visual Studio Code:

* open **Terminal**
* select **New Terminal**

## Step 3 — Start the LAB 3 Docker Compose environment

Run the same command used in previous labs:

```bash
docker compose up -d
```

## Expected outcome

You should see containers starting for the lab environment, including the services needed for Spark and Jupyter.

## Why this matters

All code in this lab assumes you are running inside the already prepared lab environment, not directly on your host machine.

## Step 4 — Open Jupyter

Once the containers are running, open the Jupyter URL used in previous labs.

From there, create either:

* a notebook for interactive execution, or
* a `.py` script to run inside the containerized environment

---

# SECTION 4 — MEDALLION DESIGN EXPLANATION

## Medallion architecture recap

The ManTradeCoin lab series follows a **Medallion architecture**.

### Bronze = raw data

Bronze stores data in its most raw or minimally transformed form.

Typical characteristics:

* close to the source
* ingestion-oriented
* limited business logic
* useful for replay and audit
* often contains inconsistencies

Examples in ManTradeCoin:

* raw customers
* raw customer trades
* raw historical coin market files

### Silver = cleaned and standardized data

Silver improves data quality and consistency.

Typical characteristics:

* cleaned records
* standardized names and formats
* normalized structures
* technical consistency
* more reliable for engineering use

Examples in ManTradeCoin:

* `tbl_customer`
* `tbl_transaction`
* `tbl_coin`

### Gold = business-ready dimensional model

Gold is where data becomes analytically useful.

Typical characteristics:

* business-friendly names
* reusable dimensions
* star-schema design
* conformed entities
* optimized for BI and reporting
* governed business meaning

Gold is not just “clean data.” Gold is **business-aligned data**.

---

## Gold design in this lab

In LAB 7, Gold will contain these objects:

### Dimensions

* `dim_date`
* `dim_customer`
* `dim_economic`
* `dim_coin_type`
* `dim_country`
* `dim_food_preference`
* `dim_marital_status`

### Facts explained for context

* `fact_transaction`
* `fact_coin_market`

Even though LAB 7 focuses on dimensions, it is important to understand the Gold whole picture.

### Fact grain explanation

The grain of a fact table defines exactly what one row means.

* **fact_transaction grain** = **one customer trade transaction**
* **fact_coin_market grain** = **one coin market observation per date**

Facts store measurable events. Dimensions store descriptive context.

That is why dimensions and facts are separated.

### Example

A fact row might store:

* transaction amount
* quantity
* price
* date key
* customer key
* coin key or coin type key

But the descriptive details such as:

* customer country
* marital status
* food preference
* customer age group
* date month name
* coin classification

belong in dimensions.

This separation is the foundation of a **star schema**.

---

# SECTION 5 — DIMENSION CONFORMANCE & BUSINESS ALIGNMENT

Gold dimensions must reflect **business-approved definitions**.

This means Gold is not simply a technical copy of Silver. It is a curated representation of how the business wants to analyze information.

## What conformance means

A **conformed dimension** is a dimension that is:

* consistently defined
* reusable across many facts
* aligned with business language
* trusted across reports and dashboards

## Why this matters

Without conformed dimensions:

* different reports use different labels
* analysts create conflicting interpretations
* countries may be written differently
* customer segments may not match between teams
* decision-makers lose trust in the data

---

## Example 1 — Customer

In Silver, customer attributes may still look source-oriented.

In Gold, the customer dimension should become more business-friendly:

Instead of just:

* `name`
* `surname`

Gold can publish:

* `full_name`
* `age_group`
* `economic_social_status`
* `is_current`

This makes the data easier to understand and use.

---

## Example 2 — Country

Suppose Silver contains different country spellings in real-life scenarios:

* Spain
* ES
* España

Gold should publish a business-approved, standardized value such as:

* `country_name = Spain`

That way, reports are consistent.

---

## Example 3 — Marital status

Silver may carry source values such as:

* S
* M
* Div
* Married
* Single

Gold should standardize them into business-approved labels:

* Single
* Married
* Divorced
* Widowed
* Other

And publish them through `dim_marital_status`.

---

## Example 4 — Food preference

If Silver contains values like:

* vegan
* Vegan
* VEGETARIAN
* meat lover

Gold can standardize these into cleaner analytics categories and add descriptions, for example:

* Vegan
* Vegetarian
* Omnivore
* Pescatarian
* Other

That way, business users can analyze customer behavior more reliably.

---

## Publishing for analytics reuse

Once Gold dimensions are published:

* every dashboard can reuse the same dimension
* every fact table can join to the same reference
* business definitions remain stable
* analytics becomes easier to scale

This is why Gold dimensions are often treated as **shared master data entities**.

---

# SECTION 6 — SLOWLY CHANGING DIMENSIONS (SCD) PROCESSING

## Why Gold is where SCD logic is applied

Gold dimensions often need to preserve history.

A customer may change:

* country
* marital status
* income band
* food preference
* email
* economic classification

If we overwrite old values, we lose historical truth.

That is why Gold commonly applies **Slowly Changing Dimension (SCD)** logic.

---

## SCD Type 2

In this lab, we explain **SCD Type 2**, which is the most common historical-tracking approach for dimensional models.

Instead of updating a row in place, we create a **new version** of the dimension row when relevant attributes change.

Typical columns:

* `record_start_ts`
* `record_end_ts`
* `is_current`
* `change_hash`

### Meaning

* `record_start_ts` = when this version became active
* `record_end_ts` = when this version stopped being active
* `is_current` = whether this is the latest active record
* `change_hash` = hash of tracked attributes, used to detect change

---

## Example

Imagine customer `client_id = C1001`

### Version 1

* country = Spain
* marital_status = Single
* preferred_food = Omnivore
* `record_start_ts = 2026-03-07 10:00:00`
* `record_end_ts = null`
* `is_current = true`

Later, the same customer changes marital status.

### Version 2

* country = Spain
* marital_status = Married
* preferred_food = Omnivore
* `record_start_ts = 2026-06-01 09:00:00`
* `record_end_ts = null`
* `is_current = true`

Then version 1 becomes:

* `record_end_ts = 2026-06-01 08:59:59`
* `is_current = false`

This preserves history.

---

## Why this supports historical accuracy

Suppose you analyze transactions from April 2026.

You want to know the customer’s status **at that moment in time**, not today’s status.

SCD Type 2 allows exactly that.

This enables:

* historical segmentation
* regulatory traceability
* time-aware reporting
* accurate customer profiling
* time-travel analytics

---

## Simplified implementation in LAB 7

In this lab, we will include the SCD columns and hash logic in a simplified way so students understand the model.

Since this is the first Gold dimension lab, we will not build a full merge-based production-grade SCD pipeline.
Instead, we will:

* generate `record_start_ts`
* set `record_end_ts` to null
* mark `is_current = true`
* create a `change_hash`

This gives the correct Gold structure and prepares the design for future enhancement.

---

## How production-grade SCD would work in Spark

In a real pipeline, Spark would:

1. read the current Gold dimension
2. read the latest Silver source
3. compute a hash of tracked attributes
4. compare source vs current Gold
5. identify:

   * unchanged records
   * changed records
   * new records
6. expire old current rows
7. insert new current rows
8. preserve full history

This is often done with:

* Delta Lake merge logic
* staged DataFrames
* hash comparison
* surrogate key generation
* timestamp handling

The important concept for now is that Gold dimensions are the correct place to apply historical business tracking.

---

# SECTION 7 — SURROGATE KEY MANAGEMENT

## Why surrogate keys are needed

In a star schema, dimensions usually use **surrogate keys**.

A surrogate key is an internally generated identifier, such as:

* `customer_sk`
* `country_sk`
* `coin_type_sk`

It is not the source system’s natural identifier.

---

## Natural key vs surrogate key

### Natural key

A natural key comes from the source data.

Examples:

* `client_id`
* `country_name`
* `coin_symbol`
* `marital_status`

### Surrogate key

A surrogate key is created by the warehouse or analytics platform.

Examples:

* `101`
* `202`
* `303`

or hashed numeric/string identifiers depending on implementation.

---

## Why not use only natural keys

Natural keys can cause problems:

* business values may change
* source systems may reuse IDs
* text joins are slower and less consistent
* fact tables become more fragile
* multiple source systems may conflict

Surrogate keys solve this by giving each dimensional member a stable warehouse identity.

---

## Natural key to surrogate key mapping

A good dimension keeps both:

* natural key for business traceability
* surrogate key for warehouse joins

Example in `dim_customer`:

* `customer_sk`
* `customer_id`

Example in `dim_country`:

* `country_sk`
* `country_name`

This helps future fact tables join reliably.

---

## Referential integrity with facts

Later, `fact_transaction` should not join to customer text fields directly.
It should reference `customer_sk`.

That creates a proper star schema:

* facts contain foreign keys
* dimensions contain descriptive attributes

This is essential for analytics consistency.

---

## Late-arriving dimensions

Sometimes a fact arrives before the dimension is fully available.

This is called a **late-arriving dimension**.

Typical warehouse strategies include:

* creating an “Unknown” dimension row
* assigning a default surrogate key such as `-1`
* updating later when the full dimension arrives

Even if we do not fully implement that now, students should understand that surrogate key management supports these real-world conditions.

---

## Why this is essential

Without surrogate keys:

* facts may break when business values change
* historical joins become unreliable
* SCD Type 2 becomes difficult to manage
* star schema consistency is weakened

---

# SECTION 8 — ATTRIBUTE ENRICHMENT & DERIVATION

Gold dimensions are not only copied from Silver.
They also enrich business meaning.

## Types of enrichment

Gold dimensions can include:

* derived attributes
* grouped values
* business classifications
* descriptive labels
* rollups and hierarchies

---

## Example 1 — Age groups for customers

Silver may contain only `age`.

Gold can derive:

* 18-24
* 25-34
* 35-44
* 45-54
* 55+

This is much more useful in dashboards.

---

## Example 2 — Economic classification

Silver may contain:

* `income_eur_year`
* maybe an economic status label

Gold can derive an `income_band`, such as:

* Low Income
* Lower Middle Income
* Middle Income
* Upper Middle Income
* High Income

This helps segment customers in a business-friendly way.

---

## Example 3 — Hierarchical rollups

Gold can support analysis at multiple levels.

For example:

* full date
* month
* quarter
* year

Or:

* coin symbol
* coin type
* higher business category

This makes reporting more flexible.

---

## Example 4 — Mapping codes to business descriptions

If Silver has short values or inconsistent labels, Gold can publish descriptive versions.

Example:

* `marital_status = M`
* `marital_status_description = Married`

Example:

* `preferred_food = vegan`
* `food_category_description = Plant-based preference`

---

## Example 5 — VIP or high-value classification

Even if not fully implemented in this lab, Gold dimensions are a good place to derive customer classifications such as:

* VIP
* Standard
* High-value customer
* Premium segment

This could be based on:

* annual income
* transaction behavior
* portfolio size
* trading frequency

The key idea is that Gold adds business meaning, not just technical structure.

---

# SECTION 9 — PUBLISHING DIMENSION TABLES AS DATA PRODUCTS

Gold dimensions should be published as **official, reusable data products**.

## What this means

A Gold dimension is not just a temporary table for one notebook.
It should become:

* the official version of that business entity
* reusable across dashboards and data marts
* trusted by analytics teams
* stable enough to support many use cases

---

## Examples

### `dim_customer`

This becomes the reusable master customer dimension for analytics.

It can support:

* segmentation
* churn analysis
* country analysis
* customer behavior studies

### `dim_country`

This becomes the standard country reference used across multiple facts.

### `dim_coin_type`

This provides a governed classification of assets such as:

* Coins
* Tokens
* Stablecoins
* NFTs
* DeFi Tokens
* FIAT
* Other

### `dim_date`

This becomes the standard date dimension used in all time-based reporting.

---

## Why “source of truth” matters

If every analyst creates their own date logic, country mapping, or customer grouping, results will differ.

Gold dimensions solve that by becoming the shared source of truth.

That is why they must be:

* business-friendly
* reusable
* analytics-ready

---

# SECTION 10 — GOLD DESIGN FOR THIS LAB

Now let us define exactly how each Gold dimension will be built.

---

## A. `dim_date`

### Source

* `tbl_transaction`
* `tbl_coin`

### Why

Dates are reused everywhere.
A date dimension avoids recalculating date logic in every dashboard and every fact query.

### Build logic

Take all distinct dates from both:

* transaction dates
* coin market dates

Then generate a single conformed date dimension.

### Suggested columns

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

### Note

`date_sk` is commonly generated in `yyyyMMdd` format, for example:

* 20260307

This makes joins simple and readable.

---

## B. `dim_customer`

### Source

* `tbl_customer`

### Why

Customer analysis is one of the central business use cases in ManTradeCoin.

### Build logic

Create a business-friendly customer dimension with descriptive and derived attributes.

### Suggested columns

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

### Notes

* `customer_sk` = surrogate key
* `customer_id` = natural key inherited from Silver
* `age_band` and `income_band` are already privacy-protected analytical attributes
* direct identifiers such as `name`, `surname`, and `email` are intentionally excluded from Gold
* SCD columns are included for future historization

---

## C. `dim_economic`

### Source

* `tbl_customer`

### Why

Economic classification is useful across many customer analytics use cases and should be reusable as its own dimension.

### Suggested columns

* `economic_sk`
* `economic_social_status`
* `income_band`
* `economic_description`

### Logic

Use customer income and/or existing economic classification to publish a conformed economic dimension.

---

## D. `dim_coin_type`

### Source

* `tbl_coin`

### Why

Gold needs business categories, not just raw asset labels.

### Suggested columns

* `coin_type_sk`
* `coin_symbol`
* `coin_name`
* `coin_type`
* `classification_rule`

---

## Mapping approach for coin classification

The lab must explicitly define a mapping approach.
A simple business rule approach is enough.

### Example classification rules

* **Stablecoins** → USDT, USDC, DAI, TUSD, BUSD
* **FIAT** → EUR, USD, GBP
* **DeFi Tokens** → UNI, AAVE, COMP, MKR, CRV
* **NFTs** → MANA, SAND, AXS, ENJ
* **Coins** → BTC, LTC, BCH, XMR
* **Tokens** → ETH, BNB, LINK, XRP, ADA, SOL, DOT, AVAX
* unmatched → `Other`

You may adapt the rule set depending on the actual symbols present in your Silver coin table.

### Important note

This is a **business classification dimension**, not a perfect market taxonomy.
The goal is analytics usefulness and explainability.

---

## E. `dim_country`

### Source

* `tbl_customer`

### Suggested columns

* `country_sk`
* `country_name`

### Why

Country is a shared conformed dimension useful for geography-based analysis.

---

## F. `dim_food_preference`

### Source

* `tbl_customer`

### Suggested columns

* `food_preference_sk`
* `preferred_food`
* `food_category_description`

### Why

This enriches customer behavior analysis and gives the business an additional segmentation attribute.

---

## G. `dim_marital_status`

### Source

* `tbl_customer`

### Suggested columns

* `marital_status_sk`
* `marital_status`
* `marital_status_description`

### Why

It standardizes a reusable social-demographic classification.

---

# SECTION 11 — BATCH GOLD LOAD FROM SILVER PARQUET FILES

In this section, you will implement the Gold dimension load step by step.

## Gold target location

We will save outputs under:

```text
/home/jovyan/work/data/data_lake/gold/
```

## Example Gold layout

```text
/home/jovyan/work/data/data_lake/gold/dim_date
/home/jovyan/work/data/data_lake/gold/dim_customer
/home/jovyan/work/data/data_lake/gold/dim_economic
/home/jovyan/work/data/data_lake/gold/dim_coin_type
/home/jovyan/work/data/data_lake/gold/dim_country
/home/jovyan/work/data/data_lake/gold/dim_food_preference
/home/jovyan/work/data/data_lake/gold/dim_marital_status
```

## Why parquet

We continue using parquet because it is:

* efficient
* columnar
* compressed
* Spark-friendly
* good for analytics workloads

---

## Recommended repository structure

Inside your repository, use a clear lab-oriented structure.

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

This is only an example, but the structure should remain clean and easy to maintain.

---

## Batch load steps

1. Start SparkSession
2. Read Silver parquet tables
3. Inspect the source data
4. Build each dimension
5. Validate each dimension
6. Write each dimension to Gold parquet folders
7. Register tables in a Gold database if desired
8. Confirm outputs exist physically and logically

---

## Hive support

If your environment supports Spark catalog and Hive metastore, you can enable Hive support.
This is useful for registering databases and tables.

If not, you can still build and use the parquet files directly.

---

# SECTION 12 — PYSPARK IMPLEMENTATION

Below is a complete example that students can run in a notebook or adapt into a Python script.

## 12.1 Imports

```python
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, lit, concat_ws, when, current_timestamp, md5, coalesce,
    date_format, dayofmonth, month, quarter, year, weekofyear,
    dayofweek, upper, trim, to_date
)
from pyspark.sql.window import Window
from pyspark.sql.functions import row_number
```

---

## 12.2 Create SparkSession

### Explanation

We start Spark with a clear app name.
If your environment supports Hive metastore, enable Hive support.

```python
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

spark.sparkContext.setLogLevel("WARN")
```

## Expected outcome

Spark session starts correctly and is ready to read Silver parquet files.

---

## 12.3 Define paths

### Explanation

Use Spark-friendly paths with forward slashes.

```python
silver_base_path = "/home/jovyan/work/data/data_lake/silver"
gold_base_path = "/home/jovyan/work/data/data_lake/gold"

silver_customer_path = f"{silver_base_path}/tbl_customer"
silver_transaction_path = f"{silver_base_path}/tbl_transaction"
silver_coin_path = f"{silver_base_path}/tbl_coin"

gold_dim_date_path = f"{gold_base_path}/dim_date"
gold_dim_customer_path = f"{gold_base_path}/dim_customer"
gold_dim_economic_path = f"{gold_base_path}/dim_economic"
gold_dim_coin_type_path = f"{gold_base_path}/dim_coin_type"
gold_dim_country_path = f"{gold_base_path}/dim_country"
gold_dim_food_preference_path = f"{gold_base_path}/dim_food_preference"
gold_dim_marital_status_path = f"{gold_base_path}/dim_marital_status"
```

---

## 12.4 Read Silver tables

### Explanation

We read the Silver parquet datasets that were created in previous labs.

```python
df_customer = spark.read.parquet(silver_customer_path)
df_transaction = spark.read.parquet(silver_transaction_path)
df_coin = spark.read.parquet(silver_coin_path)
```

### Quick validation

```python
print("tbl_customer count:", df_customer.count())
print("tbl_transaction count:", df_transaction.count())
print("tbl_coin count:", df_coin.count())

df_customer.show(5, truncate=False)
df_transaction.show(5, truncate=False)
df_coin.show(5, truncate=False)

df_customer.printSchema()
df_transaction.printSchema()
df_coin.printSchema()
```

---

## 12.5 Optional: create Gold database

### Explanation

If your Spark catalog is available, create a Gold database for table registration.

```python
spark.sql("""
CREATE DATABASE IF NOT EXISTS gold
LOCATION '/home/jovyan/work/data/data_lake/gold'
""")
```

---

## 12.6 Helper function for age group

### Explanation

Alredy done in Lab 6. But find here the function. This helps us enrich customer data into business-friendly segments.

```python
def age_group_expr(age_col):
    return (
        when(col(age_col).isNull(), lit("Unknown"))
        .when(col(age_col) < 25, lit("18-24"))
        .when((col(age_col) >= 25) & (col(age_col) <= 34), lit("25-34"))
        .when((col(age_col) >= 35) & (col(age_col) <= 44), lit("35-44"))
        .when((col(age_col) >= 45) & (col(age_col) <= 54), lit("45-54"))
        .otherwise(lit("55+"))
    )
```

---

## 12.7 Helper function for income band

```python
def income_band_expr(income_col):
    return (
        when(col(income_col).isNull(), lit("Unknown"))
        .when(col(income_col) < 15000, lit("Low Income"))
        .when((col(income_col) >= 15000) & (col(income_col) < 30000), lit("Lower Middle Income"))
        .when((col(income_col) >= 30000) & (col(income_col) < 60000), lit("Middle Income"))
        .when((col(income_col) >= 60000) & (col(income_col) < 100000), lit("Upper Middle Income"))
        .otherwise(lit("High Income"))
    )
```

---

## 12.8 Build `dim_date`

### Explanation

We need one conformed date dimension built from all dates in:

* transactions
* coin market observations

This ensures consistent time analysis for future fact tables.

### Assumption

You may need to adapt the source date column names depending on your Silver schema.
Below, we assume:

* transaction date column: `transaction_date`
* coin date column: `market_date`

If your column names differ, replace them accordingly.

```python
def build_dim_date(df_transaction, df_coin):
    tx_dates = (
        df_transaction
        .select(to_date(col("transaction_date")).alias("full_date"))
        .where(col("full_date").isNotNull())
        .distinct()
    )

    coin_dates = (
        df_coin
        .select(to_date(col("market_date")).alias("full_date"))
        .where(col("full_date").isNotNull())
        .distinct()
    )

    df_dates = tx_dates.union(coin_dates).distinct()

    dim_date = (
        df_dates
        .withColumn("date_sk", date_format(col("full_date"), "yyyyMMdd").cast("int"))
        .withColumn("day", dayofmonth(col("full_date")))
        .withColumn("month", month(col("full_date")))
        .withColumn("month_name", date_format(col("full_date"), "MMMM"))
        .withColumn("quarter", quarter(col("full_date")))
        .withColumn("year", year(col("full_date")))
        .withColumn("week_of_year", weekofyear(col("full_date")))
        .withColumn("day_of_week", date_format(col("full_date"), "EEEE"))
        .withColumn("is_weekend", dayofweek(col("full_date")).isin([1, 7]))
        .select(
            "date_sk", "full_date", "day", "month", "month_name",
            "quarter", "year", "week_of_year", "day_of_week", "is_weekend"
        )
        .orderBy("full_date")
    )

    return dim_date
```

### Build it

```python
dim_date = build_dim_date(df_transaction, df_coin)
dim_date.show(10, truncate=False)
dim_date.printSchema()
```

---

## 12.9 Build `dim_customer`

### Explanation

This dimension is one of the most important Gold outputs.
We enrich customer data with:

* full name
* age group
* SCD columns
* hash for change tracking

### Assumption

The Silver table contains columns such as:

* `customer_id`
* `gender`
* `age`
* `age_band`
* `has_children`
* `economic_social_status`
* `income_eur_year`
* `income_band`
* `country`
* `marital_status`
* `preferred_food`
* `email_missing_flag`

Adapt the names if your Silver schema differs.

```python
def build_dim_customer(df_customer):
    tracked_cols = [
        "gender",
        "age_band",
        "has_children",
        "economic_social_status",
        "income_band",
        "country",
        "marital_status",
        "preferred_food",
        "email_missing_flag"
    ]

    df_base = (
        df_customer
        .withColumn(
            "change_hash",
            md5(
                concat_ws(
                    "||",
                    *[coalesce(col(c).cast("string"), lit("")) for c in tracked_cols]
                )
            )
        )
        .withColumn("record_start_ts", current_timestamp())
        .withColumn("record_end_ts", lit(None).cast("timestamp"))
        .withColumn("is_current", lit(True))
    )

    window_spec = Window.orderBy("customer_id")

    dim_customer = (
        df_base
        .withColumn("customer_sk", row_number().over(window_spec))
        .select(
            "customer_sk",
            "customer_id",
            "gender",
            "age_band",
            "has_children",
            "economic_social_status",
            "income_band",
            "country",
            "marital_status",
            "preferred_food",
            "email_missing_flag",
            "record_start_ts",
            "record_end_ts",
            "is_current",
            "change_hash"
        )
    )

    return dim_customer
```

### Build it

```python
dim_customer = build_dim_customer(df_customer)
dim_customer.show(10, truncate=False)
dim_customer.printSchema()
```

---

## 12.9.b Build `sec_customer_identity`

### Explanation

This is a **restricted Gold data product**.

Unlike `dim_customer`, which is designed for analytics-safe consumption,  
`sec_customer_identity` stores direct personal identifiers and must only be used in controlled scenarios such as:

- identity resolution
- customer support lookup
- privacy-controlled operational analysis
- regulated reconciliation processes

This table **must not be used as the default customer dimension** for dashboards or open analytics.

Its source is:

`silver.tbl_customer_pii`

This means it inherits only the restricted identity attributes already separated in Silver.

---

### Suggested Columns

- `customer_identity_sk`
- `customer_id`
- `full_name`
- `name`
- `surname`
- `email`
- `email_domain`
- `restricted_flag`
- `pii_domain`
- `record_start_ts`
- `record_end_ts`
- `is_current`
- `change_hash`

---

### Notes

- `customer_identity_sk` = surrogate key for the restricted identity product  
- `customer_id` = natural key used to relate to `dim_customer`  
- `email_domain` = derived attribute useful for limited profiling  
- SCD columns are included for future historization  
- this table must be considered **restricted and access-controlled**

---

# Build Logic

```python
from pyspark.sql.functions import (
    col, lit, concat_ws, current_timestamp, md5, coalesce,
    lower, split, trim
)
from pyspark.sql.window import Window
from pyspark.sql.functions import row_number


def build_sec_customer_identity(df_customer_pii):

    tracked_cols = [
        "name",
        "surname",
        "email",
        "restricted_flag",
        "pii_domain"
    ]

    df_base = (
        df_customer_pii
        .withColumn("customer_id", trim(col("customer_id")))
        .withColumn("name", trim(col("name")))
        .withColumn("surname", trim(col("surname")))
        .withColumn("email", lower(trim(col("email"))))
        .withColumn("full_name", concat_ws(" ", col("name"), col("surname")))
        .withColumn("email_domain", split(col("email"), "@").getItem(1))
        .withColumn(
            "change_hash",
            md5(
                concat_ws(
                    "||",
                    *[coalesce(col(c).cast("string"), lit("")) for c in tracked_cols]
                )
            )
        )
        .withColumn("record_start_ts", current_timestamp())
        .withColumn("record_end_ts", lit(None).cast("timestamp"))
        .withColumn("is_current", lit(True))
    )

    window_spec = Window.orderBy("customer_id")

    sec_customer_identity = (
        df_base
        .withColumn("customer_identity_sk", row_number().over(window_spec))
        .select(
            "customer_identity_sk",
            "customer_id",
            "full_name",
            "name",
            "surname",
            "email",
            "email_domain",
            "restricted_flag",
            "pii_domain",
            "record_start_ts",
            "record_end_ts",
            "is_current",
            "change_hash"
        )
    )

    return sec_customer_identity
```

---

# Build the Table

```python
dim_sec_customer_identity = build_sec_customer_identity(df_customer_pii)

dim_sec_customer_identity.show(10, truncate=False)
dim_sec_customer_identity.printSchema()
```

---

# Write it to Gold

```python
sec_customer_identity_path = f"{gold_base_path}/sec_customer_identity"

dim_sec_customer_identity.write.mode("overwrite").parquet(sec_customer_identity_path)
```

---

# Register it in the Catalog

```python
spark.sql("CREATE DATABASE IF NOT EXISTS gold")

spark.sql("DROP TABLE IF EXISTS gold.sec_customer_identity")

spark.sql(f"""
CREATE TABLE gold.sec_customer_identity
USING PARQUET
LOCATION '{sec_customer_identity_path}'
""")
```

---

# Validate the Table

## Basic Inspection

```python
dim_sec_customer_identity.show(20, truncate=False)
dim_sec_customer_identity.printSchema()

print("sec_customer_identity count:", dim_sec_customer_identity.count())
```

---

## Duplicate Check on Customer Key

```python
dim_sec_customer_identity \
    .groupBy("customer_id") \
    .count() \
    .where(col("count") > 1) \
    .show()
```

---

## Null Check

```python
from pyspark.sql.functions import count, when

dim_sec_customer_identity.select(
    count(when(col("customer_id").isNull(), 1)).alias("null_customer_id"),
    count(when(col("email").isNull(), 1)).alias("null_email")
).show()
```

---

## Link Validation Against `dim_customer`

```python
dim_sec_customer_identity.select("customer_id").subtract(
    dim_customer.select("customer_id")
).show()
```

---

# Expected Outcome

* no duplicate `customer_id`
* direct identifiers present **only in this table**
* successful linkage to `dim_customer`

---

```
Silver
├── tbl_customer
└── tbl_customer_pii
│
▼
Gold
├── dim_customer
└── sec_customer_identity

```

---

## 12.10 Build `dim_economic`

### Explanation

This dimension separates economic classification from customer identity.
That makes it reusable and cleaner for the future star schema.

```python
def build_dim_economic(df_customer):
    df_economic = (
        df_customer
        .select(
            col("economic_social_status"),
            col("income_band")
        )
        .withColumn(
            "economic_description",
            concat_ws(" - ", col("economic_social_status"), col("income_band"))
        )
        .distinct()
    )

    window_spec = Window.orderBy("economic_social_status", "income_band")

    dim_economic = (
        df_economic
        .withColumn("economic_sk", row_number().over(window_spec))
        .select(
            "economic_sk",
            "economic_social_status",
            "income_band",
            "economic_description"
        )
    )

    return dim_economic
```

### Build it

```python
dim_economic = build_dim_economic(df_customer)
dim_economic.show(20, truncate=False)
dim_economic.printSchema()
```

---

## 12.11 Build `dim_coin_type`

### Explanation

This dimension maps coins into business-friendly categories.

### Assumption

We assume Silver coin data contains at least:

* `coin_symbol`
* `coin_name`

If your schema uses different names such as `symbol` and `name`, adapt accordingly.

```python
def build_dim_coin_type(df_coin):
    symbol_col = upper(trim(col("coin_symbol")))

    dim_coin = (
        df_coin
        .select(
            upper(trim(col("coin_symbol"))).alias("coin_symbol"),
            col("coin_name")
        )
        .distinct()
        .withColumn(
            "coin_type",
            when(symbol_col.isin("USDT", "USDC", "DAI", "TUSD", "BUSD"), lit("Stablecoins"))
            .when(symbol_col.isin("EUR", "USD", "GBP"), lit("FIAT"))
            .when(symbol_col.isin("UNI", "AAVE", "COMP", "MKR", "CRV"), lit("DeFi Tokens"))
            .when(symbol_col.isin("MANA", "SAND", "AXS", "ENJ"), lit("NFTs"))
            .when(symbol_col.isin("BTC", "LTC", "BCH", "XMR"), lit("Coins"))
            .when(symbol_col.isin("ETH", "BNB", "LINK", "XRP", "ADA", "SOL", "DOT", "AVAX"), lit("Tokens"))
            .otherwise(lit("Other"))
        )
        .withColumn(
            "classification_rule",
            when(col("coin_type") == "Stablecoins", lit("Matched stablecoin symbol list"))
            .when(col("coin_type") == "FIAT", lit("Matched fiat currency symbol list"))
            .when(col("coin_type") == "DeFi Tokens", lit("Matched DeFi token symbol list"))
            .when(col("coin_type") == "NFTs", lit("Matched NFT/metaverse token list"))
            .when(col("coin_type") == "Coins", lit("Matched native coin symbol list"))
            .when(col("coin_type") == "Tokens", lit("Matched general token symbol list"))
            .otherwise(lit("No rule matched"))
        )
    )

    window_spec = Window.orderBy("coin_symbol")

    dim_coin_type = (
        dim_coin
        .withColumn("coin_type_sk", row_number().over(window_spec))
        .select(
            "coin_type_sk",
            "coin_symbol",
            "coin_name",
            "coin_type",
            "classification_rule"
        )
    )

    return dim_coin_type
```

### Build it

```python
dim_coin_type = build_dim_coin_type(df_coin)
dim_coin_type.show(20, truncate=False)
dim_coin_type.printSchema()
```

---

## 12.12 Build `dim_country`

### Explanation

This is a conformed geography dimension derived from customers.

```python
def build_dim_country(df_customer):
    df_country = (
        df_customer
        .select(trim(col("country")).alias("country_name"))
        .where(col("country_name").isNotNull())
        .where(col("country_name") != "")
        .distinct()
    )

    window_spec = Window.orderBy("country_name")

    dim_country = (
        df_country
        .withColumn("country_sk", row_number().over(window_spec))
        .select("country_sk", "country_name")
    )

    return dim_country
```

### Build it

```python
dim_country = build_dim_country(df_customer)
dim_country.show(20, truncate=False)
dim_country.printSchema()
```

---

## 12.13 Build `dim_food_preference`

### Explanation

This dimension standardizes food preferences and adds a business description.

```python
def build_dim_food_preference(df_customer):
    df_food = (
        df_customer
        .select(trim(col("preferred_food")).alias("preferred_food"))
        .where(col("preferred_food").isNotNull())
        .where(col("preferred_food") != "")
        .distinct()
        .withColumn(
            "food_category_description",
            when(upper(col("preferred_food")).isin("VEGAN"), lit("Plant-based diet"))
            .when(upper(col("preferred_food")).isin("VEGETARIAN"), lit("Vegetarian diet"))
            .when(upper(col("preferred_food")).isin("PESCATARIAN"), lit("Fish-based preference"))
            .when(upper(col("preferred_food")).isin("OMNIVORE"), lit("Mixed diet"))
            .otherwise(lit("Other food preference"))
        )
    )

    window_spec = Window.orderBy("preferred_food")

    dim_food_preference = (
        df_food
        .withColumn("food_preference_sk", row_number().over(window_spec))
        .select(
            "food_preference_sk",
            "preferred_food",
            "food_category_description"
        )
    )

    return dim_food_preference
```

### Build it

```python
dim_food_preference = build_dim_food_preference(df_customer)
dim_food_preference.show(20, truncate=False)
dim_food_preference.printSchema()
```

---

## 12.14 Build `dim_marital_status`

### Explanation

This dimension standardizes marital status into reusable analytics labels.

```python
def build_dim_marital_status(df_customer):
    df_marital = (
        df_customer
        .select(trim(col("marital_status")).alias("marital_status"))
        .where(col("marital_status").isNotNull())
        .where(col("marital_status") != "")
        .distinct()
        .withColumn(
            "marital_status_description",
            when(upper(col("marital_status")).isin("SINGLE", "S"), lit("Single"))
            .when(upper(col("marital_status")).isin("MARRIED", "M"), lit("Married"))
            .when(upper(col("marital_status")).isin("DIVORCED", "D"), lit("Divorced"))
            .when(upper(col("marital_status")).isin("WIDOWED", "W"), lit("Widowed"))
            .otherwise(lit("Other"))
        )
    )

    window_spec = Window.orderBy("marital_status")

    dim_marital_status = (
        df_marital
        .withColumn("marital_status_sk", row_number().over(window_spec))
        .select(
            "marital_status_sk",
            "marital_status",
            "marital_status_description"
        )
    )

    return dim_marital_status
```

### Build it

```python
dim_marital_status = build_dim_marital_status(df_customer)
dim_marital_status.show(20, truncate=False)
dim_marital_status.printSchema()
```

---

## 12.15 Write outputs as parquet

### Explanation

Now we persist each dimension into the Gold layer.

```python
dim_date.write.mode("overwrite").parquet(gold_dim_date_path)
dim_customer.write.mode("overwrite").parquet(gold_dim_customer_path)
dim_economic.write.mode("overwrite").parquet(gold_dim_economic_path)
dim_coin_type.write.mode("overwrite").parquet(gold_dim_coin_type_path)
dim_country.write.mode("overwrite").parquet(gold_dim_country_path)
dim_food_preference.write.mode("overwrite").parquet(gold_dim_food_preference_path)
dim_marital_status.write.mode("overwrite").parquet(gold_dim_marital_status_path)
```

---

## 12.16 Register Gold tables

### Explanation

If your Spark SQL catalog is available, register the parquet outputs as Gold tables.

```python
spark.sql(f"""
CREATE TABLE IF NOT EXISTS gold.dim_date
USING PARQUET
LOCATION '{gold_dim_date_path}'
""")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS gold.dim_customer
USING PARQUET
LOCATION '{gold_dim_customer_path}'
""")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS gold.dim_economic
USING PARQUET
LOCATION '{gold_dim_economic_path}'
""")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS gold.dim_coin_type
USING PARQUET
LOCATION '{gold_dim_coin_type_path}'
""")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS gold.dim_country
USING PARQUET
LOCATION '{gold_dim_country_path}'
""")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS gold.dim_food_preference
USING PARQUET
LOCATION '{gold_dim_food_preference_path}'
""")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS gold.dim_marital_status
USING PARQUET
LOCATION '{gold_dim_marital_status_path}'
""")
```

### Optional refresh

```python
spark.sql("REFRESH TABLE gold.dim_date")
spark.sql("REFRESH TABLE gold.dim_customer")
spark.sql("REFRESH TABLE gold.dim_economic")
spark.sql("REFRESH TABLE gold.dim_coin_type")
spark.sql("REFRESH TABLE gold.dim_country")
spark.sql("REFRESH TABLE gold.dim_food_preference")
spark.sql("REFRESH TABLE gold.dim_marital_status")
```

---

# SECTION 13 — VALIDATION STEPS

Validation is critical.
Do not assume that because the notebook ran, the Gold layer is correct.

---

## Validate Silver inputs first

### Actions

```python
df_customer.count()
df_transaction.count()
df_coin.count()
```

### Expected checks

* counts greater than zero
* schema looks correct
* important columns exist
* no obvious corruption

### Must see

```python
df_customer.printSchema()
df_transaction.printSchema()
df_coin.printSchema()
```

---

## Validate `dim_date`

### Actions

```python
dim_date.show(10, truncate=False)
dim_date.printSchema()
print("dim_date count:", dim_date.count())
```

### Duplicate check

```python
from pyspark.sql.functions import count

dim_date.groupBy("date_sk").count().where(col("count") > 1).show()
```

### Null check

```python
dim_date.where(col("full_date").isNull()).show()
```

### Expected outcome

* one row per date
* no duplicate `date_sk`
* no null `full_date`

### Spark SQL validation

```python
spark.read.parquet(gold_dim_date_path).createOrReplaceTempView("vw_dim_date")

spark.sql("""
SELECT year, month, COUNT(*) AS days_in_month
FROM vw_dim_date
GROUP BY year, month
ORDER BY year, month
""").show()
```

---

## Validate `dim_customer`

### Actions

```python
dim_customer.show(10, truncate=False)
dim_customer.printSchema()
print("dim_customer count:", dim_customer.count())
```

### Duplicate natural key check

```python
dim_customer.groupBy("customer_id").count().where(col("count") > 1).show()
```

In this first simplified version, duplicates should normally not exist unless source data contains repeated customers.

### Null checks

```python
dim_customer.where(col("customer_sk").isNull()).show()
dim_customer.where(col("customer_id").isNull()).show()
```

### SCD field check

```python
dim_customer.select("customer_id", "record_start_ts", "record_end_ts", "is_current", "change_hash").show(10, truncate=False)
```

### Expected outcome

* `customer_sk` populated
* `change_hash` populated
* `record_start_ts` populated
* `is_current = true`
* `record_end_ts = null` in this simplified first version

---

## Validate `dim_economic`

### Actions

```python
dim_economic.show(20, truncate=False)
dim_economic.printSchema()
print("dim_economic count:", dim_economic.count())
```

### Duplicate check

```python
dim_economic.groupBy("economic_social_status", "income_band").count().where(col("count") > 1).show()
```

### Expected outcome

* conformed combinations
* readable economic descriptions

---

## Validate `dim_coin_type`

### Actions

```python
dim_coin_type.show(50, truncate=False)
dim_coin_type.printSchema()
print("dim_coin_type count:", dim_coin_type.count())
```

### Check unmatched classifications

```python
dim_coin_type.where(col("coin_type") == "Other").show(truncate=False)
```

### Expected outcome

* each coin symbol classified
* unmatched symbols explicitly assigned to `Other`
* `classification_rule` explains the mapping decision

### Spark SQL validation

```python
spark.read.parquet(gold_dim_coin_type_path).createOrReplaceTempView("vw_dim_coin_type")

spark.sql("""
SELECT coin_type, COUNT(*) AS total_assets
FROM vw_dim_coin_type
GROUP BY coin_type
ORDER BY total_assets DESC
""").show()
```

---

## Validate `dim_country`

### Actions

```python
dim_country.show(20, truncate=False)
dim_country.printSchema()
print("dim_country count:", dim_country.count())
```

### Duplicate check

```python
dim_country.groupBy("country_name").count().where(col("count") > 1).show()
```

### Expected outcome

* one row per country
* no duplicates
* no null or blank country values

---

## Validate `dim_food_preference`

### Actions

```python
dim_food_preference.show(20, truncate=False)
dim_food_preference.printSchema()
print("dim_food_preference count:", dim_food_preference.count())
```

### Duplicate check

```python
dim_food_preference.groupBy("preferred_food").count().where(col("count") > 1).show()
```

### Expected outcome

* standardized values
* descriptions populated

---

## Validate `dim_marital_status`

### Actions

```python
dim_marital_status.show(20, truncate=False)
dim_marital_status.printSchema()
print("dim_marital_status count:", dim_marital_status.count())
```

### Duplicate check

```python
dim_marital_status.groupBy("marital_status").count().where(col("count") > 1).show()
```

### Expected outcome

* one row per status
* clean descriptions

---

## Validate files exist in Gold

### Explanation

After writing parquet outputs, confirm the Gold folders exist.

Inside the container or notebook filesystem, verify that the directories are created under:

```text
/home/jovyan/work/data/data_lake/gold/
```

Expected folders:

* `dim_date`
* `dim_customer`
* `dim_economic`
* `dim_coin_type`
* `dim_country`
* `dim_food_preference`
* `dim_marital_status`

---

## Validate registered tables

If you registered the tables:

```python
spark.sql("SHOW TABLES IN gold").show(truncate=False)
```

And test them:

```python
spark.sql("SELECT * FROM gold.dim_customer LIMIT 10").show(truncate=False)
spark.sql("SELECT * FROM gold.dim_date LIMIT 10").show(truncate=False)
```

---

# SECTION 14 — EXPECTED GOLD FOLDER STRUCTURE

After a successful LAB 7, your Gold layer should look like this:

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

## Important note

The full Gold analytical model will later also include fact tables such as:

* `fact_transaction`
* `fact_coin_market`

Those are part of the Gold design, but their main implementation belongs to the next lab.

---

# SECTION 15 — BUSINESS INTERPRETATION

This section is very important because Gold exists for business use.

## 1. Customer segmentation

Using `dim_customer`, business users can analyze:

* customers by age group
* customers by gender
* customers by economic profile
* customers by current marital status
* customers by food preference
* customers by income level

Example dashboard questions:

* Which age group trades the most?
* Do high-income customers prefer specific asset types?
* Which customer segment has the highest activity?

---

## 2. Geographic analysis

Using `dim_country`, the business can analyze:

* customer distribution by country
* revenue or trading activity by geography
* market penetration by country

Example questions:

* Which countries have the most customers?
* Which countries generate the highest transaction volume?

---

## 3. Coin classification analysis

Using `dim_coin_type`, the business can study:

* interest in stablecoins vs tokens vs coins
* classification-based portfolio behavior
* category trends over time

Example questions:

* Are customers shifting from volatile assets to stablecoins?
* Which asset categories dominate the platform?

---

## 4. Food preference and customer behavior enrichment

Using `dim_food_preference`, the business can enrich segmentation.

This may seem unusual at first, but it is useful as an example of demographic or lifestyle analytics.

Example questions:

* Is there any behavioral difference across food preference groups?
* Do some lifestyle segments show different risk appetites?

---

## 5. Economic segmentation

Using `dim_economic`, business users can analyze customer activity by:

* economic class
* income band
* social-economic profile

Example questions:

* Which economic segment trades more frequently?
* Which segment holds the highest-value portfolios?

---

## 6. Time-based analysis

Using `dim_date`, dashboards can easily analyze:

* daily trends
* monthly trends
* quarterly trends
* yearly patterns
* weekday vs weekend activity

Example questions:

* Which months show peak trading activity?
* How does coin market behavior change by quarter?
* Are weekends quieter or more volatile?

---

# SECTION 16 — LAB WRAP-UP

In LAB 7, you transformed the ManTradeCoin platform from **Silver operational datasets** into a **Gold dimensional model foundation**.

You accomplished the following:

* reviewed the dependency on previous labs
* started the lab platform from Visual Studio Code using Docker Compose
* worked from existing Silver parquet tables
* understood why Gold is the business-facing analytics layer
* learned why dimensions are separated from facts in a star schema
* designed conformed, business-friendly dimensions
* introduced SCD Type 2 concepts for historical customer tracking
* used surrogate keys to prepare future fact joins
* enriched customer and classification data with derived attributes
* built and wrote these Gold dimensions:

  * `dim_date`
  * `dim_customer`
  * `dim_economic`
  * `dim_coin_type`
  * `dim_country`
  * `dim_food_preference`
  * `dim_marital_status`
* validated schemas, counts, duplicates, nulls, and Gold outputs

This is a major milestone because you now have the dimensional backbone needed for the Gold analytical model.

---

# SECTION 17 — NEXT SESSION

With the dimensions now prepared, the next logical step is to connect them to measurable business events and market observations.

**Next session: LAB 8 — ManTradeCoin: Gold Fact Table**