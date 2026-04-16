MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 8 — ManTradeCoin: Gold Fact Tables (Star Schema)

## Building `fact_customer_transaction` and `fact_crypto_market`

---

# 1. Lab Objective

In this lab you will build the **Gold fact layer** of the ManTradeCoin analytical platform using a **strict star schema design**.

You will use:

* **Silver datasets** produced in LAB 6
* **Gold dimensions** created in LAB 7
* **PySpark** inside the Docker Big Data lab environment

At the end of the lab you will create two **Gold fact tables**:

```
gold.fact_customer_transaction
gold.fact_crypto_market
```

These tables represent the **central measurable events of the business** and will be the foundation for analytics, dashboards, and machine learning.

---

# 2. Position of LAB 8 in the ManTradeCoin Architecture

The ManTradeCoin platform follows the **Medallion Architecture**.

```
LAB 5  → Bronze ingestion
LAB 6  → Silver trusted datasets
LAB 7  → Gold dimensions
LAB 8  → Gold fact tables
LAB 9  → Streaming ingestion & real-time processing
```

Layer responsibilities:

| Layer           | Purpose                     |
| --------------- | --------------------------- |
| Bronze          | Raw ingestion               |
| Silver          | Clean and standardized data |
| Gold Dimensions | Descriptive context         |
| Gold Facts      | Business measurable events  |

Facts sit **at the center of the star schema** and connect all business dimensions.

---

# 3. Star Schema Design

This lab enforces a **strict star schema**.

The fact tables must contain **foreign keys referencing all dimensions**.

## Gold Dimensions (from LAB 7)

```
gold.dim_date
gold.dim_customer
gold.dim_coin_type
gold.dim_economic
gold.dim_country
gold.dim_food_preference
gold.dim_marital_status
```

These dimensions represent the **business analytical context**.

---

# 4. Fact Tables to Build

Two fact tables will be implemented.

## 4.1 fact_customer_transaction

Represents **customer trading events**.

### Grain

```
1 row = 1 customer transaction
```

### Business meaning

Each row describes a buy or sell operation executed by a customer.

### Mandatory Foreign Keys (Star Schema)

These dimensions **must always exist in the fact table**.

```
date_sk
customer_sk
coin_type_sk
economic_sk
country_sk
food_preference_sk
marital_status_sk
```

These keys ensure that every transaction is analytically connected to the complete dimensional model.

### Measures

```
unit_price
quantity
gross_value
```

### Degenerate Dimensions

Stored directly in the fact table:

```
transaction_id
transaction_type
```

---

## 4.2 fact_crypto_market

Represents **historical market observations of crypto assets**.

### Grain

```
1 row = 1 coin per market date
```

### Foreign Keys

```
date_sk
coin_type_sk
```

### Measures

```
price_open
price_close
price_high
price_low
volume
daily_price_change
daily_price_change_pct
intraday_range
```

---

# 5. Inputs Required

## Silver datasets

Produced in LAB 6:

```
silver.tbl_customer
silver.tbl_transaction
silver.tbl_coin
```

## Gold dimensions

Produced in LAB 7:

```
gold.dim_date
gold.dim_customer
gold.dim_coin_type
gold.dim_economic
gold.dim_country
gold.dim_food_preference
gold.dim_marital_status
```

---

# 6. Target Output Structure

```
/home/jovyan/work/data/data_lake/
 └── gold/
      ├── dim_date
      ├── dim_customer
      ├── dim_coin_type
      ├── dim_economic
      ├── dim_country
      ├── dim_food_preference
      ├── dim_marital_status
      ├── fact_customer_transaction
      └── fact_crypto_market
```

---

# 7. Start the Environment

Open the repository in **Visual Studio Code**.

Start the lab environment:

```bash
docker compose up -d
```

Open **Jupyter**.

Create a new notebook:

```
notebooks/LAB_8_Gold_Facts.ipynb
```

---

# 8. Create Spark Session

```python
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("LAB_8_ManTradeCoin_Gold_Facts")
    .master("spark://spark-master:7077")
    .config("spark.sql.shuffle.partitions", "4")
    .config("spark.driver.memory", "2g")
    .config("spark.executor.memory", "2g")
    .enableHiveSupport()
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")
```

---

# 9. Define Paths

```python
silver_base = "/home/jovyan/work/data/data_lake/silver"
gold_base = "/home/jovyan/work/data/data_lake/gold"

customer_path = f"{silver_base}/tbl_customer"
transaction_path = f"{silver_base}/tbl_transaction"
coin_path = f"{silver_base}/tbl_coin"

dim_date_path = f"{gold_base}/dim_date"
dim_customer_path = f"{gold_base}/dim_customer"
dim_coin_type_path = f"{gold_base}/dim_coin_type"
dim_economic_path = f"{gold_base}/dim_economic"
dim_country_path = f"{gold_base}/dim_country"
dim_food_path = f"{gold_base}/dim_food_preference"
dim_marital_path = f"{gold_base}/dim_marital_status"

fact_customer_path = f"{gold_base}/fact_customer_transaction"
fact_market_path = f"{gold_base}/fact_crypto_market"
```

---

# 10. Read Silver Data

```python
df_customer = spark.read.parquet(customer_path)
df_transaction = spark.read.parquet(transaction_path)
df_coin = spark.read.parquet(coin_path)
```

---

# 11. Read Gold Dimensions

```python
dim_date = spark.read.parquet(dim_date_path)
dim_customer = spark.read.parquet(dim_customer_path)
dim_coin_type = spark.read.parquet(dim_coin_type_path)
dim_economic = spark.read.parquet(dim_economic_path)
dim_country = spark.read.parquet(dim_country_path)
dim_food = spark.read.parquet(dim_food_path)
dim_marital = spark.read.parquet(dim_marital_path)
```

