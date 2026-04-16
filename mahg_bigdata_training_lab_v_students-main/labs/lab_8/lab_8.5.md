MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 8 — Part 5

# 20 Power BI, Dashboard, and DAX Exercises on Top of the Gold Layer

---

# 1. Lab Objective

In this part of LAB 8, students will use the **Gold layer** to build **Power BI analytical models, dashboards, and DAX measures**.

The purpose is to show that once the **Gold star schema** exists, business users can create:

* interactive dashboards
* KPI reports
* trend analysis
* segmentation views
* executive scorecards
* market monitoring reports
* customer behavior reports

This lab focuses on:

* loading the Gold model into Power BI
* creating relationships
* defining DAX measures
* building visuals
* validating analytical behavior

---

# 2. Gold Layer Available

Students will use the same Gold model.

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

These tables should already be exposed through **Spark Thrift Server** from LAB 8 Part 2.

---

# 3. Power BI Setup Assumptions

This lab assumes students already completed:

* **LAB 8 Part 1** — Gold fact tables
* **LAB 8 Part 2** — Spark Thrift Server / JDBC endpoint
* optionally **LAB 8 Part 3** and **Part 4**

Students will use:

* **Power BI Desktop**
* **Spark connector**
* **localhost:10000** or the corresponding Spark Thrift Server host

---

# 4. Suggested Power BI Model

Students should import:

```text
fact_customer_transaction
fact_crypto_market
dim_date
dim_customer
dim_coin_type
dim_economic
dim_country
dim_food_preference
dim_marital_status
```

Recommended relationships:

## fact_customer_transaction

* `fact_customer_transaction[date_sk]` → `dim_date[date_sk]`
* `fact_customer_transaction[customer_sk]` → `dim_customer[customer_sk]`
* `fact_customer_transaction[coin_type_sk]` → `dim_coin_type[coin_type_sk]`
* `fact_customer_transaction[economic_sk]` → `dim_economic[economic_sk]`
* `fact_customer_transaction[country_sk]` → `dim_country[country_sk]`
* `fact_customer_transaction[food_preference_sk]` → `dim_food_preference[food_preference_sk]`
* `fact_customer_transaction[marital_status_sk]` → `dim_marital_status[marital_status_sk]`

## fact_crypto_market

* `fact_crypto_market[date_sk]` → `dim_date[date_sk]`
* `fact_crypto_market[coin_type_sk]` → `dim_coin_type[coin_type_sk]`

---

# 5. Exercise Format

Each task includes:

* **Goal**
* **What to build**
* **Suggested DAX**
* **Suggested visual**
* **How to test it**

---

# Task 1 — Build a Total Transactions KPI Card

## Goal

Show the total number of customer transactions.

## What to build

A DAX measure and a KPI card.

## DAX

```DAX
Total Transactions = COUNTROWS(fact_customer_transaction)
```

## Suggested Visual

* Card

## Test it

Add the measure to a card visual.

## Validation

Check that:

* the value is greater than 0
* filtering by date or country changes the number correctly

---

# Task 2 — Build Total Traded Value

## Goal

Measure the total gross traded value.

## What to build

A DAX measure and KPI card.

## DAX

```DAX
Total Traded Value = SUM(fact_customer_transaction[gross_value])
```

## Suggested Visual

* Card
* also use in bar charts

## Test it

Place it in a card, then add a date slicer.

## Validation

Check that:

* the value changes when filters are applied
* totals are consistent with SQL outputs from previous lab parts

---

# Task 3 — Build Average Transaction Value

## Goal

Measure the average transaction amount.

## What to build

A DAX average measure.

## DAX

```DAX
Average Transaction Value = AVERAGE(fact_customer_transaction[gross_value])
```

## Suggested Visual

* Card

## Test it

Filter by coin or country.

## Validation

Check that:

* the average changes across filters
* the number is reasonable and not blank

---

# Task 4 — Build Active Customers KPI

## Goal

Count distinct active customers.

## What to build

A distinct-count measure.

## DAX

```DAX
Active Customers = DISTINCTCOUNT(fact_customer_transaction[customer_sk])
```

## Suggested Visual

* Card

## Test it

Use country and date slicers.

## Validation

Check that:

* distinct customers decrease when filters narrow the data
* the measure reacts correctly to slicing

---

# Task 5 — Build Buy vs Sell Transaction Metrics

## Goal

Separate buy and sell operations.

## What to build

Two DAX measures.

## DAX

```DAX
Buy Transactions =
CALCULATE(
    COUNTROWS(fact_customer_transaction),
    fact_customer_transaction[transaction_type] = "BUY"
)
```

```DAX
Sell Transactions =
CALCULATE(
    COUNTROWS(fact_customer_transaction),
    fact_customer_transaction[transaction_type] = "SELL"
)
```

## Suggested Visual

* Two cards
* clustered column chart

## Test it

Add both to visuals and compare.

## Validation

Check that:

* both values make sense
* buy + sell is close to total transactions if only those two types exist

---

# Task 6 — Build Transactions by Country Dashboard Visual

## Goal

Analyze customer activity by country.

## What to build

A measure and a country-based chart.

## DAX

