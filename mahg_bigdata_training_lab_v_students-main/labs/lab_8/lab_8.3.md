MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---
# LAB 8 — Part 3

# 20 Practical Exercises with the Gold Layer

---

# 1. Lab Objective

In this part of LAB 8, students will use the **Gold layer** to perform real analytical work.

The goal is to move from:

```text
data modeling
```

to:

```text
business usage of the star schema
```

Students will work with these Gold tables:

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

This lab does **not** include:

* performance tuning
* partitioning
* clustering
* storage optimization

Those topics will be covered in another lab.

---

# 2. Assumptions

This lab assumes:

* LAB 8 Part 1 already created the Gold facts
* LAB 8 Part 2 already exposed Gold through Spark Thrift Server
* students can run SQL using:

  * Spark SQL
  * Beeline
  * DBeaver
  * Power BI
  * Jupyter with `spark.sql()`

---

# 3. Exercise Format

Each exercise includes:

* **Task**
* **Goal**
* **Example SQL**
* **Validation**

Students may create either:

* a **view**
* a **table**
* or run the SQL directly

---

# Task 1 — Build KPI Metrics

## Goal

Create a simple executive KPI dataset from the Gold layer.

## What to build

A view with:

* total transactions
* total traded value
* average gross value
* total active customers

## Example SQL

```sql
CREATE OR REPLACE VIEW gold.vw_kpi_overview AS
SELECT
    COUNT(*) AS total_transactions,
    SUM(gross_value) AS total_traded_value,
    AVG(gross_value) AS avg_transaction_value,
    COUNT(DISTINCT customer_sk) AS total_active_customers
FROM gold.fact_customer_transaction;
```

## Test it

```sql
SELECT * FROM gold.vw_kpi_overview;
```

## Validation

Check that:

* the view returns exactly **1 row**
* `total_transactions` is greater than 0
* `total_active_customers` is greater than 0

---

# Task 2 — Create an Aggregated Data Mart

## Goal

Create a monthly transaction mart.

## What to build

A table with monthly transaction metrics.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.mart_monthly_transaction AS
SELECT
    d.year,
    d.month,
    COUNT(*) AS total_transactions,
    SUM(f.gross_value) AS total_gross_value,
    AVG(f.gross_value) AS avg_gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_date d
    ON f.date_sk = d.date_sk
GROUP BY d.year, d.month;
```

## Test it

```sql
SELECT * 
FROM gold.mart_monthly_transaction
ORDER BY year, month;
```

## Validation

Check that:

* there is one row per `year + month`
* totals are not null
* months appear in chronological order

---

# Task 3 — Generate an Analytical View

## Goal

Create a reusable detailed transaction view.

## What to build

A denormalized view joining fact and dimensions.

## Example SQL

```sql
CREATE OR REPLACE VIEW gold.vw_customer_transaction_detail AS
SELECT
    f.transaction_id,
    f.transaction_type,
    d.full_date,
    c.customer_id,
    co.country_name,
    ms.marital_status,
    fp.preferred_food,
    e.economic_social_status,
    ct.coin_symbol,
    f.amount,
    f.quantity,
    f.gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_date d
    ON f.date_sk = d.date_sk
JOIN gold.dim_customer c
    ON f.customer_sk = c.customer_sk
JOIN gold.dim_country co
    ON f.country_sk = co.country_sk
JOIN gold.dim_marital_status ms
    ON f.marital_status_sk = ms.marital_status_sk
JOIN gold.dim_food_preference fp
    ON f.food_preference_sk = fp.food_preference_sk
JOIN gold.dim_economic e
    ON f.economic_sk = e.economic_sk
JOIN gold.dim_coin_type ct
    ON f.coin_type_sk = ct.coin_type_sk;
```

## Test it

```sql
SELECT *
FROM gold.vw_customer_transaction_detail
LIMIT 20;
```

## Validation

Check that:

* the view returns rows
* country, marital status, food, and coin symbol are populated
* one transaction still corresponds to one row

---

# Task 4 — Build Cohort Analysis

## Goal

Group customers by first transaction month.

## What to build

A view identifying the first activity period of each customer.

## Example SQL

```sql
CREATE OR REPLACE VIEW gold.vw_customer_cohort AS
WITH first_tx AS (
    SELECT
        customer_sk,
        MIN(date_sk) AS first_date_sk
    FROM gold.fact_customer_transaction
    GROUP BY customer_sk
)
SELECT
    c.customer_sk,
    d.year AS cohort_year,
    d.month AS cohort_month
