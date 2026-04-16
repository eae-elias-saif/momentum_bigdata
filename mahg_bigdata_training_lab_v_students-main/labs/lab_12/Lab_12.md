MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 12 — ManTradeCoin Lakehouse Intelligence Assistant

## Integrating the AI Agent with the Gold Layer

---

# Position in the ManTradeCoin Architecture

```
LAB 5  → Bronze ingestion
LAB 6  → Silver trusted datasets
LAB 7  → Gold dimensions
LAB 8  → Gold fact tables
LAB 9  → Streaming ingestion
LAB 10 → Performance engineering
LAB 11 → Multi-agent RAG runtime (static knowledge)
LAB 12 → Lakehouse-grounded AI agent ← YOU ARE HERE
```

In **LAB 11** you built a local multi-agent RAG system that answers questions using curated domain knowledge files.

In **LAB 12** you will connect that system to the **ManTradeCoin Gold layer**, allowing the agent to answer questions using **real analytical outputs from the data platform**.

This is the final step: your AI assistant becomes a **Lakehouse Intelligence Agent**.

---

# What Changes in LAB 12

| Component | LAB 11 | LAB 12 |
|---|---|---|
| Knowledge source | Static `.txt` conceptual files | Static files + Gold-derived summaries |
| Data origin | Manually written | Exported from Gold parquet tables |
| Agent awareness | Concepts only | Concepts + real platform analytics |
| Export script | None | `export_gold_summaries.py` |
| Index | Built once from conceptual files | Rebuilt after each Gold export |

---

# Architecture

```
ManTradeCoin Gold Layer
  fact_customer_transaction
  fact_crypto_market
  dim_customer  dim_coin_type  dim_date  ...
          │
          ▼
export_gold_summaries.py
  (PySpark local — reads Gold parquets)
          │
          ▼
knowledge/
  market/    coin_volatility_report.txt
             market_trend_summary.txt
  portfolio/ customer_trading_activity.txt
             coin_exposure_summary.txt
  risk/      concentration_risk_report.txt
             high_value_transaction_alerts.txt
  financial/ platform_revenue_summary.txt
             top_coins_by_volume.txt
          │
          ▼
rag_index_build_or_load.py
  (rebuilds FAISS with all files)
          │
          ▼
rag_ask.py + llama.cpp
  (enriched multi-agent answers)
```

---

# Prerequisites

Before starting LAB 12:

* LAB 11 is complete and tested
* llama.cpp is running at `http://localhost:8080`
* The ManTradeCoin Gold layer exists (LABs 7 and 8 completed)
* `pyspark` is installed in your Python environment

---

# Install Additional Dependencies

Add `pyspark` to `requirements.txt`:

```txt
sentence-transformers
faiss-cpu
numpy
requests
pyspark
```

Install:

```bash
pip install pyspark
```

---

# Folder Structure After LAB 12

The following file is added to the existing LAB 11 runtime:

```
lab_11_agent_runtime/
├── requirements.txt
├── knowledge/
│   ├── market/
│   │   ├── volatility_definition.txt        ← LAB 11
│   │   ├── market_shocks.txt                ← LAB 11
│   │   ├── coin_volatility_report.txt       ← LAB 12 (generated)
│   │   └── market_trend_summary.txt         ← LAB 12 (generated)
│   ├── portfolio/
│   │   ├── diversification_principles.txt   ← LAB 11
│   │   ├── customer_trading_activity.txt    ← LAB 12 (generated)
│   │   └── coin_exposure_summary.txt        ← LAB 12 (generated)
│   ├── risk/
│   │   ├── drawdown_definition.txt          ← LAB 11
│   │   ├── concentration_risk_report.txt    ← LAB 12 (generated)
│   │   └── high_value_transaction_alerts.txt← LAB 12 (generated)
│   └── financial/
│       ├── fee_structure.txt                ← LAB 11
│       ├── platform_revenue_summary.txt     ← LAB 12 (generated)
│       └── top_coins_by_volume.txt          ← LAB 12 (generated)
├── runtime/
│   └── rag/
│       ├── agent_router.py
│       ├── rag_index_build_or_load.py
│       ├── rag_ask.py
│       ├── export_gold_summaries.py         ← LAB 12 (new script)
│       ├── faiss.index
│       └── meta.json
└── services/
    └── llama/
        └── docker-compose.yml
```

---

# Step 1 — Inspect the Gold Layer

Before exporting, verify the Gold tables exist and contain data.

Open a Python terminal (or Jupyter notebook if convenient) and run a quick check:

```python
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("LAB_12_Gold_Inspection")
    .master("local[*]")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")

GOLD_BASE = "/home/jovyan/work/data/data_lake/gold"

fact_tx   = spark.read.parquet(f"{GOLD_BASE}/fact_customer_transaction")
fact_mkt  = spark.read.parquet(f"{GOLD_BASE}/fact_crypto_market")
dim_cust  = spark.read.parquet(f"{GOLD_BASE}/dim_customer")
dim_coin  = spark.read.parquet(f"{GOLD_BASE}/dim_coin_type")

print("fact_customer_transaction:", fact_tx.count(), "rows")
print("fact_crypto_market:",        fact_mkt.count(), "rows")
print("dim_customer:",              dim_cust.count(), "rows")
print("dim_coin_type:",             dim_coin.count(), "rows")
```

Expected output:

```
fact_customer_transaction: XXXX rows
fact_crypto_market:        XXXX rows
dim_customer:              XXXX rows
dim_coin_type:             XXXX rows
```

If any table is empty or missing, complete LABs 7 and 8 before continuing.

---

# Step 2 — Generate Gold Analytical Summaries

Create:

```
runtime/rag/export_gold_summaries.py
```

The full ready-to-paste script is provided in **lab_12.2.md**.

This script:

1. Connects to PySpark in local mode
2. Reads all required Gold parquet tables
3. Runs 4 aggregation blocks (market, portfolio, risk, financial)
4. Writes 8 structured `.txt` summary files into `knowledge/`

Run from the project root:

```bash
python runtime/rag/export_gold_summaries.py
```

If your Gold tables are at a different path, set the `GOLD_BASE` environment variable first:

```bash
GOLD_BASE=/your/path/to/gold python runtime/rag/export_gold_summaries.py
```

Expected output:

```
=== LAB 12 — Gold Summary Export ===

[1/4] Exporting market summaries...
  Written: .../knowledge/market/coin_volatility_report.txt
  Written: .../knowledge/market/market_trend_summary.txt
[2/4] Exporting portfolio summaries...
  Written: .../knowledge/portfolio/customer_trading_activity.txt
  Written: .../knowledge/portfolio/coin_exposure_summary.txt
[3/4] Exporting risk summaries...
  Written: .../knowledge/risk/concentration_risk_report.txt
  Written: .../knowledge/risk/high_value_transaction_alerts.txt
[4/4] Exporting financial summaries...
  Written: .../knowledge/financial/platform_revenue_summary.txt
  Written: .../knowledge/financial/top_coins_by_volume.txt

=== Export complete. Knowledge base enriched. ===
Next step: python runtime/rag/rag_index_build_or_load.py
```

### Inspect one generated file

Open any generated summary to verify the content:

```bash
cat knowledge/market/coin_volatility_report.txt
```

Example content:

```
[DOMAIN: market | GENERATED: 2026-04-08]
TITLE: Coin Volatility Report

This report summarizes price volatility indicators per coin derived from the Gold market fact table.

Top 10 coins by price standard deviation (closing price):

  BTC: price_stddev=1842.50 USDT, avg_intraday_range=312.10 USDT, avg_daily_change=0.0023%, observed over 365 days.
  ETH: price_stddev=124.30 USDT, avg_intraday_range=21.40 USDT, avg_daily_change=0.0018%, observed over 365 days.
  ...

SOURCE: fact_crypto_market JOIN dim_coin_type | Gold Layer | ManTradeCoin Platform
```

---

# Step 3 — Rebuild the Retrieval Index

Now that the knowledge base has 8 new files, rebuild the FAISS vector index so the agent can retrieve them.

Run:

```bash
python runtime/rag/rag_index_build_or_load.py
```

Expected output:

```
Loaded X documents from knowledge/
Built FAISS index with X vectors
Saved faiss.index and meta.json
```

The index now contains **both** the original LAB 11 conceptual files and the new LAB 12 Gold-derived summaries.

---

# Step 4 — Verify llama.cpp Is Running

Confirm the LLM server is up:

```bash
curl http://localhost:8080/v1/models
```

If not running, start it from `services/llama/`:

```bash
docker compose up -d
```

---

# Step 5 — Ask Business Questions

Run the agent:

```bash
python runtime/rag/rag_ask.py
```

The agent can now answer both conceptual and data-grounded questions.

### Market questions

```
Which coins currently show the highest price volatility?
```

```
What are the best and worst performing coins on the platform?
```

### Portfolio questions

```
Which customers are the most active traders on the platform?
```

```
Which coins represent the highest portfolio exposure across all customers?
```

### Risk questions

```
Are there customers with dangerous concentration in a single coin?
```

```
What are the highest gross-value transactions recorded on the platform?
```

### Financial questions

```
What is the platform's total trading volume?
```

```
Which coins generate the most revenue for the platform?
```

---

# Step 6 — Validate Grounding

For each answer, inspect the retrieved sources printed at the bottom of the output.

Check:

* Does the answer reference the correct summary file?
* Does the reasoning align with the data in that file?
* Did the model invent any number that is not in the source?

Example expected output:

```
Agent selected: Risk Officer

Answer:

Three customers show concentration above 60% in a single asset.
Customer ID CX-004 holds 73% of their trades in BTC, which represents
significant downside exposure if Bitcoin experiences a sustained price drop.

Sources:
knowledge/risk/concentration_risk_report.txt
knowledge/risk/drawdown_definition.txt
```

If the sources listed do not match the answer content, the agent is hallucinating. This is a known limitation of RAG systems with imprecise retrieval and is explored in the exercises.

---

# What You Built

By completing LAB 12 you have:

* extracted analytical insights from Gold parquet tables using PySpark
* transformed structured data into agent-readable text summaries
* enriched the RAG knowledge base with real platform analytics
* rebuilt the semantic retrieval index
* demonstrated that the agent can now answer questions grounded in actual data platform outputs

---

# What Comes Next

Future evolutions of this architecture could include:

* **Direct SQL generation** — the agent generates Spark SQL and queries tables in real time
* **Hybrid retrieval** — combining vector search with structured query results
* **Multi-step reasoning** — the agent decomposes questions into sub-queries before answering
* **Automated re-enrichment** — the export script runs on a schedule after each Gold layer refresh
* **Agent memory** — the agent tracks conversation history and refines its answers

---

# Real-World Perspective

```
Operational Data
      ↓
Data Platform (Lakehouse)
      ↓
Curated Analytics (Gold Layer)
      ↓
export_gold_summaries.py
      ↓
AI Retrieval Layer (FAISS)
      ↓
Specialized Agents (Router)
      ↓
Local LLM (llama.cpp)
      ↓
Grounded Business Answers
```

This is the foundation of **AI-powered data platforms** where analytics and intelligent assistants operate together to support business decisions.