---

# 12. Build fact_customer_transaction

```python
from pyspark.sql.functions import col, to_date, upper, trim

df_tx = (
    df_transaction
    .withColumn("transaction_date", to_date(col("transaction_date")))
    .withColumn("coin_code", upper(trim(col("coin_pair"))))
    .withColumn("gross_value", col("price") * col("quantity"))
)

fact_customer_transaction = (
    df_tx.alias("t")

    .join(dim_date.alias("d"),
          col("t.transaction_date") == col("d.full_date"),
          "left")

    .join(dim_customer.alias("c"),
          col("t.customer_id") == col("c.customer_id"),
          "left")

    .join(dim_coin_type.alias("ct"),
          col("t.coin_code") == col("ct.coin_symbol"),
          "left")

    .join(dim_economic.alias("e"),
          col("c.economic_social_status") == col("e.economic_social_status"),
          "left")

    .join(dim_country.alias("co"),
          col("c.country") == col("co.country_name"),
          "left")

    .join(dim_food.alias("f"),
          col("c.preferred_food") == col("f.preferred_food"),
          "left")

    .join(dim_marital.alias("ms"),
          col("c.marital_status") == col("ms.marital_status"),
          "left")

    .select(
        col("t.transaction_id"),
        col("t.transaction_type"),

        col("d.date_sk"),
        col("c.customer_sk"),
        col("ct.coin_type_sk"),
        col("e.economic_sk"),
        col("co.country_sk"),
        col("f.food_preference_sk"),
        col("ms.marital_status_sk"),

        col("t.price").alias("unit_price"),
        col("t.quantity"),
        col("t.gross_value")
    )
)
```

---

# 13. Build fact_crypto_market

```python
from pyspark.sql.functions import round, when, lit

df_coin_clean = (
    df_coin
    .withColumn("market_date", to_date(col("market_date")))
    .withColumn("coin_code", upper(trim(col("coin_symbol"))))
    .withColumn("daily_price_change",
                col("price_close") - col("price_open"))
    .withColumn(
        "daily_price_change_pct",
        when(col("price_open") != 0,
             round(((col("price_close") - col("price_open")) /
                    col("price_open")) * 100, 4))
        .otherwise(lit(None))
    )
    .withColumn("intraday_range",
                col("price_high") - col("price_low"))
)

fact_crypto_market = (
    df_coin_clean.alias("m")

    .join(dim_date.alias("d"),
          col("m.market_date") == col("d.full_date"),
          "left")

    .join(dim_coin_type.alias("ct"),
          col("m.coin_code") == col("ct.coin_symbol"),
          "left")

    .select(
        col("d.date_sk"),
        col("ct.coin_type_sk"),

        col("m.price_open"),
        col("m.price_close"),
        col("m.price_high"),
        col("m.price_low"),
        col("m.volume"),

        col("m.daily_price_change"),
        col("m.daily_price_change_pct"),
        col("m.intraday_range")
    )
)
```

---

# 14. Write Gold Fact Tables

```python
fact_customer_transaction.write.mode("overwrite").parquet(fact_customer_path)

fact_crypto_market.write.mode("overwrite").parquet(fact_market_path)
```

---

# 15. Register Tables

```python
spark.sql("CREATE DATABASE IF NOT EXISTS gold")

spark.sql("DROP TABLE IF EXISTS gold.fact_customer_transaction")
spark.sql(f"""
CREATE TABLE gold.fact_customer_transaction
USING PARQUET
LOCATION '{fact_customer_path}'
""")

spark.sql("DROP TABLE IF EXISTS gold.fact_crypto_market")
spark.sql(f"""
CREATE TABLE gold.fact_crypto_market
USING PARQUET
LOCATION '{fact_market_path}'
""")
```

---

# 16. Validation

Check record counts:

```python
fact_customer_transaction.count()
fact_crypto_market.count()
```

Check foreign keys:

```python
fact_customer_transaction.select(
    "date_sk",
    "customer_sk",
    "coin_type_sk",
    "economic_sk",
    "country_sk",
    "food_preference_sk",
    "marital_status_sk"
).show()
```

---

# 17. Common Mistakes

Students often make these mistakes:

* Using **natural keys instead of surrogate keys**
* Forgetting to normalize `coin_code`
* Creating duplicate transaction rows
* Ignoring null dimension keys
* Breaking the **fact grain**

Always remember:

```
Facts measure events.
Dimensions describe context.
```

---

# 18. Lab Outcome

After LAB 8, the ManTradeCoin platform now has:

```
Bronze
Silver
Gold Dimensions
Gold Fact Tables
```

The data platform is now ready for **analytics and real-time ingestion**.

---

# 19. Next Lab — LAB 9

## Streaming Transactions and Event-Driven Processing

LAB 9 will introduce **real-time data pipelines**.

Students will implement:

### 1. Streaming ingestion from a transaction producer

A **customer transaction producer** will continuously generate trading events.

Spark will consume the stream and process it in real time.

### 2. Event-driven batch ingestion

New trade files arriving in:

```
data/data_source/trades
```

will be automatically detected and processed.

This introduces the concept of:

```
event-driven batch ingestion
```

### 3. Concepts students will learn

* Streaming pipelines
* Event-driven data ingestion
* Real-time transaction processing
* Structured Streaming
* Continuous ingestion architectures
* Real-time fact table updates

---

# End of LAB 8

You now have a complete **Gold analytical model built using a strict star schema design**, ready to support both **batch analytics and real-time streaming pipelines** in the next lab.
