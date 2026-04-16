MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---
# LAB 8 — Part 4

# 20 Machine Learning Exercises You Can Do with the Gold Layer

---

# 1. Lab Objective

In this part of LAB 8, students will use the **Gold layer** to prepare and explore datasets for **Machine Learning**.

The purpose is to teach that a well-designed **Gold star schema** is not only useful for BI and reporting.

It is also the foundation for:

* feature engineering
* training datasets
* supervised learning
* unsupervised learning
* customer segmentation
* behavioral scoring
* anomaly detection
* time-series forecasting preparation

This lab focuses on **ML-oriented analytical preparation**, not on model deployment or performance optimization.

---

# 2. Gold Layer Available

Students will work with these Gold tables.

## Dimensions

```text
gold.dim_date
gold.dim_customer
gold.dim_coin_type
gold.dim_economic
gold.dim_country
gold.dim_food_preference
gold.dim_marital_status
```

## Facts

```text
gold.fact_customer_transaction
gold.fact_crypto_market
```

These are the analytical building blocks for all tasks in this lab section.

---

# 3. Scope Exclusions

This lab part does **not** include:

* performance tuning
* partitioning
* physical optimization
* cluster sizing
* production scoring architecture
* AI agents
* LLM integration

Those topics will be covered in later labs.

---

# 4. Suggested Execution Environment

Students may use:

* PySpark in Jupyter
* Spark SQL
* Spark MLlib
* pandas after extracting small samples if needed

Recommended approach:

* use **Spark SQL** to build features
* use **PySpark DataFrames** to validate them
* use **Spark MLlib** for simple modeling tasks

---

# 5. 20 ML-Focused Exercises with Examples

---

## Task 1 — Build a Customer Feature Table

## Goal

Create a reusable feature table with one row per customer.

## What to build

A table with aggregated behavioral features.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_feature_customer_core AS
SELECT
    customer_sk,
    COUNT(*) AS total_transactions,
    SUM(gross_value) AS total_traded_value,
    AVG(gross_value) AS avg_transaction_value,
    MIN(date_sk) AS first_date_sk,
    MAX(date_sk) AS last_date_sk,
    COUNT(DISTINCT coin_type_sk) AS distinct_coin_types
FROM gold.fact_customer_transaction
GROUP BY customer_sk;
```

## Test it

```sql
SELECT *
FROM gold.ml_feature_customer_core
LIMIT 20;
```

## Validation

Check that:

* there is one row per customer
* all metrics are numeric
* no customer appears more than once

---

## Task 2 — Create a Customer Activity Label

## Goal

Create a basic supervised learning label.

## What to build

A labeled table classifying customers as high or low activity.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_label_customer_activity AS
SELECT
    customer_sk,
    total_transactions,
    total_traded_value,
    CASE
        WHEN total_transactions >= 20 THEN 1
        ELSE 0
    END AS is_high_activity
FROM gold.ml_feature_customer_core;
```

## Test it

```sql
SELECT is_high_activity, COUNT(*) AS customers
FROM gold.ml_label_customer_activity
GROUP BY is_high_activity;
```

## Validation

Check that:

* labels are only `0` or `1`
* both classes exist if possible
* the distribution is reasonable

---

## Task 3 — Build a Customer Lifetime Value Dataset

## Goal

Prepare a dataset for predicting customer value.

## What to build

A table centered on lifetime value behavior.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_customer_ltv_dataset AS
SELECT
    c.customer_sk,
    co.country_name,
    e.economic_social_status,
    ms.marital_status,
    fp.preferred_food,
    f.total_transactions,
    f.total_traded_value,
    f.avg_transaction_value,
    f.distinct_coin_types
FROM gold.ml_feature_customer_core f
JOIN gold.dim_customer c
    ON f.customer_sk = c.customer_sk
JOIN gold.dim_country co
    ON c.country_sk = co.country_sk
JOIN gold.dim_economic e
    ON c.economic_sk = e.economic_sk
JOIN gold.dim_marital_status ms
    ON c.marital_status_sk = ms.marital_status_sk
JOIN gold.dim_food_preference fp
    ON c.food_preference_sk = fp.food_preference_sk;
```

## Test it

```sql
SELECT *
FROM gold.ml_customer_ltv_dataset
LIMIT 20;
```

## Validation

Check that:

* descriptive attributes are present
* target-like value columns exist
* one row exists per customer

---

## Task 4 — Build a Coin Popularity Dataset

## Goal

Create a dataset to analyze which assets attract more customer activity.

## What to build

A coin-centered feature table.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_feature_coin_popularity AS
SELECT
    coin_type_sk,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT customer_sk) AS total_customers,
    SUM(gross_value) AS total_traded_value,
    AVG(gross_value) AS avg_transaction_value
FROM gold.fact_customer_transaction
GROUP BY coin_type_sk;
```