FROM first_tx c
JOIN gold.dim_date d
    ON c.first_date_sk = d.date_sk;
```

## Test it

```sql
SELECT cohort_year, cohort_month, COUNT(*) AS customers
FROM gold.vw_customer_cohort
GROUP BY cohort_year, cohort_month
ORDER BY cohort_year, cohort_month;
```

## Validation

Check that:

* each customer belongs to exactly one cohort
* counts are greater than 0
* cohort dates are valid

---

# Task 5 — Create a Feature Store Table

## Goal

Generate customer behavioral features for ML.

## What to build

A table with one row per customer and derived features.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.feature_customer_behavior AS
SELECT
    customer_sk,
    COUNT(*) AS total_transactions,
    SUM(gross_value) AS total_lifetime_value,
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
FROM gold.feature_customer_behavior
LIMIT 20;
```

## Validation

Check that:

* there is one row per customer
* `total_transactions >= 1`
* `distinct_coin_types >= 1`

---

# Task 6 — Build a Customer 360 View

## Goal

Create a full customer analytical profile.

## What to build

A view combining dimensions and transaction aggregates.

## Example SQL

```sql
CREATE OR REPLACE VIEW gold.vw_customer_360 AS
SELECT
    c.customer_sk,
    c.customer_id,
    co.country_name,
    ms.marital_status,
    fp.preferred_food,
    e.economic_social_status,
    COUNT(f.transaction_id) AS total_transactions,
    SUM(f.gross_value) AS total_traded_value,
    AVG(f.gross_value) AS avg_traded_value
FROM gold.dim_customer c
LEFT JOIN gold.fact_customer_transaction f
    ON c.customer_sk = f.customer_sk
LEFT JOIN gold.dim_country co
    ON c.country_sk = co.country_sk
LEFT JOIN gold.dim_marital_status ms
    ON c.marital_status_sk = ms.marital_status_sk
LEFT JOIN gold.dim_food_preference fp
    ON c.food_preference_sk = fp.food_preference_sk
LEFT JOIN gold.dim_economic e
    ON c.economic_sk = e.economic_sk
GROUP BY
    c.customer_sk,
    c.customer_id,
    co.country_name,
    ms.marital_status,
    fp.preferred_food,
    e.economic_social_status;
```

## Test it

```sql
SELECT *
FROM gold.vw_customer_360
LIMIT 20;
```

## Validation

Check that:

* one row exists per customer
* customers with transactions show aggregated values
* descriptive dimensions are populated

---

# Task 7 — Produce a Time-Series Table

## Goal

Create daily traded value trend.

## What to build

A daily time-series table.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ts_daily_traded_value AS
SELECT
    d.full_date,
    COUNT(*) AS total_transactions,
    SUM(f.gross_value) AS total_gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_date d
    ON f.date_sk = d.date_sk
GROUP BY d.full_date;
```

## Test it

```sql
SELECT *
FROM gold.ts_daily_traded_value
ORDER BY full_date;
```

## Validation

Check that:

* one row exists per day with activity
* dates are ordered correctly
* gross value is not null

---

# Task 8 — Publish a BI-Optimized Flat Model

## Goal

Create a simplified table for BI tools.

## What to build

A wide flat table for transaction analytics.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.bi_customer_transaction_flat AS
SELECT
    f.transaction_id,
    f.transaction_type,
    d.full_date,
    c.customer_id,
    co.country_name,
    ms.marital_status,
    fp.preferred_food,
    e.economic_social_status,
    ct.coin_symbol,
    f.amount,
    f.quantity,
    f.gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_date d
    ON f.date_sk = d.date_sk
JOIN gold.dim_customer c
    ON f.customer_sk = c.customer_sk
JOIN gold.dim_country co
    ON f.country_sk = co.country_sk
JOIN gold.dim_marital_status ms
    ON f.marital_status_sk = ms.marital_status_sk
JOIN gold.dim_food_preference fp
    ON f.food_preference_sk = fp.food_preference_sk
JOIN gold.dim_economic e
    ON f.economic_sk = e.economic_sk
JOIN gold.dim_coin_type ct
    ON f.coin_type_sk = ct.coin_type_sk;
```

## Test it

```sql
SELECT *
FROM gold.bi_customer_transaction_flat
LIMIT 20;
```

## Validation

Check that:

* BI users can understand the columns without extra joins
* the table contains descriptive columns
* transaction grain is preserved

---

