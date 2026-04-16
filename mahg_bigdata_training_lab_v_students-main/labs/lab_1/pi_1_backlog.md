MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# ManTradeCoin

## Enterprise Data Platform Simulation

---

# PI 1 Program Backlog

## Program Increment 1

### Objective

Build the **first operational version of the ManTradeCoin Data Platform** capable of:

* ingesting historical cryptocurrency data
* processing trading events
* building analytical datasets
* enabling AI systems to query platform data

This PI focuses on building the **foundation of the platform**.

---

# PI 1 Business Objective

Deliver a **functional data platform capable of answering analytical questions about cryptocurrency trading behavior**.

The platform must support:

* batch data ingestion
* streaming data ingestion
* medallion data architecture
* analytical data models
* AI integration

---

# Workstream Overview

The program will be divided into **four engineering workstreams**.

| Workstream                 | Description                                             |
| -------------------------- | ------------------------------------------------------- |
| DevOps                     | GitHub collaboration structure and engineering workflow |
| Data Platform Architecture | Platform design and infrastructure provisioning         |
| Data Engineering           | Data pipelines and data models                          |
| AI Engineering             | AI agent capable of answering questions                 |

---

# Workstream DevOps

## Epic: Platform Collaboration Setup

### User Story DEVOPS-1

**As a** platform engineer
**I want** a centralized GitHub repository structure
**So that** all teams collaborate on the same codebase.

Story Points: 3

Acceptance Criteria:

* GitHub organization created
* repository created
* README initialized
* repository accessible to all students

---

### User Story DEVOPS-2

**As a** development team
**I want** a GitHub Project board
**So that** we can track work items and progress.

Story Points: 3

Acceptance Criteria:

* GitHub Project created
* columns defined (Backlog, Ready, In Progress, Review, Done)
* stories added to backlog

---

### User Story DEVOPS-3

**As a** team
**I want** a pull request workflow
**So that** all changes are reviewed before merging.

Story Points: 5

Acceptance Criteria:

* branch naming strategy defined
* pull request template created
* code review required before merge

---

# Workstream Data Platform Architecture

## Epic: Platform Architecture Design

### User Story ARCH-1

**As a** data architect
**I want** a conceptual architecture for the ManTradeCoin platform
**So that** teams understand the platform components and data flows.

Story Points: 5

Acceptance Criteria:

* architecture diagram created
* medallion architecture defined
* data sources identified

---

### User Story ARCH-2

**As a** platform engineer
**I want** a docker-based environment
**So that** students can run the platform locally.

Story Points: 8

Acceptance Criteria:

* docker-compose environment created
* Spark cluster available
* platform starts successfully

---

### User Story ARCH-3

**As a** platform engineer
**I want** infrastructure defined as code
**So that** the environment can be provisioned automatically.

Story Points: 8

Acceptance Criteria:

* Docker Compose environment created
* infrastructure deployable
* environment reproducible

---

# Workstream Data Engineering

## Epic: Data Processing Platform

---

## Feature: Apache Spark Training

### User Story DATA-1

**As a** data engineer
**I want** to learn basic Spark transformations
**So that** I can process large datasets.

Story Points: 5

Acceptance Criteria:

Students implement:

* parallelize
* take
* map (lambda)
* filter (lambda)
* key/value flip
* groupByKey
* aggregation
* average calculation

---

## Feature: Medallion Architecture

### User Story DATA-2

**As a** data engineer
**I want** a defined medallion architecture
**So that** datasets are organized correctly.

Story Points: 5

Acceptance Criteria:

* Bronze layer defined
* Silver layer defined
* Gold layer defined
* data lake structure implemented

---

## Feature: Batch Bronze Pipelines

### User Story DATA-3

**As a** data engineer
**I want** to ingest historical crypto datasets
**So that** the platform has historical market data.

Story Points: 8

Acceptance Criteria:

* datasets loaded into Bronze layer
* schema detected
* ingestion metadata added

---

## Feature: Streaming Bronze Pipelines

### User Story DATA-4

**As a** data engineer
**I want** to process buy and sell events using streaming
**So that** trading events are captured in real time.

Story Points: 8

Acceptance Criteria:

* streaming pipeline implemented
* streaming events stored in Bronze
* checkpointing enabled

---

## Feature: Silver Layer

### User Story DATA-5

**As a** data engineer
**I want** to create cleaned datasets
**So that** analytical queries are reliable.

Story Points: 8

Acceptance Criteria:

* schema enforced
* invalid records removed
* duplicates eliminated

---

## Feature: Gold Data Model

### User Story DATA-6

**As a** data engineer
**I want** analytical dimension tables
**So that** business queries are possible.

Story Points: 5

Acceptance Criteria:

tables created:

* dim_customer
* dim_coin
* dim_coin_type
* dim_date
* dim_economic
* dim_country
* dim_food_preference
* dim_marital_status

---

### User Story DATA-7

**As a** data engineer
**I want** a fact table for trading activity
**So that** trading analytics can be performed.

Story Points: 8

Acceptance Criteria:

* fact_customer_transaction created
* fact_crypto_market created
* joins to dimension tables validated

---

## Feature: Platform Optimization

### User Story DATA-8

**As a** data engineer
**I want** optimized partitioning strategies
**So that** queries run efficiently.

Story Points: 5

Acceptance Criteria:

* fact tables partitioned by date
* query performance improved

---

# Workstream AI Engineering

## Epic: AI Trading Assistant

### User Story AI-1

**As a** user
**I want** to ask questions about trading data
**So that** I can understand market behavior.

Story Points: 8

Acceptance Criteria:

* RAG knowledge base created
* platform documentation indexed

---

### User Story AI-2

**As a** trader
**I want** an AI assistant that understands crypto data
**So that** I can obtain insights quickly.

Story Points: 13

Acceptance Criteria:

* agent implemented
* agent queries platform datasets
* answers generated based on data

---

# PI 1 Success Criteria

PI 1 will be successful if:

* the data platform is operational
* Bronze, Silver and Gold layers exist
* analytical datasets are queryable
* an AI assistant can answer questions about trading data

---

# PI 1 Estimated Total Story Points

Approximate total: **~100 story points**

This represents the engineering effort required to build the **first version of the ManTradeCoin platform**.

---

# Next Step in Class

Students will now:

1. Form teams
2. Choose workstreams
3. Assign user stories
4. Create GitHub issues

This simulates the beginning of a **real enterprise data platform program**.