```DAX
Transactions by Country = COUNTROWS(fact_customer_transaction)
```

## Suggested Visual

* Bar chart
* Axis: `dim_country[country_name]`
* Value: `Transactions by Country`

## Test it

Sort descending.

## Validation

Check that:

* countries with more transactions appear higher
* filtering by date changes the ranking

---

# Task 7 — Build Traded Value by Coin

## Goal

Analyze which coins concentrate more traded value.

## What to build

A DAX measure.

## DAX

```DAX
Traded Value by Coin = SUM(fact_customer_transaction[gross_value])
```

## Suggested Visual

* Bar chart
* Axis: `dim_coin_type[coin_symbol]`
* Value: `Traded Value by Coin`

## Test it

Add a date slicer.

## Validation

Check that:

* different coins show different traded values
* the chart changes with filters

---

# Task 8 — Build Monthly Trend of Transactions

## Goal

Create a trend line by month.

## What to build

A measure plotted across time.

## DAX

```DAX
Monthly Transactions = COUNTROWS(fact_customer_transaction)
```

## Suggested Visual

* Line chart
* Axis: `dim_date[full_date]` or month hierarchy
* Value: `Monthly Transactions`

## Test it

Use year/month hierarchy in Power BI.

## Validation

Check that:

* the line shows time progression
* the trend changes when coin or country filters are applied

---

# Task 9 — Build Monthly Traded Value Trend

## Goal

Track the evolution of traded value over time.

## What to build

A line chart with gross value over time.

## DAX

```DAX
Monthly Traded Value = SUM(fact_customer_transaction[gross_value])
```

## Suggested Visual

* Line chart
* Axis: `dim_date[full_date]`
* Value: `Monthly Traded Value`

## Test it

Add coin and country slicers.

## Validation

Check that:

* values are aggregated by date correctly
* peaks and valleys are visible

---

# Task 10 — Build a Customer Segmentation Matrix

## Goal

Analyze customer activity by country and marital status.

## What to build

A matrix visual.

## DAX

```DAX
Customer Transactions = COUNTROWS(fact_customer_transaction)
```

## Suggested Visual

* Matrix
* Rows: `dim_country[country_name]`
* Columns: `dim_marital_status[marital_status]`
* Values: `Customer Transactions`

## Test it

Apply a date slicer.

## Validation

Check that:

* the matrix fills correctly
* totals and subtotals make sense

---

# Task 11 — Build a Food Preference Analysis

## Goal

Explore transaction behavior by food preference.

## What to build

A simple segmentation report.

## DAX

```DAX
Traded Value by Food Preference = SUM(fact_customer_transaction[gross_value])
```

## Suggested Visual

* Bar chart
* Axis: `dim_food_preference[preferred_food]`
* Value: `Traded Value by Food Preference`

## Test it

Add country and date slicers.

## Validation

Check that:

* segments are visible
* the chart supports exploratory analysis

---

# Task 12 — Build an Economic Segment Dashboard

## Goal

Analyze transaction behavior by economic segment.

## What to build

A measure and visual grouped by economic status.

## DAX

```DAX
Transactions by Economic Segment = COUNTROWS(fact_customer_transaction)
```

```DAX
Value by Economic Segment = SUM(fact_customer_transaction[gross_value])
```

## Suggested Visual

* Clustered bar chart
* Axis: `dim_economic[economic_social_status]`
* Values: both measures

## Test it

Compare counts and values by segment.

## Validation

Check that:

* different segments show different volumes and value
* filters affect both measures consistently

---

# Task 13 — Build Average Close Price by Coin

## Goal

Use the market fact table in Power BI.

## What to build

A market price measure.

## DAX

```DAX
Average Close Price = AVERAGE(fact_crypto_market[price_close])
```

## Suggested Visual

* Line chart
* Axis: `dim_date[full_date]`
* Legend: `dim_coin_type[coin_symbol]`

## Test it

Limit visual to a few coins using a slicer.

## Validation

Check that:

* lines render correctly by coin
* time progression is visible

---

# Task 14 — Build Market Volume Analysis

## Goal

Analyze trading volume from the market side.

## What to build

A volume measure.

## DAX

```DAX
Market Volume = SUM(fact_crypto_market[volume])
```

## Suggested Visual

* Column chart
* Axis: `dim_coin_type[coin_symbol]`
* Value: `Market Volume`

## Test it

Add date filters.

## Validation

Check that:

* the highest volume coins stand out
* filters affect totals correctly

---

# Task 15 — Build a Volatility Monitor

## Goal

Use daily market movement metrics.

## What to build

A volatility-style dashboard visual.

## DAX

```DAX
Average Daily Change % = AVERAGE(fact_crypto_market[daily_price_change_pct])
```

```DAX
Average Intraday Range = AVERAGE(fact_crypto_market[intraday_range])
```

## Suggested Visual

* Table
* scatter chart
* line chart

## Test it

Add coin type to rows or legend.

## Validation

Check that:

* values differ by coin
* some assets appear more volatile than others

---

# Task 16 — Build a Top Customers Ranking Table

## Goal

Identify the most valuable customers.

## What to build

A ranking measure.

