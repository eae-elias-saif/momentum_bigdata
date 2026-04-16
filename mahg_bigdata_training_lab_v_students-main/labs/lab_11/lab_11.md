MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 11 — Building a Multi-Agent RAG Runtime

## ManTradeCoin Intelligence Agent (Local AI)

### Objective

In this lab you will build a **local multi-agent AI system** capable of answering questions about the **crypto market, portfolios, financial performance, and risk management**.

The system will use:

* **Local LLM runtime** (llama.cpp)
* **RAG (Retrieval Augmented Generation)**
* **FAISS vector search**
* **SentenceTransformers embeddings**
* **Domain knowledge retrieval**
* **Agent routing to specialized experts**

At the end of the lab you will have a **fully functional AI assistant** that can answer questions using **structured domain knowledge**.

This agent will later be integrated with the **ManTradeCoin Lakehouse Gold layer in LAB 12**.

---

# Architecture Overview

The agent architecture implemented in this lab follows this pattern:

```
User Question
      │
      ▼
Agent Router
(classifies question)
      │
      ▼
Specialist Agent
(market / portfolio / risk / finance)
      │
      ▼
RAG Retrieval
(FAISS vector search)
      │
      ▼
Relevant Knowledge Documents
      │
      ▼
Prompt Assembly
      │
      ▼
Local LLM (llama.cpp)
      │
      ▼
Grounded Answer with Citations
```

This design simulates how **enterprise AI assistants operate in real data platforms**.

---

# Technologies Used

| Technology                     | Purpose                  |
| ------------------------------ | ------------------------ |
| llama.cpp                      | Local LLM inference      |
| SentenceTransformers           | Text embeddings          |
| FAISS                          | Vector similarity search |
| Python                         | Agent runtime            |
| Retrieval Augmented Generation | Grounded answers         |
| Multi-Agent routing            | Specialist AI reasoning  |

---

# Lab Folder Structure

Create the following structure.

```
lab_11_agent_runtime
│
├── README.md
├── requirements.txt
│
├── knowledge
│   ├── market
│   │   ├── volatility_definition.txt
│   │   ├── market_shocks.txt
│   │   └── trend_interpretation.txt
│   │
│   ├── portfolio
│   │   ├── diversification_policy.txt
│   │   ├── buy_sell_hold_guidelines.txt
│   │   └── portfolio_rebalancing.txt
│   │
│   ├── risk
│   │   ├── drawdown_definition.txt
│   │   ├── concentration_risk.txt
│   │   └── risk_alert_rules.txt
│   │
│   └── finance
│       ├── fee_model.txt
│       ├── revenue_kpis.txt
│       └── transaction_economics.txt
│
├── runtime
│   └── rag
│       ├── rag_index_build_or_load.py
│       ├── rag_ask.py
│       ├── agent_router.py
│       ├── faiss.index
│       └── meta.json
│
└── services
    └── llama
        └── docker-compose.yml
```

---

# Step 1 — Install Dependencies

Create:

```
requirements.txt
```

```txt
sentence-transformers
faiss-cpu
numpy
requests
```

Install:

```bash
pip install -r requirements.txt
```

---

# Step 2 — Start the Local LLM

Navigate to:

```
services/llama
```

Example docker compose:

```yaml
version: "3.9"

services:

  llama:
    image: ghcr.io/ggerganov/llama.cpp:server
    container_name: llama_server
    ports:
      - "8080:8080"
    volumes:
      - ./models:/models
    command: >
      -m /models/mistral-7b-instruct.gguf
      --host 0.0.0.0
      --port 8080
      --n-gpu-layers 0
```

Start the model:

```bash
docker compose up -d
```

Verify:

```
http://localhost:8080
```

---

# Step 3 — Build the Vector Knowledge Index

Create:

```
runtime/rag/rag_index_build_or_load.py
```

This script:

1. Reads all `.txt` files from `knowledge/`
2. Generates embeddings
3. Stores vectors in FAISS
4. Saves metadata

Run:

```bash
python runtime/rag/rag_index_build_or_load.py
```

Expected output:

```
Indexed documents: 12
FAISS index saved
```

---

# Step 4 — Agent Router

Create:

```
runtime/rag/agent_router.py
```

