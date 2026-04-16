MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# 1. LAB 6 — ManTradeCoin: Silver Layer Engineering 
## Cleaning, Conformance and Integration

---

# 2. Objective of the Lab

In this lab, you will transform raw Bronze datasets into trusted Silver datasets using PySpark inside the Docker-based lab environment created in LAB 3.

By the end of this lab, you will be able to:

* read Bronze Parquet datasets from the data lake
* clean and standardize raw data
* apply schema and correct data types
* review and enforce data quality
* integrate related datasets
* register Silver tables in the catalog
* produce reusable Silver datasets for downstream Gold modeling

The final Silver outputs of this lab will be:

* `tbl_customer`
* `tbl_customer_pii`
* `tbl_transaction`
* `tbl_coin`

These tables will become the trusted foundation for the next lab, where we will build Gold dimensions and facts.


## Privacy Strategy in the Silver Layer

Silver transforms Bronze raw data into trusted analytical datasets.
This is also where data privacy policies are enforced.

Customer identity attributes such as:
- name
- surname
- email

are separated into a restricted table.

---

## Analytical Customer Table

Table:
silver.tbl_customer

Purpose:
Dataset safe for analytics.

Contains:
- generalized demographics
- segmentation attributes
- no direct identifiers

---

## Restricted Identity Table

Table:
silver.tbl_customer_pii

Purpose:
Lookup dataset containing identity information.

Contains:
- name
- surname
- email

Used only for identity resolution.

---

## Relationship Model

Both tables share the key customer_id

tbl_customer
     |
 customer_id
     |
tbl_customer_pii

---

# 3. Business and Architecture Context

ManTradeCoin is our simulated crypto trading platform. In previous labs, you ingested raw source data into the Bronze layer. That was necessary because enterprise platforms must preserve incoming data as close as possible to the source for traceability, recovery, and auditability.

Now we move to the next Medallion layer: Silver.

## What Bronze means in practice

Bronze is the raw landing layer.

In practice, Bronze means:

* data is stored as received from the source
* structure is preserved for traceability
* duplicates may still exist
* types may still be weak or inconsistent
* values may be incomplete or malformed
* naming may still reflect source-system conventions rather than enterprise conventions

Bronze is useful because it gives us a historical raw record. It is not yet the layer we trust for analysis.

## What Silver means in practice

Silver is the trusted engineering layer.

In practice, Silver means:

* schemas are defined and enforced
* data types are corrected
* records are cleaned
* invalid rows are filtered or flagged
* formats are standardized
* related datasets are aligned
* light enrichment is added where helpful
* data becomes reusable and reliable

## Why Silver exists

Silver exists because raw data is usually not safe enough to consume directly for analytics, dashboards, machine learning, or dimensional modeling.

If we tried to build Gold directly from Bronze, we would risk:

* duplicate customers
* malformed dates
* negative or impossible transaction values
* inconsistent country names
* broken joins between datasets
* low trust in downstream analytics

Silver solves this by turning raw ingested data into clean, conformed platform data.

## Why Silver is not just another copy of Bronze

Silver is not a copy. It is an engineered version of Bronze.

Bronze answers: “What arrived?”
Silver answers: “What can we trust and reuse?”

That distinction matters a lot in a real platform.

## Why trust, conformance, and consistency begin in Silver

This is the layer where the platform starts applying rules intentionally.

In Silver, we begin to create one consistent interpretation of the data, so that the same customer, the same coin, and the same country all mean the same thing everywhere downstream.

That is why Silver is the first layer of real trust.

---

# 4. What Students Already Have from LAB 3 and LAB 5

Before starting this lab, you already have:

## From LAB 3

A working Docker Compose-based Big Data lab environment with:

* Visual Studio Code
* Docker Compose
* Spark
* Jupyter
* the repository structure already available locally

## From LAB 5

A Bronze layer already created in:

```text
data/data_lake/bronze
```

Inside Bronze you already have:

* `customers`
* `transactions`
* `coins`

And inside `coins`, data is stored in multiple coin-specific folders.

This means LAB 6 does not start from CSV raw source files. It starts from Bronze Parquet datasets already prepared in the previous lab.

---

# 5. What Students Will Build in LAB 6

In this lab, you will build the Silver layer in:

```text
data/data_lake/silver
```

The expected final outputs are:

```text
data/data_lake/silver/tbl_customer
data/data_lake/silver/tbl_transaction
data/data_lake/silver/tbl_coin
```

## Purpose of each Silver table

### `tbl_customer`

A cleaned, standardized, typed customer master table built from Bronze customers.

### `tbl_customer_pii` 

is restricted and should only be used when identity resolution is explicitly needed


### `tbl_transaction`

A cleaned, standardized, typed transaction table built from Bronze transactions.

### `tbl_coin`

A unified historical coin market table created by merging all Bronze coin folders into one single Silver table.

---

# 6. Prerequisites

Before starting, make sure:

* Docker Desktop is running
* the LAB 3 environment is already available
* the base repository `mahg_bigdata_training_lab` is available locally
* Bronze data already exists in `data/data_lake/bronze`
* you understand basic Spark DataFrame operations from LAB 4
* you understand Bronze concepts from LAB 5

---

# 7. Folder and Repository Context

The repository we will use is:

```text
mahg_bigdata_training_lab
```

Relevant paths for this lab:

```text
mahg_bigdata_training_lab/
│
├── data/
│   └── data_lake/
│       ├── bronze/
│       │   ├── customers/
│       │   ├── transactions/
│       │   └── coins/
│       │       ├── BTC/
│       │       ├── ETH/
│       │       ├── ADA/
│       │       └── ...
│       │
│       └── silver/
│
├── notebooks/
│   └── LAB_6_Silver_Layer.ipynb
│
└── docker-compose.yml
```

## Why this step exists

Students need to understand where data comes from and where transformed outputs will be written.

## What problem it solves

Without a clear path structure, students often read from the wrong location or overwrite the wrong layer.

## What you should observe

You should clearly see Bronze as input and Silver as output.

## How to validate success

Confirm the Bronze folders exist before starting the transformation.

## Common mistakes

* confusing Bronze and Silver paths
* writing Silver outputs back into Bronze
* using incorrect relative paths inside Jupyter

