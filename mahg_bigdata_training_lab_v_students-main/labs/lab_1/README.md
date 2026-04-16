MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# ManTradeCoin

## Enterprise Data Platform Simulation

### Day 1 — Course Kickoff

Welcome to the **ManTradeCoin Platform Engineering Lab**.

In this course, you will work as a **real data platform team** responsible for designing, building, and operating the data platform of a simulated company called **ManTradeCoin**.

This is not a theoretical course.

You will build a **complete enterprise data platform step by step**, and at the end of the course you will deliver a working **AI-powered agent capable of answering questions about the crypto market and trading data**.

To achieve this goal, we will follow **real engineering practices used in modern companies**:

* SAFe Program Increment (PI) Planning
* GitHub-based engineering workflow
* Infrastructure as Code (IaC)
* Distributed data processing with Apache Spark
* Medallion data architecture
* Data pipelines (batch and streaming)
* AI systems using RAG and Agents

---

# The Company: ManTradeCoin

ManTradeCoin is a fictional company that operates as an **intermediary platform for cryptocurrency trading**.

The company processes large volumes of data coming from:

* cryptocurrency price history
* customer trading activity
* buy and sell transactions
* market signals

The company wants to transform this data into **actionable intelligence for traders and investors**.

---

# Mission

ManTradeCoin’s mission is:

> To provide reliable, data-driven intelligence that helps investors understand cryptocurrency markets and make informed trading decisions.

This requires building a **robust data platform capable of ingesting, processing, and analyzing large volumes of financial data**.

---

# Vision

The vision of ManTradeCoin is:

> To become a trusted analytics platform that enables traders to ask complex questions about cryptocurrency markets and receive intelligent answers powered by data and AI.

The long-term goal is to build an **AI assistant that behaves like an expert trader**.

This assistant must combine two types of knowledge:

1. **Trader Skill**
   Understanding trading patterns, market movements, and investment behavior.

2. **Crypto Asset Expertise**
   Understanding the characteristics of each cryptocurrency.

Examples:

Bitcoin behaves differently from Ethereum.
Some coins are highly volatile.
Others behave more like long-term assets.

The AI assistant must combine these perspectives to answer questions such as:

* Which cryptocurrencies generated the highest return over the last years?
* Which customers achieved the best portfolio performance?
* What coins show the highest volatility?
* What trading patterns lead to losses or gains?

To answer these questions, the AI agent must be connected to a **well-designed data platform**.

---

# The Real Problem We Want to Solve

The final objective of the course is:

> Build an AI agent capable of answering questions about cryptocurrency trading using the ManTradeCoin data platform.

To achieve this, the platform must:

1. Ingest historical data.
2. Process streaming trading events.
3. Build structured datasets.
4. Organize data into analytical models.
5. Enable AI systems to query that data.

In other words:

**Before building AI, we must build the data platform.**

---

# Platform Architecture Vision

The ManTradeCoin platform will follow a **modern enterprise data architecture** based on the **Medallion pattern**.

Data flows through the following layers:

Sources
→ Landing
→ Bronze
→ Silver
→ Gold
→ Analytics and AI

### Bronze Layer

Raw data ingestion.

### Silver Layer

Clean and standardized datasets.

### Gold Layer

Business-ready analytical tables.

These tables will later be used by:

* dashboards
* analytics models
* AI agents

---

# Why We Start With PI Planning

In real companies, large engineering efforts begin with **planning and coordination**.

This process is called **PI Planning (Program Increment Planning)** in the SAFe framework.

PI Planning allows teams to:

* align on the business objective
* divide work into workstreams
* organize engineering tasks
* coordinate dependencies

Today we will conduct **PI Planning 1**.

---

# PI Planning 1 — Objective

The objective of PI Planning 1 is:

> Organize the engineering work required to build the ManTradeCoin data platform.

Students will form teams responsible for different **workstreams**.

Each workstream represents a **domain of engineering responsibility**.

---

# Workstreams for the ManTradeCoin Platform

The following workstreams will be created.

---

## Workstream DevOps

### GitHub Platform Organization

Objective:

Create the collaboration structure for the project.

Responsibilities:

* Create the GitHub repository
* Create the GitHub Project board
* Define issue templates
* Organize teams
* Define branch strategy
* Define pull request workflow

---

## Workstream Data Platform Architecture and Delivery

### Data Platform Architecture

Objective:

Design the conceptual architecture of the ManTradeCoin platform.

Responsibilities:

* define platform components
* define data flows
* define medallion architecture
* define dataset structure

Deliverable:

Reference architecture diagram.

### Infrastructure Provisioning (IaC)

Objective:

Provision the platform infrastructure using Infrastructure as Code.

Responsibilities:

* Docker image, containers, compose
* platform provisioning
* environment configuration
* container orchestration

Deliverable:

Automated infrastructure deployment.

---

## Workstream Data Architecture and Engineering

### Apache Spark Training

Objective:

Train the team in distributed data processing.

Responsibilities:

* RDD transformations
* Spark fundamentals
* distributed computation
* Spark job development

Deliverable:

Spark exercises.

### Medallion Data Architecture Design

Objective:

Define how datasets are organized across Bronze, Silver, and Gold layers.

Responsibilities:

* dataset definitions
* schema design
* naming conventions
* storage structure

Deliverable:

Medallion architecture specification.

### Batch Bronze Pipelines

Objective:

Ingest historical datasets.

Responsibilities:

* batch ingestion
* schema detection
* data cataloging
* historical dataset ingestion

Deliverable:

Bronze batch pipelines.

### Streaming Bronze Pipelines

Objective:

Process buy/sell events in real time.

Responsibilities:

* streaming ingestion
* event processing
* streaming storage

Deliverable:

Streaming pipelines.

### Silver Layer Implementation

Objective:

Create cleaned and standardized datasets.

Responsibilities:

* schema enforcement
* data cleaning
* transformation pipelines

Deliverable:

Silver tables.

### Gold Dimensions Tables

Objective:

Create analytical dimension tables.

Examples:

dim_date
dim_customer
dim_coin
dim_coin_type

Deliverable:

dimension tables.

### Gold Fact Table

Objective:

Create the core analytical dataset.

Table:

fact_crypto_market

This table represents the **grain of trading transactions**.

Deliverable:

fact table.

### Partitioning and Optimization

Objective:

Improve platform performance.

Responsibilities:

* partitioning strategy
* query optimization
* storage efficiency

Deliverable:

optimized data platform.

---

## Workstream AI Architecture and Engineering

### AI Agent, RAG and MCP

Objective:

Build the final intelligent system.

Responsibilities:

* RAG knowledge base
* AI agent development
* integration with the data platform

Deliverable:

ManTradeCoin AI assistant.

---

# Final Outcome of the Course

By the end of the course, students will have built:

* a real data platform
* a complete analytics dataset
* an AI-powered assistant

Students will understand how **data platforms enable intelligent systems**.

---

# What Happens Next

In the next activity we will begin **PI Planning 1**.

Students will:

1. Access to the private upstream repo in the **MAHG-Enterprise-Data-Lab** organization
2. Your own **fork** under your personal GitHub account (or an optional team org)
3. A `dev` branch
4. A PI-1 backlog created as GitHub Issues (with acceptance criteria + story points)
5. A GitHub Project board to manage your work

This will simulate the beginning of a **real enterprise data platform program**.

---

# IMPORTANT: Upstream Repository is Private

The upstream repository is:

- Organization: `MAHG-Enterprise-Data-Lab`
- Repository: `mahg_bigdata_training_lab` (Private)

Because it is **private**, you **cannot fork it** until you are granted access.

---

# Before Next Class Mandatory to do:

### Student Action (Required)

Send your **GitHub username** to Manuel via the channel indicated in class (Blackboard / message / email).

Use this exact format:

- Full Name:
- GitHub Username:
- Preferred mode:
  - Individual fork (recommended)
  - Group/Team collaboration (optional)

Example:

- Full Name: Jane Doe  
- GitHub Username: janedoe  
- Preferred mode: Individual fork

### Instructor Action (Manuel)

Manuel will:

- Invite you to the `MAHG-Enterprise-Data-Lab` organization OR directly to the private repository
- Confirm when access has been granted