## DAX

```DAX
Customer Total Value = SUM(fact_customer_transaction[gross_value])
```

```DAX
Customer Rank =
RANKX(
    ALL(dim_customer[customer_id]),
    [Customer Total Value],
    ,
    DESC
)
```

## Suggested Visual

* Table
* Columns:

  * `dim_customer[customer_id]`
  * `Customer Total Value`
  * `Customer Rank`

## Test it

Sort ascending by rank.

## Validation

Check that:

* rank 1 has the highest traded value
* filtering by country changes the ranking if desired

---

# Task 17 — Build a Customer 360 Dashboard Page

## Goal

Create a report page centered on customer analysis.

## What to build

A dashboard page including:

* active customers
* total traded value
* transactions by country
* transactions by marital status
* transactions by food preference
* top customers table

## DAX

Reuse previous measures:

```DAX
Active Customers = DISTINCTCOUNT(fact_customer_transaction[customer_sk])
```

```DAX
Total Traded Value = SUM(fact_customer_transaction[gross_value])
```

## Suggested Visuals

* cards
* bar charts
* matrix
* ranking table

## Test it

Add slicers for:

* date
* country
* coin

## Validation

Check that:

* all visuals react consistently
* the page tells a coherent customer story

---

# Task 18 — Build a Market Monitoring Dashboard Page

## Goal

Create a page focused on crypto market behavior.

## What to build

A dashboard page including:

* average close price
* market volume
* average daily change %
* intraday range trend
* coin comparison chart

## DAX

Reuse previous measures:

```DAX
Average Close Price = AVERAGE(fact_crypto_market[price_close])
```

```DAX
Market Volume = SUM(fact_crypto_market[volume])
```

```DAX
Average Daily Change % = AVERAGE(fact_crypto_market[daily_price_change_pct])
```

## Suggested Visuals

* cards
* line charts
* bar charts
* table

## Test it

Add coin and date slicers.

## Validation

Check that:

* the page behaves correctly by selected coin and date range
* market indicators update together

---

# Task 19 — Build a Cross-Domain Dashboard

## Goal

Combine customer transaction data and market data on one page.

## What to build

A dashboard page relating:

* traded value
* market prices
* coin type
* date

## DAX

```DAX
Total Traded Value = SUM(fact_customer_transaction[gross_value])
```

```DAX
Average Close Price = AVERAGE(fact_crypto_market[price_close])
```

## Suggested Visuals

* line and column chart
* shared date slicer
* coin slicer
* card KPIs

## Test it

Filter by one coin and observe both transaction and market visuals.

## Validation

Check that:

* both fact tables respond through shared dimensions
* students understand the power of conformed dimensions

---

# Task 20 — Build DAX Time Intelligence Measures

## Goal

Create period-over-period analysis.

## What to build

Measures for previous period comparison.

## DAX

```DAX
Total Traded Value = SUM(fact_customer_transaction[gross_value])
```

```DAX
Previous Day Traded Value =
CALCULATE(
    [Total Traded Value],
    DATEADD(dim_date[full_date], -1, DAY)
)
```

```DAX
Traded Value Difference vs Previous Day =
[Total Traded Value] - [Previous Day Traded Value]
```

## Suggested Visual

* table
* line chart
* KPI visual

## Test it

Put `dim_date[full_date]` in a table with the three measures.

## Validation

Check that:

* the previous day value shifts correctly
* the difference measure reflects daily change
* blanks appear naturally for the earliest date where no previous day exists

---

# 6. Suggested Dashboard Pages

Students can organize the report into pages such as:

## Page 1 — Executive Overview

* Total Transactions
* Total Traded Value
* Average Transaction Value
* Active Customers
* Monthly trend

## Page 2 — Customer Analytics

* Transactions by country
* Transactions by marital status
* Food preference analysis
* Economic segment analysis
* Top customers

## Page 3 — Market Analytics

* Average close price
* Volume by coin
* Daily change %
* Intraday range
* Coin trends

## Page 4 — Cross-Domain Insights

* Traded value vs market price
* Coin-level comparison
* Shared date analysis

---

# 7. Suggested Final Student Deliverable

For each task, students should provide:

* task name
* DAX measure(s)
* screenshot of the visual
* short interpretation

Example:

```text
Task 16 — Top Customers Ranking
Result:
A ranking table was created using DAX to identify the highest-value customers based on total traded value.

Interpretation:
A small group of customers concentrates a high proportion of traded value, which could be useful for segmentation and premium service strategies.
```

---

# 8. What Students Learn in This Lab Part

After completing these 20 exercises, students should understand how a **Gold star schema** supports:

* Power BI semantic modeling
* DAX measures
* KPI reporting
* time analysis
* customer dashboards
* market dashboards
* cross-domain dashboards
* business storytelling through visuals

This is a key lesson of modern data platforms:

```text
The Gold layer is not only for engineers.
It is the business consumption layer for analytics and decision-making.
```

---

# 9. End of LAB 8 — Part 5

At this point, the students will have used the same Gold model for:

* SQL analytics
* analytical views
* data marts
* ML-oriented datasets
* Power BI dashboards
* DAX business metrics