# Task 9 — Enable a Near Real-Time Dashboard View

## Goal

Prepare a recent activity view.

## What to build

A view for latest transaction activity.

## Example SQL

```sql
CREATE OR REPLACE VIEW gold.vw_recent_transaction_activity AS
SELECT
    d.full_date,
    ct.coin_symbol,
    COUNT(*) AS total_transactions,
    SUM(f.gross_value) AS total_gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_date d
    ON f.date_sk = d.date_sk
JOIN gold.dim_coin_type ct
    ON f.coin_type_sk = ct.coin_type_sk
GROUP BY d.full_date, ct.coin_symbol;
```

## Test it

```sql
SELECT *
FROM gold.vw_recent_transaction_activity
ORDER BY full_date DESC, total_gross_value DESC
LIMIT 20;
```

## Validation

Check that:

* latest dates appear first
* values are aggregated correctly
* the view is suitable for dashboard cards and trend visuals

---

# Task 10 — Create a Compliance and Audit View

## Goal

Identify high-value transactions.

## What to build

A view showing large transactions for review.

## Example SQL

```sql
CREATE OR REPLACE VIEW gold.vw_audit_high_value_transactions AS
SELECT
    f.transaction_id,
    d.full_date,
    c.customer_id,
    co.country_name,
    ct.coin_symbol,
    f.gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_date d
    ON f.date_sk = d.date_sk
JOIN gold.dim_customer c
    ON f.customer_sk = c.customer_sk
JOIN gold.dim_country co
    ON f.country_sk = co.country_sk
JOIN gold.dim_coin_type ct
    ON f.coin_type_sk = ct.coin_type_sk
WHERE f.gross_value > (
    SELECT AVG(gross_value) * 3
    FROM gold.fact_customer_transaction
);
```

## Test it

```sql
SELECT *
FROM gold.vw_audit_high_value_transactions
ORDER BY gross_value DESC
LIMIT 20;
```

## Validation

Check that:

* only unusually large transactions appear
* gross values are clearly above average
* the output is review-friendly

---

# Task 11 — Implement a Data Contract Check

## Goal

Validate that mandatory keys exist.

## What to build

A query that checks null surrogate keys in the fact.

## Example SQL

```sql
SELECT
    SUM(CASE WHEN date_sk IS NULL THEN 1 ELSE 0 END) AS null_date_sk,
    SUM(CASE WHEN customer_sk IS NULL THEN 1 ELSE 0 END) AS null_customer_sk,
    SUM(CASE WHEN coin_type_sk IS NULL THEN 1 ELSE 0 END) AS null_coin_type_sk,
    SUM(CASE WHEN economic_sk IS NULL THEN 1 ELSE 0 END) AS null_economic_sk,
    SUM(CASE WHEN country_sk IS NULL THEN 1 ELSE 0 END) AS null_country_sk,
    SUM(CASE WHEN food_preference_sk IS NULL THEN 1 ELSE 0 END) AS null_food_preference_sk,
    SUM(CASE WHEN marital_status_sk IS NULL THEN 1 ELSE 0 END) AS null_marital_status_sk
FROM gold.fact_customer_transaction;
```

## Test it

Run the query directly.

## Validation

Check that:

* all null counts should ideally be **0**
* if not 0, investigate ETL issues from LAB 8 Part 1

---

# Task 12 — Build an Incremental Refresh Style Output

## Goal

Create a recent-period summary table.

## What to build

A table containing only the latest month summary.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.mart_latest_month_transaction AS
SELECT
    d.year,
    d.month,
    COUNT(*) AS total_transactions,
    SUM(f.gross_value) AS total_gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_date d
    ON f.date_sk = d.date_sk