## Test it

```sql
SELECT *
FROM gold.ml_feature_coin_popularity
LIMIT 20;
```

## Validation

Check that:

* one row exists per coin type
* customer counts are non-negative
* traded value is populated

---

## Task 5 — Build a Country Behavior Dataset

## Goal

Prepare a geographical ML-ready dataset.

## What to build

A country-level behavioral feature table.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_feature_country_behavior AS
SELECT
    country_sk,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT customer_sk) AS total_customers,
    SUM(gross_value) AS total_traded_value,
    AVG(gross_value) AS avg_transaction_value
FROM gold.fact_customer_transaction
GROUP BY country_sk;
```

## Test it

```sql
SELECT *
FROM gold.ml_feature_country_behavior
LIMIT 20;
```

## Validation

Check that:

* there is one row per country
* totals are not null
* it can support segmentation and comparison

---

## Task 6 — Create a Monthly Customer Activity Dataset

## Goal

Prepare a time-based customer activity dataset.

## What to build

A table with one row per customer per month.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_customer_monthly_activity AS
SELECT
    f.customer_sk,
    d.year,
    d.month,
    COUNT(*) AS total_transactions,
    SUM(f.gross_value) AS total_traded_value,
    AVG(f.gross_value) AS avg_transaction_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_date d
    ON f.date_sk = d.date_sk
GROUP BY f.customer_sk, d.year, d.month;
```

## Test it

```sql
SELECT *
FROM gold.ml_customer_monthly_activity
ORDER BY customer_sk, year, month
LIMIT 20;
```

## Validation

Check that:

* one row exists per customer-month
* time progression is clear
* it is suitable for trend-based ML tasks

---

## Task 7 — Create a Market Movement Dataset

## Goal

Prepare a feature table based on market behavior.

## What to build

A coin-date level market ML table.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_feature_market_movement AS
SELECT
    date_sk,
    coin_type_sk,
    price_open,
    price_close,
    price_high,
    price_low,
    volume,
    daily_price_change,
    daily_price_change_pct,
    intraday_range
FROM gold.fact_crypto_market;
```

## Test it

```sql
SELECT *
FROM gold.ml_feature_market_movement
LIMIT 20;
```

## Validation

Check that:

* one row exists per coin and date
* price fields are numeric
* derived market variables are present

---

## Task 8 — Build a Trading Response to Market Dataset

## Goal

Combine customer trading activity with market conditions.

## What to build

A cross-fact dataset for ML.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_customer_market_response AS
SELECT
    t.customer_sk,
    t.date_sk,
    t.coin_type_sk,
    COUNT(*) AS total_transactions,
    SUM(t.gross_value) AS total_traded_value,
    AVG(m.price_close) AS avg_price_close,
    AVG(m.daily_price_change_pct) AS avg_daily_change_pct,
    AVG(m.intraday_range) AS avg_intraday_range
FROM gold.fact_customer_transaction t
JOIN gold.fact_crypto_market m
    ON t.date_sk = m.date_sk
   AND t.coin_type_sk = m.coin_type_sk
GROUP BY t.customer_sk, t.date_sk, t.coin_type_sk;
```

## Test it

```sql
SELECT *
FROM gold.ml_customer_market_response
LIMIT 20;
```

## Validation

Check that:

* both facts are combined correctly
* market and transaction metrics appear together
* grain is customer-date-coin

---

## Task 9 — Build a Recency Dataset

## Goal

Create recency features for customer behavior.

## What to build

A recency-focused feature table.

## Example SQL

```sql
CREATE OR REPLACE VIEW gold.vw_ml_customer_recency AS
SELECT
    customer_sk,
    MAX(date_sk) AS last_date_sk,
    MIN(date_sk) AS first_date_sk,
    COUNT(*) AS total_transactions
FROM gold.fact_customer_transaction
GROUP BY customer_sk;
```

## Test it

```sql
SELECT *
FROM gold.vw_ml_customer_recency
LIMIT 20;
```

## Validation

Check that:

* each customer appears once
* `last_date_sk >= first_date_sk`
* it can support churn-style logic

---

## Task 10 — Create Frequency and Monetary Features

## Goal

Build classic behavioral ML features.

## What to build

Frequency and monetary variables.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_feature_rfm_base AS
SELECT
    customer_sk,
    COUNT(*) AS frequency,
    SUM(gross_value) AS monetary_value,
    AVG(gross_value) AS avg_monetary_value
FROM gold.fact_customer_transaction
GROUP BY customer_sk;
```

## Test it

```sql
SELECT *
FROM gold.ml_feature_rfm_base
LIMIT 20;
```

## Validation

Check that:

* one row exists per customer
* frequency and monetary values are meaningful
* values are ready for segmentation models

---

## Task 11 — Build a Churn-Risk Proxy Label

## Goal

Create a proxy label for churn-style analysis.

## What to build

A simple churn-like target using low recent activity.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_label_churn_proxy AS
SELECT
    customer_sk,
    frequency,
    monetary_value,
    CASE
        WHEN frequency <= 3 THEN 1
        ELSE 0
    END AS churn_risk_proxy
FROM gold.ml_feature_rfm_base;
```

