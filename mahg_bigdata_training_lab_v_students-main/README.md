# ManTradeCoin Data Platform Lab

Enterprise Data Platform Engineering Simulation
Big Data & AI — Master Program

---

Overview

Welcome to the **ManTradeCoin Data Platform Lab**.

This repository contains the materials used to simulate the engineering work required to design, build, and operate an **enterprise data platform for a cryptocurrency trading company**.

Students participating in this laboratory will progressively build the ManTradeCoin platform using modern data engineering practices.

The course simulates how **real platform engineering teams work in modern organizations**.

The final objective is to build an **AI agent capable of answering questions about the crypto market using the platform data**.

---

# The ManTradeCoin Company

ManTradeCoin is a fictional company that operates as an intermediary platform for cryptocurrency trading.

The company processes:

* historical cryptocurrency prices
* customer trading activity
* buy and sell transactions
* portfolio performance signals

The company wants to transform raw market data into **actionable intelligence for traders and investors**.

---

# Mission

Provide reliable, data-driven intelligence that helps investors understand cryptocurrency markets and make informed trading decisions.

---

# Vision

Build a platform where traders can ask complex questions about cryptocurrency markets and receive answers from an **AI assistant trained on trading data**.

The final system will combine:

**Trader expertise**

Understanding market movements and trading behavior.

**Cryptocurrency expertise**

Understanding how individual assets behave.

Examples of questions the platform must answer:

* Which cryptocurrencies produced the highest returns?
* Which customers achieved the best trading performance?
* Which coins show the highest volatility?
* Which trading patterns correlate with profits or losses?

---

# Platform Architecture

The ManTradeCoin platform follows a **modern enterprise data architecture based on the Medallion pattern**.

```
Data Sources
    ↓
Landing Zone
    ↓
Bronze Layer (raw data)
    ↓
Silver Layer (cleaned datasets)
    ↓
Gold Layer (analytical models)
    ↓
Analytics and AI Agents
```

### Bronze Layer

Raw ingestion of historical and streaming data.

### Silver Layer

Cleaned, standardized datasets.

### Gold Layer

Business-ready analytical tables used for analytics and AI.

---

# Technology Stack

The platform uses modern open data technologies.

Core components include:

* Apache Spark
* PySpark
* Docker
* GitHub
* Structured Streaming
* Parquet data lake
* Retrieval-Augmented Generation (RAG)
* AI Agents

---

# Repository Structure

```

mahg_bigdata_training_lab/
│
├── docs/
│   ├── course/
│   │   ├── day_1_intro.md
│   │   ├── pi_planning_guide.md
│   │   └── architecture_overview.md
│   │
│   ├── labs/
│   │   ├── lab_01_pi_planning.md
│   │   ├── lab_02_github_foundations.md
│   │   ├── lab_03_terraform_provisioning.md
│   │   ├── lab_04_spark_training.md
│   │   ├── lab_05_bronze_batch.md
│   │   ├── lab_06_streaming_bronze.md
│   │   ├── lab_07_silver_gold_dimensions.md
│   │   ├── lab_08_gold_fact_table.md
│   │   ├── lab_09_partitioning_optimization.md
│   │   ├── lab_10_rag.md
│   │   └── lab_11_agent_mcp.md
│   │
│   └── architecture/
│       ├── medallion_design.md
│       ├── platform_reference_architecture.md
│       └── data_model.md
│
├── infra/
│   └── terraform/
│
├── data_sources/
│
├── spark_jobs/
│
├── streaming/
│
├── data_lake/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│
├── rag/
│
├── agents/
│
├── notebooks/
│
├── docker-compose.yml
│
└── README.md

```

### infra

Infrastructure definitions using Docker Compose.

### data_sources

Raw datasets used in the labs.

### spark_jobs

Batch data processing jobs.

### streaming

Streaming ingestion pipelines.

### data_lake

Medallion architecture data storage.

### rag

Knowledge base used by the AI assistant.

### agents

AI agent implementation.

### docs

Architecture and lab documentation.

---

# Laboratory Roadmap

The platform is built progressively through twelve laboratories.

## LAB 1 - ManTradeCoin introduction and PI Planning

---

## LAB 2 — SAFe Kickoff + PI Planning + GitHub Setup

Students organize teams and create the engineering collaboration structure.

---

## LAB 3 — GitHub Foundations + Backlog Integration

Students configure GitHub repositories, issues, and collaboration workflows.

---

## LAB 4 — Docker Compose + Platform Provisioning

Students provision the platform environment using Docker Compose.

---

## LAB 5 — Apache Spark Fundamentals

Students learn distributed data processing using Spark RDD transformations.

Topics include:

* parallelize
* take
* map (lambda)
* filter (lambda)
* flip key/value
* groupByKey
* aggregation
* average calculation

---

## LAB 6 — Medallion Architecture + Batch Bronze

Students ingest historical datasets into the Bronze layer.

---

## LAB 7 — Streaming Bronze Pipelines

Students build streaming ingestion pipelines for buy and sell events.

---

## LAB 8 — Silver Layer + Gold Dimensions

Students create cleaned datasets and dimension tables:

* dim_date
* dim_customer
* dim_coin
* dim_coin_type

---

## LAB 9 — Gold Fact Table

Students create the core analytical dataset:

fact_crypto_market

---

## LAB 10 — Partitioning and Optimization

Students optimize the platform using partitioning strategies.

---

## LAB 11 — Retrieval-Augmented Generation (RAG)

Students build a knowledge base allowing an AI system to query platform data.

---

## LAB 12 — AI Agent with MCP

Students build an intelligent assistant capable of answering questions about the data platform and crypto markets.

---

# Running the Lab Environment

The platform runs using Docker.

Start the environment with:

```
docker compose up --build
```

This will start the full lab platform.

---

# Engineering Workflow

The course follows a **GitHub-first engineering workflow**.

Students will work using:

* GitHub Issues
* Pull Requests
* Branch strategies
* Code reviews
* GitHub Projects

All work must be traceable through the GitHub backlog.

---

# Working with SAFe

The course simulates real engineering planning using **SAFe PI Planning**.

Work will be organized into **workstreams**:

* Platform Architecture
* Infrastructure Engineering
* Spark Data Processing
* Data Pipelines
* Data Modeling
* AI and Agents

Each workstream will define:

* Epics
* Features
* User Stories
* Tasks

---

# Final Outcome

By the end of this course, students will have built:

* a real enterprise data platform
* a structured analytics dataset
* a working AI assistant

Students will understand how **data engineering enables AI systems**.

---

# Instructor

Manuel Hernández Giuliani
Enterprise Data Platform Architect
Senior Manager — Data Platforms Architecture
Schneider Electric

Instructor — Big Data & Analytics Master Program
EAE Business School Barcelona

MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