WHERE (d.year, d.month) IN (
    SELECT year, month
    FROM gold.dim_date
    ORDER BY year DESC, month DESC
    LIMIT 1
)
GROUP BY d.year, d.month;
```

## Test it

```sql
SELECT *
FROM gold.mart_latest_month_transaction;
```

## Validation

Check that:

* only one latest month is returned
* values are aggregated
* this could be refreshed regularly in a pipeline

---

# Task 13 — Create a Wide Denormalized Table

## Goal

Flatten the star schema for export or ad-hoc analysis.

## What to build

A wide customer transaction table.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.wide_customer_transaction AS
SELECT
    f.transaction_id,
    f.transaction_type,
    f.date_sk,
    f.customer_sk,
    f.coin_type_sk,
    f.economic_sk,
    f.country_sk,
    f.food_preference_sk,
    f.marital_status_sk,
    d.full_date,
    c.customer_id,
    co.country_name,
    ms.marital_status,
    fp.preferred_food,
    e.economic_social_status,
    ct.coin_symbol,
    f.amount,
    f.quantity,
    f.gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_date d
    ON f.date_sk = d.date_sk
JOIN gold.dim_customer c
    ON f.customer_sk = c.customer_sk
JOIN gold.dim_country co
    ON f.country_sk = co.country_sk
JOIN gold.dim_marital_status ms
    ON f.marital_status_sk = ms.marital_status_sk
JOIN gold.dim_food_preference fp
    ON f.food_preference_sk = fp.food_preference_sk
JOIN gold.dim_economic e
    ON f.economic_sk = e.economic_sk
JOIN gold.dim_coin_type ct
    ON f.coin_type_sk = ct.coin_type_sk;
```

## Test it

```sql
SELECT *
FROM gold.wide_customer_transaction
LIMIT 20;
```

## Validation

Check that:

* the table is wide and easy to understand
* each row is still one transaction
* no duplicate rows are introduced

---

# Task 14 — Support A/B Testing Style Analysis

## Goal

Compare two customer groups by country.

## What to build

A comparison query between two countries.

## Example SQL

```sql
SELECT
    co.country_name,
    COUNT(*) AS total_transactions,
    SUM(f.gross_value) AS total_gross_value,
    AVG(f.gross_value) AS avg_gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_country co
    ON f.country_sk = co.country_sk
WHERE co.country_name IN ('Spain', 'France')
GROUP BY co.country_name;
```

## Test it

Run the query directly.

## Validation

Check that:

* exactly two countries appear
* totals and averages differ across groups
* the query can be adapted to any two business populations

---

# Task 15 — Build Ranking and Scoring Tables

## Goal

Rank customers by traded value.

## What to build

A ranking table.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.ranking_top_customers AS
SELECT
    c.customer_id,
    co.country_name,
    SUM(f.gross_value) AS total_traded_value,
    RANK() OVER (ORDER BY SUM(f.gross_value) DESC) AS customer_rank
FROM gold.fact_customer_transaction f
JOIN gold.dim_customer c
    ON f.customer_sk = c.customer_sk
JOIN gold.dim_country co
    ON f.country_sk = co.country_sk
GROUP BY c.customer_id, co.country_name;
```

## Test it

```sql
SELECT *
FROM gold.ranking_top_customers
ORDER BY customer_rank
LIMIT 20;
```

## Validation

Check that:

* rank starts from 1
* highest traded values appear first
* the ranking is meaningful

---

# Task 16 — Generate an Operational Intelligence View

## Goal

Create a daily operational monitoring view.

## What to build

A daily summary by transaction type.

## Example SQL

```sql
CREATE OR REPLACE VIEW gold.vw_operational_daily_summary AS
SELECT
    d.full_date,
    f.transaction_type,
    COUNT(*) AS total_transactions,
    SUM(f.gross_value) AS total_gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_date d
    ON f.date_sk = d.date_sk
GROUP BY d.full_date, f.transaction_type;
```

## Test it

```sql
SELECT *
FROM gold.vw_operational_daily_summary
ORDER BY full_date DESC, transaction_type;
```

## Validation

Check that:

* daily activity is visible
* both buy and sell types can be analyzed
* the view is useful for operations monitoring

---

# Task 17 — Produce an Export-Ready Data Product

## Goal

Prepare a country-level summary for export.

## What to build

A simple export-ready table.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.export_country_activity AS
SELECT
    co.country_name,
    COUNT(*) AS total_transactions,
    SUM(f.gross_value) AS total_gross_value,
    AVG(f.gross_value) AS avg_gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_country co
    ON f.country_sk = co.country_sk
GROUP BY co.country_name;
```

## Test it

```sql
SELECT *
FROM gold.export_country_activity
ORDER BY total_gross_value DESC;
```

## Validation

Check that:

* one row exists per country
* the dataset is compact and shareable
* it can easily be exported to CSV later

---

# Task 18 — Enable Ad-Hoc Analytical Exploration

## Goal

Create a flexible view for analysts.

## What to build

A view focused on customer segmentation and coin activity.

## Example SQL