---

# 8. Start the Environment in Visual Studio Code

Open the `mahg_bigdata_training_lab` repository in Visual Studio Code.

Then open the integrated terminal and run:

```bash
docker compose up -d
```

## Why this step exists

This starts the lab environment needed for Spark and Jupyter.

## What problem it solves

Without the containers running, you cannot open Jupyter or execute Spark jobs.

## What you should observe

You should see the containers starting successfully in detached mode.

## How to validate success

Run:

```bash
docker ps
```

You should see the lab containers running, including at least the Jupyter and Spark-related services.

## Common mistakes

* running the command in the wrong folder
* Docker Desktop not running
* port conflicts on the machine
* forgetting the `-d` flag and assuming the terminal is frozen

---

# 9. Open Jupyter Inside Docker

Once the environment is running, open Jupyter in your browser using the URL configured in your lab environment. In many setups this is:

```text
http://localhost:8888
```

Then open or create the notebook for LAB 6.

Suggested notebook name:

```text
notebooks/LAB_6_Silver_Layer.ipynb
```

## Why this step exists

Jupyter gives you an interactive environment to run PySpark step by step, inspect results, and validate transformations.

## What problem it solves

It makes the learning process observable. You can see schemas, row counts, bad records, and final outputs as you build them.

## What you should observe

The Jupyter home page should open, and you should be able to browse the repository folders.

## How to validate success

You can create or open a notebook and run a simple Python cell.

## Common mistakes

* using the wrong Jupyter URL
* opening a notebook outside the project structure
* forgetting to save the notebook inside the repository

---

# 10. Create or Open the Notebook/Script for LAB 6

Create a notebook named:

```text
LAB_6_Silver_Layer.ipynb
```

Or open it if it already exists.

Start by creating a Spark session.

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

spark
```

## Why this step exists

The Spark session is the entry point to reading, transforming, and writing data.

## What problem it solves

Without a Spark session, none of the PySpark operations in this lab can run.

## What you should observe

A Spark session object should be created successfully.

## How to validate success

The last line of the cell should display a SparkSession object without errors.

## Common mistakes

* forgetting `.getOrCreate()`
* syntax errors caused by missing backslashes
* not enabling Hive support when using catalog operations later

---

# 11. Read Bronze Data

Now read the Bronze datasets from the data lake.

```python
from pyspark.sql.functions import col, trim, lower, initcap, current_timestamp, lit, when, upper

bronze_base_path = "/home/jovyan/work/data/data_lake/bronze"
silver_base_path = "/home/jovyan/work/data/data_lake/silver"

df_bronze_customer = spark.read.parquet(f"{bronze_base_path}/customers")
df_bronze_customer_pii_metadata = spark.read.parquet(f"{bronze_base_path}/metadata/customer_pii_inventory/")
df_bronze_transaction = spark.read.parquet(f"{bronze_base_path}/transactions")
df_bronze_coin = spark.read.parquet(f"{bronze_base_path}/coins/*")