## Test it

```sql
SELECT churn_risk_proxy, COUNT(*) AS customers
FROM gold.ml_label_churn_proxy
GROUP BY churn_risk_proxy;
```

## Validation

Check that:

* labels are binary
* the dataset is suitable for a first classification exercise
* students understand it is a proxy, not a real churn label

---

## Task 12 — Build a Customer Segmentation Dataset

## Goal

Create a dataset for clustering.

## What to build

A table with numeric features for unsupervised learning.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_cluster_customer_input AS
SELECT
    customer_sk,
    COUNT(*) AS total_transactions,
    SUM(gross_value) AS total_traded_value,
    AVG(gross_value) AS avg_transaction_value,
    COUNT(DISTINCT coin_type_sk) AS distinct_coin_types
FROM gold.fact_customer_transaction
GROUP BY customer_sk;
```

## Test it

```sql
SELECT *
FROM gold.ml_cluster_customer_input
LIMIT 20;
```

## Validation

Check that:

* the table is mostly numeric
* one row exists per customer
* it is suitable for K-Means-style clustering

---

## Task 13 — Run a Basic Customer Clustering Model

## Goal

Use Spark MLlib to segment customers.

## What to build

A simple clustering notebook.

## Example PySpark

```python
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.clustering import KMeans

df = spark.table("gold.ml_cluster_customer_input")

assembler = VectorAssembler(
    inputCols=[
        "total_transactions",
        "total_traded_value",
        "avg_transaction_value",
        "distinct_coin_types"
    ],
    outputCol="features"
)

df_features = assembler.transform(df)

kmeans = KMeans(k=3, seed=42, featuresCol="features", predictionCol="cluster_id")
model = kmeans.fit(df_features)

df_clustered = model.transform(df_features)

df_clustered.select("customer_sk", "cluster_id").show(20, truncate=False)
```

## Test it

Run the notebook cell.

## Validation

Check that:

* customers receive a cluster
* at least 2 or 3 clusters appear
* cluster assignment can be profiled later

---

## Task 14 — Build a Market Trend Classification Target

## Goal

Prepare a binary market direction label.

## What to build

A market classification table.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_label_market_direction AS
SELECT
    date_sk,
    coin_type_sk,
    price_open,
    price_close,
    volume,
    intraday_range,
    CASE
        WHEN price_close > price_open THEN 1
        ELSE 0
    END AS went_up
FROM gold.fact_crypto_market;
```

## Test it

```sql
SELECT went_up, COUNT(*) AS rows
FROM gold.ml_label_market_direction
GROUP BY went_up;
```

## Validation

Check that:

* the label is binary
* both classes appear if possible
* it can support simple classification

---

## Task 15 — Train a Basic Classification Model

## Goal

Train a model to predict market direction.

## What to build

A small Spark ML classification exercise.

## Example PySpark

```python
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.classification import LogisticRegression

df = spark.table("gold.ml_label_market_direction").dropna()

assembler = VectorAssembler(
    inputCols=["price_open", "volume", "intraday_range"],
    outputCol="features"
)

df_features = assembler.transform(df).select("features", "went_up")

train_df, test_df = df_features.randomSplit([0.8, 0.2], seed=42)

lr = LogisticRegression(labelCol="went_up", featuresCol="features")
model = lr.fit(train_df)

predictions = model.transform(test_df)
predictions.select("went_up", "prediction", "probability").show(20, truncate=False)
```

## Test it

Run the notebook cell.

## Validation

Check that:

* the model trains successfully
* predictions are generated
* students understand this is a simple baseline model

---

## Task 16 — Build a Regression Dataset for Price Prediction

## Goal

Prepare a dataset for regression.

## What to build

A market regression input table.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_regression_price_dataset AS
SELECT
    date_sk,
    coin_type_sk,
    price_open,
    price_high,
    price_low,
    volume,
    intraday_range,
    price_close AS target_price_close
FROM gold.fact_crypto_market;
```

## Test it

```sql
SELECT *
FROM gold.ml_regression_price_dataset
LIMIT 20;
```

## Validation

Check that:

* the target variable exists
* numerical predictors are available
* the table is suitable for a regression baseline

---

## Task 17 — Train a Basic Regression Model

## Goal

Predict closing price using simple market variables.

## What to build

A Spark ML linear regression exercise.

## Example PySpark

```python
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import LinearRegression

df = spark.table("gold.ml_regression_price_dataset").dropna()

