MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---
# LAB 9 — ManTradeCoin

## Streaming & Event-Driven Ingestion

---

# Overview

In previous labs, the ManTradeCoin platform was built progressively using a **Medallion Architecture**:

* **LAB 5** — Bronze layer ingestion
* **LAB 6** — Silver data engineering
* **LAB 7** — Gold dimensional modeling
* **LAB 8** — Analytics, ML preparation and dashboards

This lab introduces **real-time data ingestion and event-driven pipelines**, extending the platform to support **multiple data arrival patterns** commonly found in enterprise data platforms.

Instead of modifying the existing architecture, this lab **integrates new ingestion mechanisms into the existing Bronze layer**, preserving compatibility with all previous labs.

The goal is to simulate how a real digital trading platform receives data from **multiple operational sources simultaneously**.

---

# Learning Objectives

After completing this lab students will understand how modern enterprise data platforms handle:

* **Streaming data ingestion**
* **Event-driven batch ingestion**
* **Continuous transaction flows**
* **Late arriving data**
* **Market volatility events**
* **Pipeline orchestration across Bronze, Silver, and Gold layers**

Students will also experience how **different ingestion patterns can feed the same data platform without breaking the existing architecture**.

---

# Platform Context

This lab uses the same environment created earlier in the course.

The platform is composed of:

* Spark cluster (master + workers)
* Jupyter for development
* Docker environment
* Local data lake structure
* Medallion architecture

The data lake already contains the following layers:

```
data_lake
   bronze
   silver
   gold
```

LAB 9 **does not modify any previous lab implementation**.
Instead, it **adds new ingestion sources that append new records into the Bronze transactions dataset**.

---

# Data Sources Introduced in LAB 9

This lab simulates three types of trading system data feeds.

These represent real sources used by trading platforms, financial systems, and market exchanges.

---

# Streaming Transaction Feed

The first new data source simulates **live trading activity**.

A streaming producer continuously generates individual trade events that represent real-time trading activity from a market exchange.

Each event represents a single trade executed by a client.

The events include information such as:

* timestamp of the trade
* client identifier
* transaction type (buy or sell)
* trade quantity
* execution price
* traded asset pair

These events are transmitted continuously through a socket connection and consumed by **Spark Structured Streaming**.

This simulates how real platforms ingest:

* exchange feeds
* broker activity streams
* order execution events
* trading telemetry

The streaming pipeline continuously writes these events into the **Bronze transactions dataset**.

---

# Batch Trade File Drops

The second data source simulates **external systems delivering trade data as files**.

A generator periodically creates transaction files containing many trades and stores them in a monitored folder.

This represents situations such as:

* partner exchange exports
* brokerage reconciliation files
* overnight trading system exports
* legacy batch trading systems

Spark continuously monitors this folder.

When a new file appears, the platform automatically:

1. detects the file
2. reads the transactions
3. appends them into the Bronze transactions dataset
4. moves the processed file to a processed folder to avoid duplicate ingestion

This pattern is commonly known as **event-driven file ingestion**.

---

# Market Shock Simulation

A third generator introduces **extreme market volatility events**.

These simulated events represent sudden market conditions such as:

* rapid price crashes
* speculative price pumps
* panic selling
* aggressive buying behavior

These scenarios are common in cryptocurrency markets and are useful for teaching:

* anomaly detection
* volatility analysis
* outlier behavior
* model robustness

The shock generator produces files containing extreme price changes and high trading volume.

These files follow the same ingestion path as normal trade files.

---

# Bronze Layer Integration

All new data sources feed the **same Bronze transactions dataset created in LAB 5**.

The Bronze layer acts as the **raw event store of the platform**.

Instead of creating separate tables for each ingestion source, all records are appended to the existing dataset.

To maintain proper lineage and traceability, each record includes metadata fields indicating:

* the source of the record
* the ingestion timestamp
* the origin of the file or stream

This allows analysts and engineers to trace the origin of each trade event.

Maintaining lineage is essential in real data platforms to support:

* auditability
* debugging
* compliance
* data governance

---

# Event Processing Behavior

During the lab, the platform receives data simultaneously from different sources:

* continuous streaming events
* batch transaction files
* simulated market shock files

All of these sources produce trade records that are appended into the Bronze layer.

The Bronze layer therefore becomes a **continuous event log of trading activity**.

Students will observe how multiple ingestion patterns can coexist within the same platform architecture.

---

# Pipeline Orchestration

Once new data arrives in Bronze, the platform triggers downstream processing.

This simulates a real orchestration engine such as:

* Apache Airflow
* Databricks Jobs
* Azure Data Factory
* Prefect
* Dagster

The orchestration process performs the following steps:

1. detect new Bronze records
2. trigger incremental processing in the Silver layer
3. update Gold analytical tables

This workflow ensures that analytics remain synchronized with incoming data.

---

# Silver Layer Processing

The Silver layer processes new Bronze transactions incrementally.

This stage performs **data engineering tasks** such as:

* enforcing schemas
* standardizing data types
* validating transaction data
* removing duplicates
* enriching records
* preparing structured analytical datasets

The result is an updated Silver transaction dataset that maintains high-quality structured data.

Silver represents the **trusted operational dataset used for analytics and modeling**.

---

# Gold Layer Refresh

Once Silver processing completes, the Gold layer is refreshed.

Gold contains the **dimensional model used for analytics and reporting**.

Key tables updated during this stage include:

* fact tables representing trade activity
* dimensional tables describing customers
* dimensional tables describing traded assets
* calendar and time dimensions

These datasets power:

* dashboards
* business reporting
* machine learning features
* financial analysis

---

# Observing the System Behavior

During this lab, students will observe how the platform reacts to different ingestion patterns.

They will see how:

* streaming transactions arrive continuously
* batch files trigger ingestion workflows
* market shock events produce abnormal trading activity
* downstream layers update incrementally

Students can inspect the Bronze dataset to see how records accumulate from multiple sources.

They can also observe how the Silver and Gold layers evolve as new trades enter the platform.

---

# Why This Lab Matters

Real enterprise data platforms must integrate **multiple ingestion patterns simultaneously**.

A single organization may receive data from:

* real-time operational systems
* batch exports
* partner data feeds
* event streams
* legacy file transfers

This lab demonstrates how a **Medallion Architecture can evolve to support real-time and event-driven ingestion without redesigning the platform**.

The architecture remains stable while ingestion complexity increases.

This is a key principle of **scalable enterprise data platform design**.

---

# What Students Achieve

By the end of this lab students will have built a platform capable of handling:

* continuous streaming trade events
* automated file-based ingestion
* high volatility market simulations
* lineage tracking across ingestion sources
* incremental pipeline orchestration
* synchronized Bronze, Silver, and Gold layers

The platform now behaves much closer to a **real trading analytics system**.

---

# Next Steps

The ingestion architecture built in this lab prepares the platform for more advanced topics such as:

* advanced streaming reliability
* watermark processing
* exactly-once guarantees
* anomaly detection models
* volatility prediction
* real-time analytics dashboards

These topics will extend the platform toward **production-grade real-time data engineering and machine learning systems**.