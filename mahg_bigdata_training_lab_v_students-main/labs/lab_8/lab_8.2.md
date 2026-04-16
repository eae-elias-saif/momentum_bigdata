MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---
# LAB 8 — Part 2

# Exposing Gold Data with Apache Spark Thrift Server (Power BI Ready)

---

# 1. Lab Objective

In this part of the lab we will expose the **Gold analytical layer** through a **SQL endpoint** using the **Apache Spark Thrift Server**.

This allows external tools to query the platform using **SQL over JDBC/ODBC**, exactly as in enterprise environments.

After completing this lab you will be able to connect:

* Power BI
* DBeaver
* Tableau
* JDBC applications
* Python SQL clients

directly to the **Gold star schema**.

---

# 2. What is Spark Thrift Server

The **Spark Thrift Server** is a service that exposes **Spark SQL through the HiveServer2 protocol**.

This means external tools can connect using:

```text
JDBC
ODBC
Hive protocol
```

Internally, Spark will execute the queries using the **Spark SQL engine**.

Architecture:

```
Power BI / SQL Client
        │
        │ JDBC / ODBC
        ▼
Spark Thrift Server
        │
        ▼
Spark SQL Engine
        │
        ▼
Gold Parquet Tables
```

This is a **very common architecture in enterprise Data Lakehouses**.

---

# 3. Add Spark Thrift Server to the Docker Platform

Edit your `docker-compose.yml`.

Add the following service.

```yaml
spark-thrift-server:

  container_name: mahg_bigdata_lab-spark-thrift

  image: bitnami/spark:latest

  depends_on:
    - spark-master

  environment:
    - SPARK_MODE=client
    - SPARK_MASTER_URL=spark://spark-master:7077
    - SPARK_DRIVER_MEMORY=2G
    - SPARK_EXECUTOR_MEMORY=2G

  command: >
    /opt/bitnami/spark/sbin/start-thriftserver.sh
    --master spark://spark-master:7077
    --conf spark.sql.warehouse.dir=/data/data_lake
    --conf spark.sql.catalogImplementation=hive

  ports:
    - "10000:10000"

  volumes:
    - ./data:/data

  networks:
    - mahg_bigdata_lab
```

---

# 4. Rebuild the Environment

Run:

```bash
docker compose down
docker compose up --build -d
```

Verify container:

```bash
docker ps
```

You should see:

```text
mahg_bigdata_lab-spark-thrift
```

---

# 5. Verify the Thrift Server

Enter the container:

```bash
docker exec -it mahg_bigdata_lab-spark-thrift bash
```

Test the SQL client:

```bash
beeline -u jdbc:hive2://localhost:10000
```

You should see:

```
Connected to: Apache Spark
```

Now test SQL.

```sql
SHOW DATABASES;
```

Expected output:

```
default
bronze
silver
gold
```

Now test the fact tables:

```sql
USE gold;

SHOW TABLES;
```

Expected:

```
dim_date
dim_customer
dim_coin_type
dim_economic
dim_country
dim_food_preference
dim_marital_status
fact_customer_transaction
fact_crypto_market
```

---

# 6. Query the Fact Tables

Example queries.

### Transaction Volume

```sql
SELECT
transaction_type,
COUNT(*) AS total_transactions,
SUM(gross_value) AS total_value
FROM gold.fact_customer_transaction
GROUP BY transaction_type;
```

---

### Top Traded Coins

```sql
SELECT
coin_type_sk,
COUNT(*) AS trades
FROM gold.fact_customer_transaction
GROUP BY coin_type_sk
ORDER BY trades DESC;
```

---

### Average Market Price

```sql
SELECT
coin_type_sk,
AVG(price_close) AS avg_close_price
FROM gold.fact_crypto_market
GROUP BY coin_type_sk;
```

---

# 7. Connect Power BI

Open **Power BI Desktop**.

Select:

```
Get Data
```

Choose:

```
Spark
```

Connection parameters:

```
Server: localhost
Port: 10000
Protocol: Spark
```

Authentication:

```
Anonymous
```

Click **Connect**.

Power BI will display the database catalog:

```
bronze
silver
gold
```

Navigate to:

```
gold.fact_customer_transaction
gold.fact_crypto_market
```

Load them into Power BI.

---

# 8. Example Power BI Model

After loading the tables, Power BI can recreate the **Star Schema**.

Relationships:

```
fact_customer_transaction
        │
        ├── dim_customer
        ├── dim_date
        ├── dim_coin_type
        ├── dim_country
        ├── dim_marital_status
        ├── dim_food_preference
        └── dim_economic
```

and

```
fact_crypto_market
        │
        ├── dim_date
        └── dim_coin_type
```

This structure enables full analytical exploration.

---

# 9. Test SQL from Python (Optional)

Students can also query the platform using Python.

Install library:

```bash
pip install pyhive
```

Example:

```python
from pyhive import hive

conn = hive.Connection(
    host="localhost",
    port=10000,
    username="spark"
)

cursor = conn.cursor()

cursor.execute("""
SELECT COUNT(*) FROM gold.fact_customer_transaction
""")

print(cursor.fetchall())
```

---

# 10. Why This Step Matters

In enterprise data platforms:

```
Raw Data → Bronze
Clean Data → Silver
Analytics Model → Gold
SQL Endpoint → BI / Data Science
```

The **SQL endpoint is the bridge** between the **data platform and the business users**.

Without it:

* BI tools cannot connect easily
* Analysts cannot run SQL
* data remains trapped inside engineering tools

Spark Thrift Server solves this.

---

# 11. Common Problems

### Port not reachable

Check container:

```bash
docker ps
```

---

### Tables not visible

Ensure Gold tables were registered:

```sql
SHOW TABLES IN gold;
```

---

### Power BI cannot connect

Verify port:

```
localhost:10000
```

---

### Warehouse path incorrect

Verify configuration:

```
spark.sql.warehouse.dir
```

---

# 12. Architecture Achieved

After LAB 8 Part 2 your platform architecture becomes:

```
                Power BI
                   │
                   │ JDBC
                   ▼
        Spark Thrift Server
                   │
                   ▼
             Spark SQL Engine
                   │
                   ▼
              Gold Star Schema
                   │
        ┌──────────┴──────────┐
        ▼                     ▼
fact_customer_transaction   fact_crypto_market
```

This architecture is **directly comparable to enterprise platforms such as**:

* Databricks SQL Warehouse
* AWS Athena
* Snowflake
* Azure Synapse
* Google BigQuery

---

# 13. Next Lab

LAB 9 will introduce **real-time data processing**.

Students will build:

### Transaction Producer

A program that generates **live customer transactions**.

### Streaming Pipeline

Spark will consume the stream and process transactions continuously.

### Event Driven Processing

New files arriving in:

```
data/data_source/trades
```

will trigger automatic ingestion.

Students will learn:

```
Structured Streaming
event-driven ingestion
real-time fact updates
```

---

# End of LAB 8

At this point the ManTradeCoin platform includes:

```
Bronze ingestion
Silver engineering
Gold dimensions
Gold fact tables
SQL endpoint (Thrift Server)
Power BI connectivity
```

The platform is now **BI-ready and enterprise-grade**.