assembler = VectorAssembler(
    inputCols=["price_open", "price_high", "price_low", "volume", "intraday_range"],
    outputCol="features"
)

df_features = assembler.transform(df).select("features", "target_price_close")

train_df, test_df = df_features.randomSplit([0.8, 0.2], seed=42)

lr = LinearRegression(labelCol="target_price_close", featuresCol="features")
model = lr.fit(train_df)

predictions = model.transform(test_df)
predictions.select("target_price_close", "prediction").show(20, truncate=False)
```

## Test it

Run the notebook cell.

## Validation

Check that:

* the model trains correctly
* predictions look numeric and reasonable
* students understand the regression workflow

---

## Task 18 — Build an Anomaly Detection Input Dataset

## Goal

Prepare a dataset to identify unusual customer activity.

## What to build

A customer behavior table for anomaly-style exploration.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_anomaly_customer_input AS
SELECT
    customer_sk,
    COUNT(*) AS total_transactions,
    SUM(gross_value) AS total_traded_value,
    AVG(gross_value) AS avg_transaction_value,
    MAX(gross_value) AS max_transaction_value,
    COUNT(DISTINCT date_sk) AS active_days
FROM gold.fact_customer_transaction
GROUP BY customer_sk;
```

## Test it

```sql
SELECT *
FROM gold.ml_anomaly_customer_input
LIMIT 20;
```

## Validation

Check that:

* one row exists per customer
* unusually large values can be identified
* the dataset is suitable for outlier analysis

---

## Task 19 — Build a Recommendation-Style Dataset

## Goal

Prepare a customer-coin interaction table.

## What to build

A dataset that can later support recommendation logic.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_customer_coin_interaction AS
SELECT
    customer_sk,
    coin_type_sk,
    COUNT(*) AS interaction_count,
    SUM(gross_value) AS interaction_value
FROM gold.fact_customer_transaction
GROUP BY customer_sk, coin_type_sk;
```

## Test it

```sql
SELECT *
FROM gold.ml_customer_coin_interaction
LIMIT 20;
```

## Validation

Check that:

* one row exists per customer-coin pair
* interaction counts are meaningful
* the table could support similarity or recommendation exercises later

---

## Task 20 — Build a Full ML Modeling Base Table

## Goal

Create a consolidated ML-ready customer dataset.

## What to build

A final wide modeling base table.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ml_customer_model_base AS
SELECT
    c.customer_sk,
    c.customer_id,
    co.country_name,
    e.economic_social_status,
    ms.marital_status,
    fp.preferred_food,
    f.total_transactions,
    f.total_traded_value,
    f.avg_transaction_value,
    f.distinct_coin_types,
    CASE
        WHEN f.total_transactions >= 20 THEN 1
        ELSE 0
    END AS is_high_activity
FROM gold.ml_feature_customer_core f
JOIN gold.dim_customer c
    ON f.customer_sk = c.customer_sk
JOIN gold.dim_country co
    ON c.country_sk = co.country_sk
JOIN gold.dim_economic e
    ON c.economic_sk = e.economic_sk
JOIN gold.dim_marital_status ms
    ON c.marital_status_sk = ms.marital_status_sk
JOIN gold.dim_food_preference fp
    ON c.food_preference_sk = fp.food_preference_sk;
```

## Test it

```sql
SELECT *
FROM gold.ml_customer_model_base
LIMIT 20;
```

## Validation

Check that:

* the table contains both features and label
* one row exists per customer
* it is ready for future ML experiments

---

# 6. Suggested Student Deliverable Format

For each task, students should provide:

* task name
* objective
* SQL or PySpark code
* screenshot of results
* short interpretation

Example:

```text
Task 13 — Basic Customer Clustering
Objective:
Segment customers into behavior groups using K-Means.

Result:
Customers were assigned to 3 clusters using transaction count, traded value, average transaction value, and distinct coin types.

Interpretation:
Some customers appear as high-value and high-diversity traders, while others are lower-activity users.
```

---

# 7. What Students Learn in This Lab Part

After completing these 20 ML exercises, students should understand that the Gold layer can support:

* supervised learning
* unsupervised learning
* classification
* regression
* anomaly detection
* customer segmentation
* feature engineering
* recommendation-style interaction modeling
* market behavior analysis

This is one of the key messages of modern data platforms:

```text
A strong Gold layer is not only for BI.
It is also the foundation for Machine Learning.
```

---

# 8. Connection with Future Labs

This lab part prepares the class for future work such as:

* model evaluation
* model retraining pipelines
* streaming feature updates
* real-time scoring
* advanced MLOps
* AI-driven applications

Those topics will come later.

This part focuses only on the **ML-ready usage of the Gold model**.

---

# End of LAB 8 — Part 4

At this point, students should see that the ManTradeCoin Gold layer is capable of supporting both:

* traditional analytics and BI
* Machine Learning preparation and experimentation