```sql
CREATE OR REPLACE VIEW gold.vw_ad_hoc_customer_coin_analysis AS
SELECT
    c.customer_id,
    co.country_name,
    e.economic_social_status,
    ct.coin_symbol,
    COUNT(*) AS total_transactions,
    SUM(f.gross_value) AS total_gross_value
FROM gold.fact_customer_transaction f
JOIN gold.dim_customer c
    ON f.customer_sk = c.customer_sk
JOIN gold.dim_country co
    ON f.country_sk = co.country_sk
JOIN gold.dim_economic e
    ON f.economic_sk = e.economic_sk
JOIN gold.dim_coin_type ct
    ON f.coin_type_sk = ct.coin_type_sk
GROUP BY
    c.customer_id,
    co.country_name,
    e.economic_social_status,
    ct.coin_symbol;
```

## Test it

```sql
SELECT *
FROM gold.vw_ad_hoc_customer_coin_analysis
LIMIT 20;
```

## Validation

Check that:

* analysts can slice by customer, country, segment, and coin
* the view is descriptive and reusable
* aggregation logic is correct

---

# Task 19 — Build a Segmentation Dataset

## Goal

Create a customer segmentation table.

## What to build

A table assigning customers into simple activity groups.

## Example SQL

```sql
CREATE OR REPLACE TABLE gold.seg_customer_activity AS
SELECT
    customer_sk,
    total_transactions,
    total_lifetime_value,
    CASE
        WHEN total_lifetime_value >= 100000 THEN 'High Value'
        WHEN total_lifetime_value >= 10000 THEN 'Medium Value'
        ELSE 'Low Value'
    END AS value_segment
FROM gold.feature_customer_behavior;
```

## Test it

```sql
SELECT value_segment, COUNT(*) AS customers
FROM gold.seg_customer_activity
GROUP BY value_segment;
```

## Validation

Check that:

* customers are distributed into segments
* segment labels are understandable
* the table can support BI and ML use cases

---

# Task 20 — Perform Multi-Fact Cross-Domain Analysis

## Goal

Combine customer trading behavior with market conditions.

## What to build

A query joining both facts through conformed dimensions.

## Example SQL

```sql
SELECT
    d.full_date,
    ct.coin_symbol,
    SUM(t.gross_value) AS total_traded_value,
    AVG(m.price_close) AS avg_close_price,
    AVG(m.daily_price_change_pct) AS avg_daily_change_pct
FROM gold.fact_customer_transaction t
JOIN gold.fact_crypto_market m
    ON t.date_sk = m.date_sk
   AND t.coin_type_sk = m.coin_type_sk
JOIN gold.dim_date d
    ON t.date_sk = d.date_sk
JOIN gold.dim_coin_type ct
    ON t.coin_type_sk = ct.coin_type_sk
GROUP BY d.full_date, ct.coin_symbol;
```

## Test it

```sql
SELECT *
FROM (
    SELECT
        d.full_date,
        ct.coin_symbol,
        SUM(t.gross_value) AS total_traded_value,
        AVG(m.price_close) AS avg_close_price,
        AVG(m.daily_price_change_pct) AS avg_daily_change_pct
    FROM gold.fact_customer_transaction t
    JOIN gold.fact_crypto_market m
        ON t.date_sk = m.date_sk
       AND t.coin_type_sk = m.coin_type_sk
    JOIN gold.dim_date d
        ON t.date_sk = d.date_sk
    JOIN gold.dim_coin_type ct
        ON t.coin_type_sk = ct.coin_type_sk
    GROUP BY d.full_date, ct.coin_symbol
) x
ORDER BY full_date DESC, total_traded_value DESC
LIMIT 20;
```

## Validation

Check that:

* both facts are connected through `date_sk` and `coin_type_sk`
* aggregated trade value and market price appear together
* students understand the value of conformed dimensions

---

# 4. Suggested Final Student Deliverable

For each task, students should provide:

* task name
* SQL used
* screenshot of results
* short interpretation of the output

Example:

```text
Task 6 — Customer 360 View
Result:
The view shows one row per customer and combines customer descriptive attributes with transaction aggregates.
Business insight:
Customers from some countries appear to have higher total traded value than others.
```

---

# 5. End of LAB 8 — Part 3

After completing these 20 tasks, students will understand that the Gold layer is not only a storage structure.

It is the foundation for:

* KPI reporting
* analytical views
* data marts
* segmentation
* audit
* BI models
* feature engineering
* cross-domain analytics

This prepares the class perfectly for **LAB 9**, where the platform becomes:

```text
batch + streaming + event-driven
```

through:

* a customer transaction producer
* real-time ingestion
* automatic processing of new trade files in `data/data_source/trades`