```

Display sample rows:

```python
df_bronze_customer.show(5, truncate=False)
df_bronze_transaction.show(5, truncate=False)
df_bronze_coin.show(5, truncate=False)
```

Print schemas:

```python
df_bronze_customer.printSchema()
df_bronze_transaction.printSchema()
df_bronze_coin.printSchema()
```

## Why this step exists

Before engineering Silver, you must understand what Bronze currently looks like.

## What problem it solves

It helps you detect:

* current column names
* current data types
* possible inconsistencies
* potential cleanup needs

## What you should observe

You should see the raw Bronze structure, including headers and likely plain types.

## How to validate success

All three DataFrames should load successfully and show data.

## Common mistakes

* using a path with backslashes instead of forward slashes inside the notebook
* forgetting `/*` for the coin folders
* reading from `silver` instead of `bronze`

---

# 12. Build Silver `tbl_customer`

Now we will engineer the customer dataset.

The main goals are:

* normalize column names
* standardize data types
* remove or flag invalid records
* clean and harmonize business attributes
* prepare a trusted reusable customer table

## 12.1 Inspect customer data

```python
df_bronze_customer.show(10, truncate=False)
df_bronze_customer.printSchema()
```

Check row count and nulls in key fields:

```python
from pyspark.sql.functions import col, count, when

df_bronze_customer.count()

df_bronze_customer.select(
    count(when(col("client_id").isNull(), 1)).alias("null_client_id"),
    count(when(col("email").isNull(), 1)).alias("null_email"),
    count(when(col("age").isNull(), 1)).alias("null_age")
).show()


```

## Why this step exists

We do this first to understand the current quality of the customer data.

## What problem it solves

It prevents blind transformation. Good engineering starts with observation.

## What you should observe

You should identify potential duplicates, missing values, and typing problems.

## How to validate success

You can clearly describe the initial condition of the customer data.

## Common mistakes

* skipping inspection and immediately transforming
* assuming all columns are already clean
* not checking business key quality first

---

## 12.2 Standardize customer column names

We will apply a lowercase `snake_case` naming convention.

Example of why this matters:

Bad names:

* `ClientID`
* `Client Id`
* `COUNTRY_NAME`

Standardized names:

* `customer_id`
* `country`
* `marital_status`

Now rename columns.

```python
df_customer = df_bronze_customer \
    .withColumnRenamed("client_id", "customer_id")

```

## Build Anonymized Customer Table

```python
df_customer_pii = (
    df_bronze_customer
    .withColumnRenamed("client_id","customer_id")
    .withColumn("name",initcap(trim(col("name"))))
    .withColumn("surname",initcap(trim(col("surname"))))
    .withColumn("email",lower(trim(col("email"))))
    .select(
        "customer_id",
        "name",
        "surname",
        "email",
        "record_source",
        "ingestion_timestamp",
        "source_file"
    )
    .dropDuplicates(["customer_id"])
    .withColumn("restricted_flag",lit(1))
    .withColumn("pii_domain",lit("customer_identity"))
)

```

If your Bronze file has more columns that need normalization, rename them here as needed.

## Why this step exists

Naming conventions are part of enterprise data quality.

## What problem it solves

Inconsistent names make SQL queries harder to write, confuse teams, and break downstream standards.

## What you should observe

Columns should become easier to read and more consistent.

## How to validate success

Run:

```python
df_customer.columns
```

## Common mistakes

* renaming only some columns and leaving mixed conventions
* using spaces or uppercase in Silver names
* forgetting that downstream Gold models will depend on consistent naming

---

## 12.3 Deduplicate customer records

If the same customer appears more than once, we should resolve that in Silver.

```python
from pyspark.sql.functions import count

df_customer.groupBy("customer_id").count().orderBy(col("count").desc()).show(10, truncate=False)
```

Remove duplicate customer records using the business key.

```python
df_customer = df_customer.dropDuplicates(["customer_id"])
```

## Why this step exists

A customer master table should not contain duplicate business keys unless you are intentionally modeling history differently.

## What problem it solves

Duplicate customers cause overcounting, broken joins, and unreliable dimensions later.

## What you should observe

The duplicate count should go down to one record per `customer_id`.

## How to validate success

```python
df_customer.groupBy("customer_id").count().filter(col("count") > 1).show()
```

This should return no rows.

## Common mistakes

* using `dropDuplicates()` with all columns instead of the business key
* removing duplicates before identifying the correct customer identifier
* keeping duplicates that differ only in formatting

---

## 12.4 Handle missing values in customer data

The strategy depends on the column.

Typical approach:

* mandatory keys: remove rows if null
* optional attributes: flag, standardize, or impute
* important descriptive fields: use controlled defaults if appropriate

Remove rows without `customer_id`.

```python
df_customer = df_customer.filter(col("customer_id").isNotNull())
```

Fill missing non-key descriptive attributes where appropriate.

```python
df_customer = df_customer.fillna({
    "country": "UNKNOWN",
    "marital_status": "UNKNOWN",
    "preferred_food": "UNKNOWN"
})
```

For email, you may prefer to flag rather than invent fake values.

```python
from pyspark.sql.functions import when

df_customer = df_customer.withColumn(
    "email_missing_flag",
    when(col("email").isNull(), 1).otherwise(0)
)
```

## Why this step exists

Missing values are common in source systems. Silver must decide how to handle them consistently.

## What problem it solves

It prevents unstable downstream logic and makes missingness explicit.

## What you should observe

Nulls in critical fields should be removed or handled intentionally.

## How to validate success

```python
df_customer.select(
    count(when(col("customer_id").isNull(), 1)).alias("null_customer_id"),
    count(when(col("country").isNull(), 1)).alias("null_country"),
    count(when(col("marital_status").isNull(), 1)).alias("null_marital_status")
).show()
```

## Common mistakes

* filling nulls in key fields instead of rejecting bad rows
* inventing business values without documenting the rule
* mixing null, empty string, and placeholder values inconsistently

---

## 12.5 Apply customer data types

Silver is where schema enforcement begins. Even if Bronze stored values with simple types, Silver must make them analytically correct.

Example casts:

* age: string to integer
* birth or registration dates: string to date
* timestamps: string to timestamp

```python
from pyspark.sql.functions import to_date, to_timestamp, trim, upper, initcap

df_customer = df_customer \
    .withColumn("age", col("age").cast("int"))
```

If you have date columns, cast them explicitly. Example:

```python
# Example only if a registration_date column exists
# df_customer = df_customer.withColumn("registration_date", to_date(col("registration_date"), "yyyy-MM-dd"))
```

## Why this step exists

Raw data types are often not sufficient for filtering, joining, aggregating, or Gold modeling.

## What problem it solves

It ensures downstream logic works correctly and prevents hidden type-related errors.

## What you should observe

The schema should now show correct numeric and date types.

## How to validate success

```python
df_customer.printSchema()
```

## Common mistakes

* assuming inferred Bronze types are already correct for Silver
* not checking failed casts
* using date casting without knowing the actual source format

---

## 12.6 Enforce customer data quality rules

Apply business rules such as:

* `customer_id` cannot be null
* `age` should be within a logical range
* important categorical fields should be standardized

Example age quality rule:

```python
df_customer = df_customer.filter(
    (col("age").isNull()) | ((col("age") >= 18) & (col("age") <= 100))
)
```

Standardize text categories:

```python
df_customer = df_customer \
    .withColumn("country", upper(trim(col("country")))) \
    .withColumn("marital_status", upper(trim(col("marital_status")))) \
    .withColumn("preferred_food", upper(trim(col("preferred_food")))) \
    .withColumn("name", initcap(trim(col("name")))) \
    .withColumn("surname", initcap(trim(col("surname"))))
```

## Why this step exists

Silver is where records become trustworthy enough for reuse.

## What problem it solves

It removes impossible data and standardizes categories that would otherwise fragment analysis.

## What you should observe

Cleaner values, fewer inconsistent variants, and improved attribute quality.

## How to validate success

```python
df_customer.select("country").distinct().orderBy("country").show(50, truncate=False)
df_customer.select("marital_status").distinct().orderBy("marital_status").show(50, truncate=False)
df_customer.select("preferred_food").distinct().orderBy("preferred_food").show(50, truncate=False)
```

## Common mistakes

* keeping variants like `Spain`, `SPAIN`, and `spain`
* applying aggressive filters without checking how many rows are removed
* changing business meaning while trying to standardize values

---

## 12.7 Define the expected Silver schema for customers

You can enforce an expected logical schema by selecting and ordering columns intentionally.

```python
customer_columns = [
    "customer_id",
    "name",
    "surname",
    "country",
    "gender",
    "age",
    "email",
    "marital_status",
    "preferred_food",
    "email_missing_flag"
]

df_customer = df_customer.select(*[c for c in customer_columns if c in df_customer.columns])
```

## Why this step exists

Schema enforcement is not just about casting. It is also about defining what the Silver table is supposed to contain.

## What problem it solves

It avoids carrying accidental Bronze-only columns into the trusted layer.

## What you should observe

A stable, intentional structure for the Silver customer table.

## How to validate success

```python
df_customer.printSchema()
df_customer.show(5, truncate=False)
```

## Common mistakes

* passing through all Bronze columns without design
* forgetting column order and semantic clarity
* mixing technical helper columns with unexplained business columns

---

## Remove Direct Identifiers

```python
df_customer = df_customer.drop(
"name",
"surname",
"email",
"age",
"income_eur_year"
)
```

## 12.8 Write Silver `tbl_customer`

```python
customer_silver_path = f"{silver_base_path}/tbl_customer"
customer_silver_pii_path = f"{silver_base_path}/tbl_customer_pii"

df_customer.write.mode("overwrite").parquet(customer_silver_path)
df_customer_pii.write.mode("overwrite").parquet(customer_silver_pii_path)

```

## Why this step exists

This persists the trusted customer dataset into the Silver layer.

## What problem it solves

It materializes the transformation so other processes and later labs can consume it.

## What you should observe

A folder should appear under `data/data_lake/silver/tbl_customer`.

## How to validate success

```python
df_customer_silver_check = spark.read.parquet(customer_silver_path)
df_customer_silver_check.count()
df_customer_silver_check.printSchema()
df_customer_silver_check.show(5, truncate=False)
```

## Common mistakes

* writing to the wrong path
* forgetting `overwrite` during repeated testing
* assuming the write succeeded without reading the result back

---

# 13. Build Silver `tbl_transaction`

Now we will engineer the transaction dataset.

The main goals are:

* clean transaction records
* enforce types
* standardize names and categories
* validate business rules
* prepare transactions for joining with customer and coin data

## 13.1 Inspect transaction data

```python
df_bronze_transaction.show(10, truncate=False)
df_bronze_transaction.printSchema()
```

Profile nulls and possible key issues:

```python
df_bronze_transaction.select(
    count(when(col("client_id").isNull(), 1)).alias("null_client_id"),
    count(when(col("price").isNull(), 1)).alias("null_price"),
    count(when(col("quantity").isNull(), 1)).alias("null_quantity")
).show()
```

## Why this step exists

You need to understand the raw state before applying rules.

## What problem it solves

It helps you identify what needs to be corrected instead of guessing.

## What you should observe

Missing keys, inconsistent names, weak types, or suspicious values.

## How to validate success

You can list the transformation needs before coding them.

## Common mistakes

* not checking schema and assuming numeric fields are already numeric
* ignoring date column quality before casting

---

## 13.2 Standardize transaction column names

Rename the transaction customer key to align with the customer table.

```python
df_transaction = df_bronze_transaction \
    .withColumnRenamed("client_id", "customer_id")
```

If your Bronze transaction file contains other names that should be standardized, rename them now.

## Why this step exists

Related tables should use consistent business key names in Silver.

## What problem it solves

It makes joins easier, improves readability, and enforces platform standards.

## What you should observe

The transaction table should now speak the same business language as the customer table.

## How to validate success

```python
df_transaction.columns
```

## Common mistakes

* keeping `client_id` in one table and `customer_id` in another
* normalizing names inconsistently across datasets

---

## 13.3 Remove duplicates in transactions

Depending on the source, transactions may contain duplicates.

If you have a natural transaction identifier, use it. If not, deduplicate carefully using a combination of fields.

Example using all columns as a first safety approach:

```python
df_transaction = df_transaction.dropDuplicates()
```

If your transaction dataset has a business transaction key, prefer that key.

## Why this step exists

Duplicate transactions can inflate amounts, volumes, and downstream KPIs.

## What problem it solves

It prevents overcounting and protects fact-building later.

## What you should observe

A cleaner transaction dataset with fewer repeated rows.

## How to validate success

Compare row counts before and after deduplication.

```python
df_bronze_transaction.count(), df_transaction.count()
```

## Common mistakes

* deduplicating on the wrong fields
* removing legitimate repeated events that are actually distinct transactions
* applying deduplication without understanding the business key

---

## 13.4 Handle missing values in transactions

Remove rows that cannot be trusted if core transaction fields are missing.

Example:

```python
required_transaction_fields = ["customer_id", "price", "quantity"]

for field in required_transaction_fields:
    df_transaction = df_transaction.filter(col(field).isNotNull())
```

Optional fields can be flagged or defaulted where appropriate.

## Why this step exists

Transactions without core data are usually unusable for trusted analytics.

## What problem it solves

It prevents invalid facts from entering downstream models.

## What you should observe

Nulls in core fields should drop significantly or disappear.

## How to validate success

```python
df_transaction.select(
    count(when(col("customer_id").isNull(), 1)).alias("null_customer_id"),
    count(when(col("price").isNull(), 1)).alias("null_price"),
    count(when(col("quantity").isNull(), 1)).alias("null_quantity")
).show()
```

## Common mistakes

* allowing null business keys into Silver
* filling numeric business metrics with arbitrary values like 0 without justification

---

## 13.5 Apply transaction data type corrections

Typical transaction corrections include:

* amount: string to decimal or double
* quantity: string to decimal or double
* transaction_date: string to date
* transaction_timestamp: string to timestamp

Example:

```python
from pyspark.sql.functions import to_date, to_timestamp

df_transaction = df_transaction \
    .withColumn("price", col("price").cast("double")) \
    .withColumn("quantity", col("quantity").cast("double"))
```

If a date column exists, cast it explicitly. Example:

```python
# Example only if transaction_date exists
# df_transaction = df_transaction.withColumn("transaction_date", to_date(col("transaction_date"), "yyyy-MM-dd"))
```

If a timestamp column exists:

```python
# Example only if transaction_timestamp exists
# df_transaction = df_transaction.withColumn("transaction_timestamp", to_timestamp(col("transaction_timestamp"), "yyyy-MM-dd HH:mm:ss"))
```

## Why this step exists

Transaction values must be typed correctly to support filtering, aggregation, and future fact modeling.

## What problem it solves

It prevents string-based calculations and incorrect comparisons.

## What you should observe

Numeric and temporal fields should become true analytical types.

## How to validate success

```python
df_transaction.printSchema()
```

## Common mistakes

* forgetting the source date format
* using double where decimal would be better in a finance-grade platform
* not checking rows where casting failed and produced nulls

---

## 13.6 Enforce transaction data quality rules

Apply quality rules such as:

* `customer_id` must not be null
* `amount` must be greater than 0
* `quantity` must be greater than 0
* transaction date must not be in the future unless justified
* prices or values must not be negative

Example:

```python
df_transaction = df_transaction.filter(col("price") > 0)
df_transaction = df_transaction.filter(col("quantity") > 0)
```

If you have a date column:

```python
# Example only if transaction_date exists
# from pyspark.sql.functions import current_date
# df_transaction = df_transaction.filter(col("transaction_date") <= current_date())
```

Standardize text-like attributes if present, such as transaction type.

```python
df_transaction = df_transaction.withColumn(
    "transaction_type",
    upper(trim(col("transaction_type")))
) if "transaction_type" in df_transaction.columns else df_transaction
```

## Why this step exists

Silver must reject values that are logically impossible or analytically dangerous.

## What problem it solves

It improves trust and protects Gold facts from corruption.

## What you should observe

A smaller but higher-quality transaction set.

## How to validate success

```python
df_transaction.filter(col("price") <= 0).count()
df_transaction.filter(col("quantity") <= 0).count()
```

These should return 0.

## Common mistakes

* filtering too aggressively without measuring impact
* assuming future dates are valid without business confirmation
* forgetting to standardize categorical transaction values

---

## 13.7 Referential integrity check against customers

A transaction should usually belong to a valid customer.

Check whether all transaction customers exist in the customer table.

```python
df_tx_without_customer = df_transaction.join(
    df_customer.select("customer_id"),
    on="customer_id",
    how="left_anti"
)

df_tx_without_customer.count()
```

Optionally remove orphan transactions:

```python
df_transaction = df_transaction.join(
    df_customer.select("customer_id"),
    on="customer_id",
    how="inner"
)
```

## Why this step exists

Referential integrity is a key trust rule in Silver.

## What problem it solves

It avoids facts linked to non-existent dimensions later.

## What you should observe

Ideally, orphan transactions should be zero or very low.

## How to validate success

```python
df_transaction.join(
    df_customer.select("customer_id"),
    on="customer_id",
    how="left_anti"
).count()
```

This should be 0 after enforcement.

## Common mistakes

* not validating relationships between tables
* keeping orphan records without documenting the reason
* assuming Bronze keys are always valid

---

## 13.8 Define the expected Silver schema for transactions

Select and order the intended Silver columns.

```python
transaction_columns = [c for c in [
    "customer_id",
    "trade_timestamp",
    "transaction_type",
    "coin_pair",
    "quantity",
    "price"
] if c in df_transaction.columns]

df_transaction = df_transaction.select(*transaction_columns)
```

## Why this step exists

Silver should be intentionally designed, not just passed through.

## What problem it solves

It avoids uncontrolled schema drift from Bronze into trusted layers.

## What you should observe

A clean, purposeful table structure.

## How to validate success

```python
df_transaction.printSchema()
df_transaction.show(5, truncate=False)
```

## Common mistakes

* allowing accidental or temporary columns into Silver
* not documenting the expected target structure

---

## 13.9 Write Silver `tbl_transaction`

```python
transaction_silver_path = f"{silver_base_path}/tbl_transaction"

df_transaction.write \
    .mode("overwrite") \
    .parquet(transaction_silver_path)
```

## Why this step exists

This persists the trusted transaction dataset for downstream reuse.

## What problem it solves

It creates the Silver materialization needed for Gold modeling later.

## What you should observe

A folder should appear under `data/data_lake/silver/tbl_transaction`.

## How to validate success

```python
df_transaction_silver_check = spark.read.parquet(transaction_silver_path)
df_transaction_silver_check.count()
df_transaction_silver_check.printSchema()
df_transaction_silver_check.show(5, truncate=False)
```

## Common mistakes

* writing to the wrong location
* not re-reading the data after writing
* assuming the write completed correctly without validation

---

# 14. Build Silver `tbl_coin`

Now we will build the unified coin table.

This is a very important Silver pattern because the Bronze coins are distributed across multiple folders, one for each coin, and Silver must conform them into one shared trusted dataset.

## 14.1 Inspect Bronze coin data

```python
df_bronze_coin.show(10, truncate=False)
df_bronze_coin.printSchema()
```

Check row count:

```python
df_bronze_coin.count()
```

Check distinct coin-related values if present:

```python
if "coin_code" in df_bronze_coin.columns:
    df_bronze_coin.select("coin_code").distinct().orderBy("coin_code").show(100, truncate=False)
```

## Why this step exists

You need to confirm that all coin folders have been merged into one DataFrame correctly.

## What problem it solves

It validates the multi-folder ingestion and helps you detect inconsistent structures.

## What you should observe

You should see one combined DataFrame representing multiple coins.

## How to validate success

Distinct coin values should show multiple coin identifiers.

## Common mistakes

* forgetting the wildcard path and loading only one coin
* not checking for schema inconsistencies between folders

---

## 14.2 Standardize coin column names

Apply the same Silver naming convention.

For example, if your Bronze columns vary, normalize them here.

```python
df_coin = df_bronze_coin
```

If needed, rename examples such as:

```python
# Example only if needed
# df_coin = df_coin.withColumnRenamed("Date", "market_date")
# df_coin = df_coin.withColumnRenamed("Open", "price_open")
# df_coin = df_coin.withColumnRenamed("Close", "price_close")
```

## Why this step exists

A unified table must also use unified naming.

## What problem it solves

It prevents each coin source from bringing inconsistent headers into the conformed layer.

## What you should observe

A consistent enterprise-friendly schema.

## How to validate success

```python
df_coin.columns
```

## Common mistakes

* leaving mixed source conventions in a supposedly unified table
* applying different naming logic than in customer and transaction tables

---

## 14.3 Deduplicate coin records

Depending on the source, there may be repeated market rows.

Use a natural business key if available, usually something like coin + market date.

Example:

```python
coin_key_candidates = [c for c in ["coin_code", "market_date"] if c in df_coin.columns]

if len(coin_key_candidates) == 2:
    df_coin = df_coin.dropDuplicates(coin_key_candidates)
else:
    df_coin = df_coin.dropDuplicates()
```

## Why this step exists

The unified coin table should not double-count historical market records.

## What problem it solves

It prevents duplicate time-series entries and broken downstream market facts.

## What you should observe

Fewer repeated rows if duplicates existed.

## How to validate success

```python
if all(c in df_coin.columns for c in ["coin_code", "market_date"]):
    df_coin.groupBy("coin_code", "market_date").count().filter(col("count") > 1).show()
```

## Common mistakes

* deduplicating on the wrong fields
* removing legitimate separate records by using too few keys

---

## 14.4 Handle missing values and corrupt records in coin data

Remove rows missing mandatory market identifiers or measures.

Example:

```python
mandatory_coin_fields = [c for c in ["coin_code", "market_date", "price_open", "price_close"] if c in df_coin.columns]

for field in mandatory_coin_fields:
    df_coin = df_coin.filter(col(field).isNotNull())
```

## Why this step exists

Market data without key identifiers or prices is not trustworthy.

## What problem it solves

It prevents incomplete or broken time-series records from entering Silver.

## What you should observe

Cleaner coin data with fewer unusable rows.

## How to validate success

```python
for field in mandatory_coin_fields:
    print(field, df_coin.filter(col(field).isNull()).count())
```

## Common mistakes

* keeping rows with missing core market values
* replacing missing prices with 0, which is usually misleading

---

## 14.5 Apply coin data type corrections

Typical coin corrections include:

* market date: string to date
* open/close/high/low prices: string to double or decimal
* volume: string to numeric

Example:

```python
df_coin = df_coin

if "price_open" in df_coin.columns:
    df_coin = df_coin.withColumn("price_open", col("price_open").cast("double"))

if "price_close" in df_coin.columns:
    df_coin = df_coin.withColumn("price_close", col("price_close").cast("double"))

if "market_date" in df_coin.columns:
    from pyspark.sql.functions import to_date
    df_coin = df_coin.withColumn("market_date", to_date(col("market_date"), "yyyy-MM-dd"))
```

## Why this step exists

Market data is heavily analytical. Strong typing is essential.

## What problem it solves

It enables time-series filtering, joins, comparisons, and future fact-building.

## What you should observe

Market fields should become numeric and dates should become real dates.

## How to validate success

```python
df_coin.printSchema()
```

## Common mistakes

* not knowing the real date format in the source
* leaving prices as strings
* ignoring cast failures that generate nulls

---

## 14.6 Enforce coin data quality rules

Examples of rules:

* coin code should not be null
* market date should not be null
* prices should not be negative
* market date should not be in the future unless explicitly justified

Example:

```python
if "price_open" in df_coin.columns:
    df_coin = df_coin.filter(col("price_open") >= 0)

if "price_close" in df_coin.columns:
    df_coin = df_coin.filter(col("price_close") >= 0)
```

Optional date rule:

```python
# Example only if appropriate
# from pyspark.sql.functions import current_date
# df_coin = df_coin.filter(col("market_date") <= current_date())
```

Standardize coin code formatting:

```python
if "coin_code" in df_coin.columns:
    df_coin = df_coin.withColumn("coin_code", upper(trim(col("coin_code"))))
```

## Why this step exists

A conformed market table must enforce basic numerical and identifier validity.

## What problem it solves

It removes impossible market values and improves cross-coin consistency.

## What you should observe

More reliable pricing and cleaner identifiers.

## How to validate success

```python
if "price_open" in df_coin.columns:
    print("negative_open_prices =", df_coin.filter(col("price_open") < 0).count())

if "price_close" in df_coin.columns:
    print("negative_close_prices =", df_coin.filter(col("price_close") < 0).count())
```

## Common mistakes

* allowing negative prices to continue downstream
* forgetting to standardize coin codes before joins

---

## 14.7 Light enrichment for coin data

Silver can include technical enrichment, not business KPIs.

Examples:

* standardized coin code
* cleaned date
* mapped code to canonical description using a lookup
* derived technical helper fields

Example of adding a technical helper field:

```python
from pyspark.sql.functions import lit

if "coin_code" in df_coin.columns:
    df_coin = df_coin.withColumn("coin_source_system", lit("BRONZE_UNIFIED"))
```

## Why this step exists

Light enrichment makes downstream processing easier without crossing into Gold business modeling.

## What problem it solves

It improves technical consistency and traceability.

## What you should observe

Useful helper fields, not business measures.

## How to validate success

```python
df_coin.show(5, truncate=False)
```

## Common mistakes

* calculating business KPIs in Silver
* turning Silver into Gold prematurely

---

## 14.8 Define the expected Silver schema for coins

Select and order the intended columns.

```python
coin_columns = [c for c in [
    "coin_code",
    "coin_name",
    "market_date",
    "price_open",
    "price_close",
    "price_high",
    "price_low",
    "volume",
    "coin_source_system"
] if c in df_coin.columns]

df_coin = df_coin.select(*coin_columns)
```

## Why this step exists

A conformed coin table must have a deliberate structure.

## What problem it solves

It prevents schema drift and keeps only useful trusted fields.

## What you should observe

A clean, stable, unified coin structure.

## How to validate success

```python
df_coin.printSchema()
df_coin.show(5, truncate=False)
```

## Common mistakes

* keeping every Bronze artifact column
* not documenting which schema Silver intends to expose

---

## 14.9 Write Silver `tbl_coin`

```python
coin_silver_path = f"{silver_base_path}/tbl_coin"

df_coin.write \
    .mode("overwrite") \
    .parquet(coin_silver_path)
```

## Why this step exists

This materializes the conformed unified market dataset.

## What problem it solves

It creates the single reusable Silver coin table that later Gold processes can consume.

## What you should observe

A folder should appear under `data/data_lake/silver/tbl_coin`.

## How to validate success

```python
df_coin_silver_check = spark.read.parquet(coin_silver_path)
df_coin_silver_check.count()
df_coin_silver_check.printSchema()
df_coin_silver_check.show(5, truncate=False)
```

## Common mistakes

* forgetting to read back the final table
* assuming the folder write automatically means the schema is correct

---

# 15. Register Silver Catalog/Database/Tables

Now that the Silver Parquet outputs exist, register them in the Spark catalog.

## 15.1 Create the Silver database

```python
spark.sql("CREATE DATABASE IF NOT EXISTS silver")
spark.sql("SHOW DATABASES").show(truncate=False)
```

## Why this step exists

The catalog makes the Silver layer queryable using SQL and gives it a formal logical structure.

## What problem it solves

Without registration, the data exists physically but is less discoverable and less convenient to query.

## What you should observe

A `silver` database should appear in the catalog.

## How to validate success

`SHOW DATABASES` should include `silver`.

## Common mistakes

* forgetting to create the database before creating tables
* confusing folder paths with catalog objects

---

## 15.2 Register `silver.tbl_customer`

```python
spark.sql("DROP TABLE IF EXISTS silver.tbl_customer")

spark.sql(f"""
CREATE TABLE silver.tbl_customer
USING PARQUET
LOCATION '{customer_silver_path}'
""")

spark.sql("DROP TABLE IF EXISTS silver.tbl_customer_pii")

spark.sql(f'''
CREATE TABLE silver.tbl_customer_pii
USING PARQUET
LOCATION '{customer_silver_pii_path}'
''')

```

Validate:

```python
spark.sql("SELECT * FROM silver.tbl_customer LIMIT 10").show(truncate=False)
spark.sql("DESCRIBE silver.tbl_customer").show(truncate=False)
```

---

## Privacy Validation

Verify anonymized table:

```python
spark.read.parquet(customer_silver_path).columns
```

Verify restricted identity table:

```python
spark.read.parquet(customer_silver_pii_path).show(5)
```

## Why this step exists

It exposes the physical Silver customer table as a SQL object.

## What problem it solves

It makes the table easier to explore, query, and reuse.

## What you should observe

The table should be queryable immediately.

## How to validate success

Both `SELECT` and `DESCRIBE` should work.

## Common mistakes

* wrong location path
* not dropping a previous incorrect registration during testing

---

## 15.3 Register `silver.tbl_transaction`

```python
spark.sql("DROP TABLE IF EXISTS silver.tbl_transaction")

spark.sql(f"""
CREATE TABLE silver.tbl_transaction
USING PARQUET
LOCATION '{transaction_silver_path}'
""")
```

Validate:

```python
spark.sql("SELECT * FROM silver.tbl_transaction LIMIT 10").show(truncate=False)
spark.sql("DESCRIBE silver.tbl_transaction").show(truncate=False)
```

## Why this step exists

It makes transaction data discoverable and queryable as a formal Silver table.

## What problem it solves

It prepares the dataset for SQL-based validation and Gold modeling.

## What you should observe

The table should appear and be queryable in SQL.

## How to validate success

Run the validation queries successfully.

## Common mistakes

* pointing the table to the wrong physical location
* forgetting the `silver.` prefix in the logical table name

---

## 15.4 Register `silver.tbl_coin`

```python
spark.sql("DROP TABLE IF EXISTS silver.tbl_coin")

spark.sql(f"""
CREATE TABLE silver.tbl_coin
USING PARQUET
LOCATION '{coin_silver_path}'
""")
```

Validate:

```python
spark.sql("SELECT * FROM silver.tbl_coin LIMIT 10").show(truncate=False)
spark.sql("DESCRIBE silver.tbl_coin").show(truncate=False)
```

## Why this step exists

It formally exposes the unified Silver coin table.

## What problem it solves

It allows easy SQL access for future Gold market fact development.

## What you should observe

The coin table should be available through the `silver` database.

## How to validate success

`SELECT` and `DESCRIBE` should work correctly.

## Common mistakes

* registering before writing the Parquet output
* confusing Bronze coin folders with the final Silver unified coin path

---

# 16. Validate Silver Outputs

This is one of the most important sections of the lab. Writing the tables is not enough. You must validate them.

## 16.1 Validate row counts

```python
print("tbl_customer count =", spark.read.parquet(customer_silver_path).count())
print("tbl_transaction count =", spark.read.parquet(transaction_silver_path).count())
print("tbl_coin count =", spark.read.parquet(coin_silver_path).count())
```

## Why this step exists

You need to confirm that outputs were written and contain data.

## What problem it solves

It catches empty writes and incorrect filtering.

## What you should observe

Counts should be greater than zero, unless the data itself was empty.

## How to validate success

All counts should be reasonable and consistent with your expectations after cleaning.

## Common mistakes

* assuming non-empty input means non-empty output
* not checking whether excessive filters removed too many rows

---

## 16.2 Validate schemas

```python
spark.read.parquet(customer_silver_path).printSchema()
spark.read.parquet(transaction_silver_path).printSchema()
spark.read.parquet(coin_silver_path).printSchema()
```

## Why this step exists

Silver is defined by trust, and trust requires stable, intentional schema.

## What problem it solves

It catches cases where fields stayed as strings or were dropped accidentally.

## What you should observe

Correct types and clean naming.

## How to validate success

You should see integer, double, date, and timestamp fields where appropriate instead of weak strings everywhere.

## Common mistakes

* validating only data rows but not schema
* forgetting that failed casts may quietly become null

---

## 16.3 Validate uniqueness rules

Customer uniqueness:

```python
spark.sql("""
SELECT customer_id, COUNT(*) AS row_count
FROM silver.tbl_customer
GROUP BY customer_id
HAVING COUNT(*) > 1
""").show(truncate=False)
```

Coin uniqueness by coin and date, if those columns exist:

```python
if all(col_name in spark.table("silver.tbl_coin").columns for col_name in ["coin_code", "market_date"]):
    spark.sql("""
    SELECT coin_code, market_date, COUNT(*) AS row_count
    FROM silver.tbl_coin
    GROUP BY coin_code, market_date
    HAVING COUNT(*) > 1
    """).show(truncate=False)
```

## Why this step exists

Uniqueness constraints are a core trust rule.

## What problem it solves

It identifies duplicates that would damage dimensions and facts.

## What you should observe

Ideally, no duplicate rows for the expected business keys.

## How to validate success

These queries should return no rows.

## Common mistakes

* not defining the correct business key for uniqueness
* assuming deduplication worked without checking

---

## 16.4 Validate referential integrity

Check that all transaction customers exist in the customer table.

```python
spark.sql("""
SELECT COUNT(*) AS orphan_transaction_rows
FROM silver.tbl_transaction t
LEFT JOIN silver.tbl_customer c
    ON t.customer_id = c.customer_id
WHERE c.customer_id IS NULL
""").show()
```

## Why this step exists

Referential integrity is necessary before Gold fact/dimension modeling.

## What problem it solves

It prevents facts linked to missing dimensions.

## What you should observe

Ideally, zero orphan rows.

## How to validate success

The orphan count should be 0, or you should explain and document exceptions.

## Common mistakes

* not checking inter-table consistency
* allowing orphan data into trusted layers without justification

---

## 16.5 Validate business rule ranges

Transaction values:

```python
spark.sql("""
SELECT COUNT(*) AS invalid_price_rows
FROM silver.tbl_transaction
WHERE price <= 0
""").show()

spark.sql("""
SELECT COUNT(*) AS invalid_quantity_rows
FROM silver.tbl_transaction
WHERE quantity <= 0
""").show()
```

Customer age:

```python
if "age" in spark.table("silver.tbl_customer").columns:
    spark.sql("""
    SELECT COUNT(*) AS invalid_age_rows
    FROM silver.tbl_customer
    WHERE age IS NOT NULL AND (age < 18 OR age > 100)
    """).show()
```

Coin prices:

```python
tbl_coin_columns = spark.table("silver.tbl_coin").columns

if "price_open" in tbl_coin_columns:
    spark.sql("""
    SELECT COUNT(*) AS negative_open_price_rows
    FROM silver.tbl_coin
    WHERE price_open < 0
    """).show()

if "price_close" in tbl_coin_columns:
    spark.sql("""
    SELECT COUNT(*) AS negative_close_price_rows
    FROM silver.tbl_coin
    WHERE price_close < 0
    """).show()
```

## Why this step exists

Business validation turns technical cleaning into meaningful trust.

## What problem it solves

It catches logically impossible values that pure typing alone cannot detect.

## What you should observe

Invalid row counts should be zero after enforcement.

## How to validate success

Each validation query should return 0 invalid rows.

## Common mistakes

* confusing type correctness with business correctness
* leaving impossible values in Silver because they “technically loaded”

---

## 16.6 Validate SQL access through the catalog

```python
spark.sql("SHOW TABLES IN silver").show(truncate=False)

spark.sql("""
SELECT customer_id, country, marital_status
FROM silver.tbl_customer
LIMIT 10
""").show(truncate=False)

spark.sql("""
SELECT customer_id, price, quantity
FROM silver.tbl_transaction
LIMIT 10
""").show(truncate=False)

spark.sql("""
SELECT *
FROM silver.tbl_coin
LIMIT 10
""").show(truncate=False)
```

## Why this step exists

Catalog registration is only useful if tables are actually queryable.

## What problem it solves

It confirms both physical storage and logical metadata are aligned.

## What you should observe

All three Silver tables should appear and return rows.

## How to validate success

`SHOW TABLES` and `SELECT` queries should work.

## Common mistakes

* creating the Parquet folder correctly but registering the wrong location
* forgetting to refresh table registration after path changes

---

# 17. Common Mistakes and Troubleshooting

Here are the most common problems students encounter in LAB 6.

## Mistake 1: Reading only one coin folder instead of all coins

### Symptom

`tbl_coin` contains only one coin.

### Cause

The Bronze coin path did not use the wildcard.

### Fix

Use:

```python
spark.read.parquet("data/data_lake/bronze/coins/*")
```

---

## Mistake 2: Keeping inconsistent business key names

### Symptom

Joins between customers and transactions fail or are harder to write.

### Cause

One table uses `client_id` and another uses `customer_id`.

### Fix

Standardize business key names in Silver.

---

## Mistake 3: Assuming Bronze types are good enough

### Symptom

Aggregations behave strangely or fail, especially on numeric and date fields.

### Cause

Fields remained as strings.

### Fix

Explicitly cast important fields in Silver.

---

## Mistake 4: Applying cleaning rules without measuring impact

### Symptom

Too many rows disappear unexpectedly.

### Cause

Aggressive filters were applied without comparing counts before and after.

### Fix

Always validate row counts after major cleaning steps.

---

## Mistake 5: Writing to the wrong layer

### Symptom

Silver outputs overwrite Bronze or are written into the wrong folder.

### Cause

Path confusion.

### Fix

Keep Bronze read paths and Silver write paths clearly separated.

---

## Mistake 6: Registering catalog tables before writing the Parquet output

### Symptom

SQL queries fail or return no data.

### Cause

The logical table points to a path that does not exist yet or is incomplete.

### Fix

Always write the Parquet data first, then register the table.

---

## Mistake 7: Ignoring referential integrity

### Symptom

Gold modeling later fails or creates orphan facts.

### Cause

Transactions referencing non-existent customers were left in Silver.

### Fix

Validate and enforce referential integrity in Silver.

---

## Mistake 8: Mixing Silver and Gold responsibilities

### Symptom

Students start calculating business KPIs or star schemas in LAB 6.

### Cause

Confusion between technical enrichment and business modeling.

### Fix

Remember:

* Silver = cleaned, conformed, trusted data
* Gold = dimensions, facts, KPIs, analytics-ready models

---

# 18. What Students Achieved

By completing LAB 6, you achieved something very important: you moved from raw ingestion to trusted platform data.

You learned how to:

* read Bronze Parquet datasets
* inspect raw schemas and data quality
* standardize names using enterprise conventions
* correct data types
* deduplicate records
* handle missing values
* enforce business and quality rules
* unify multi-folder coin data into one conformed table
* join and validate related datasets
* write trusted Silver Parquet outputs
* register Silver tables in the catalog
* validate the final Silver layer using Spark SQL

This is real data engineering work.

You did not just move files. You improved trust, consistency, and reusability.

---

# 19. Closing Message

Excellent work.

In this lab, you built the Silver layer of the ManTradeCoin platform, and that is where the platform starts becoming truly useful.

Bronze preserves reality as it arrived.
Silver transforms that reality into something the business can begin to trust.

That trust comes from cleaning, schema enforcement, typing, conformance, validation, and integration.

These are the foundations of every serious enterprise data platform.

---

# 20. Next Session: LAB 7 — ManTradeCoin: Gold dimensions Table

In the next lab, we will use the trusted Silver layer to build dimensional structures for analytics.

By creating the Gold layer, including dimension-oriented structures that support analytics, reporting, and future facts.

Silver gave us trusted reusable data.
Gold will turn that data into analytical models.

That is the next big step in the ManTradeCoin journey.