```python
from typing import Dict

AGENTS: Dict[str, Dict[str, str]] = {

    "market_analyst": {
        "title": "Crypto Market Analyst",
        "retrieval_hint": "coin price volatility trend market shock momentum historical performance",
        "style": "Explain market behavior, volatility patterns, price movements and trend interpretation."
    },

    "portfolio_advisor": {
        "title": "Portfolio Advisor",
        "retrieval_hint": "customer portfolio diversification return holdings buy sell hold strategy",
        "style": "Focus on portfolio composition, diversification and investment strategy."
    },

    "risk_officer": {
        "title": "Risk Officer",
        "retrieval_hint": "drawdown concentration risk exposure volatility loss alert",
        "style": "Focus on downside risk, drawdown, concentration risk and exposure levels."
    },

    "financial_controller": {
        "title": "Financial Controller",
        "retrieval_hint": "platform revenue fees transaction profitability kpi margin",
        "style": "Explain revenue metrics, transaction economics and financial KPIs."
    }

}


def get_agent_config(agent_name: str) -> Dict[str, str]:
    return AGENTS.get(agent_name, AGENTS["market_analyst"])


def route_question(question: str) -> str:

    q = question.lower()

    if any(k in q for k in ["revenue", "fee", "profit", "margin", "kpi"]):
        return "financial_controller"

    if any(k in q for k in ["risk", "drawdown", "exposure", "concentration"]):
        return "risk_officer"

    if any(k in q for k in ["portfolio", "diversification", "holdings", "strategy"]):
        return "portfolio_advisor"

    if any(k in q for k in ["price", "trend", "market", "coin", "volatility"]):
        return "market_analyst"

    return "market_analyst"
```

> **Note:** The full production-ready implementation of `agent_router.py` (with extended keyword lists and richer agent metadata) is provided in **lab_11.2.md**. Use that version when running the exercises.

---

# Step 5 — RAG Question Engine

Create:

```
runtime/rag/rag_ask.py
```

This script:

1. Routes question to specialist agent
2. Retrieves relevant knowledge documents
3. Builds the prompt
4. Calls the LLM
5. Produces a grounded answer

Run:

```bash
python runtime/rag/rag_ask.py
```

Example question:

```
Which factors influence crypto market volatility?
```

Example output:

```
Agent selected: Crypto Market Analyst

Answer:

Market volatility is influenced by liquidity changes,
market shocks, and trading volume fluctuations.

Sources:
knowledge/market/volatility_definition.txt
knowledge/market/market_shocks.txt
```

---

# Step 6 — Test the Agent

Example questions:

### Market

```
What causes strong volatility in crypto markets?
```

### Portfolio

```
Why is diversification important in a crypto portfolio?
```

### Risk

```
What is a dangerous drawdown level for a crypto investor?
```

### Finance

```
How does a trading platform generate revenue?
```

Observe how the **agent router selects the specialist**.

---

# Step 7 — Understanding Retrieval

The agent does not memorize knowledge.

Instead it retrieves **relevant documents dynamically**.

Example retrieval result:

```
Top documents retrieved:

1 volatility_definition.txt
2 market_shocks.txt
3 trend_interpretation.txt
```

This ensures answers remain **grounded in verifiable knowledge**.

---

# Step 8 — Inspect the FAISS Index

Check generated files:

```
faiss.index
meta.json
```

These represent the **vector memory of the agent**.

---

# Step 9 — Add New Knowledge

Create a new file:

```
knowledge/market/liquidity_crisis.txt
```

Example content:

```
Liquidity crises occur when a large number of investors
attempt to sell assets simultaneously, causing sharp
price drops due to insufficient buyers.
```

Rebuild the index:

```bash
python runtime/rag/rag_index_build_or_load.py
```

Ask again:

```
What happens during a liquidity crisis?
```

---

# Step 10 — Observing Agent Behavior

Students should analyze:

* agent selection
* retrieved documents
* answer grounding
* citations
* prompt construction

This demonstrates **how AI systems operate in production architectures**.

---

# Key Learning Outcomes

Students will understand:

### Local AI infrastructure

Running LLMs locally without external APIs.

### Retrieval Augmented Generation

Why RAG prevents hallucinations.

### Vector search

How FAISS enables semantic retrieval.

### Agent specialization

Why AI assistants should route tasks to expert agents.

### Knowledge grounding

How AI answers should cite data sources.

---

# What Comes Next (LAB 12)

In this lab the agent uses **static domain knowledge**.

In **LAB 12** we will integrate the agent with the **ManTradeCoin Lakehouse Gold layer**.

The agent will be able to answer questions such as:

* Which customers have the highest crypto exposure?
* What coins generated the most trading fees?
* Which portfolios show dangerous concentration risk?
* Which coins are most volatile in the last quarter?

To do this we will:

* query Gold tables with Spark
* export analytical summaries
* add those summaries to the RAG knowledge base
* rebuild the FAISS index
* allow the agent to reason on **real data platform outputs**

---

# Real-World Perspective

This architecture mirrors modern **Enterprise AI systems**:

```
Data Platform (Lakehouse)
        │
        ▼
Trusted Analytics (Gold Layer)
        │
        ▼
AI Retrieval Layer
        │
        ▼
Specialized Agents
        │
        ▼
Business Decision Support
```

This is the foundation of **AI-powered data platforms**.
