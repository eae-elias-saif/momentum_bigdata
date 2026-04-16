MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---
# LAB 11 — README

## ManTradeCoin Multi-Agent RAG Runtime

### Overview

LAB 11 introduces the first full Artificial Intelligence component of the ManTradeCoin learning journey.

Until this point, the course has focused on building the platform, ingesting data, processing batch and streaming pipelines, shaping Silver data, and producing Gold analytical structures. In this lab, the focus shifts toward a new layer: an **AI runtime capable of understanding questions, retrieving relevant business knowledge, and generating grounded answers**.

This lab is intentionally designed as an **isolated agent runtime**. It does not yet query the ManTradeCoin Lakehouse directly. Instead, it teaches the foundational mechanics required to build a trustworthy enterprise AI assistant:

* specialist agents
* routing logic
* retrieval augmented generation
* vector search
* prompt assembly
* local LLM inference
* grounded answering with sources

This makes LAB 11 the bridge between **data platform engineering** and **AI-powered business interaction**.

---

## Main Objective

The goal of LAB 11 is to build and understand a **local multi-agent RAG assistant** for ManTradeCoin.

The assistant is designed to answer questions related to four business perspectives:

* crypto market behavior
* customer portfolio interpretation
* investment risk
* platform financial performance

Rather than relying on generic LLM behavior, the assistant is structured around a controlled architecture where:

1. a question is received,
2. a specialist agent is selected,
3. relevant knowledge is retrieved,
4. the final prompt is assembled with that context,
5. the local LLM produces a grounded answer.

This is a much more realistic enterprise pattern than simply asking an LLM random questions.

---

## Why This Lab Matters

In real organizations, AI assistants cannot be trusted if they answer only from general model memory.

A platform-oriented AI assistant must:

* know which business role should answer the question,
* retrieve trusted contextual knowledge,
* explain answers in a controlled way,
* provide traceability to the source material.

LAB 11 teaches exactly that.

Students should finish this lab understanding that a useful enterprise agent is not “just a chatbot.”
It is a **composed runtime** made of multiple cooperating parts.

---

## What This Lab Contains

This lab is built around three main Python files. Together, they form the complete RAG runtime.

Those three files are:

* `agent_router.py`
* `rag_index_build_or_load.py`
* `rag_ask.py`

Each file has a distinct responsibility in the architecture.

---

# 1. `agent_router.py`

### Purpose

This file defines the **specialist agent model** of the lab.

Its responsibility is to decide **who should answer the question**.

Instead of sending every question to a single generic assistant, the runtime simulates a more advanced enterprise pattern: different business domains are represented by different specialist agents.

In this lab, the agent router works with four specialist roles:

* **Market Analyst**
* **Portfolio Advisor**
* **Risk Officer**
* **Financial Controller**

Each specialist represents a different interpretation lens over the ManTradeCoin business.

---

### What it does

This file contains two key ideas.

#### Agent definitions

It describes each specialist agent with information such as:

* the role name
* the purpose of the agent
* the type of business topics it should focus on
* retrieval hints that help guide document search
* a communication style that shapes the tone and scope of the answer

This means the system is not only choosing an agent name. It is also choosing a reasoning perspective.

#### Routing logic

The router examines the user question and determines which specialist should respond.

For example:

* questions about volatility, prices, or trends are routed to the market specialist
* questions about diversification, holdings, or customer portfolios are routed to the portfolio specialist
* questions about drawdown, exposure, or losses are routed to the risk specialist
* questions about fees, profitability, or revenue are routed to the financial specialist

This is the first orchestration layer of the whole runtime.

---

### Why it is important

This file teaches students a fundamental concept in enterprise AI architecture:

**not every question should be answered by the same general-purpose logic.**

Different questions require different perspectives, and routing is what allows the runtime to behave like a system of business specialists rather than a single undifferentiated assistant.

In later labs, this idea can evolve into more advanced forms such as classifier-based routing, LLM-based routing, or agent collaboration patterns.

---

# 2. `rag_index_build_or_load.py`

### Purpose

This file is responsible for transforming the raw business knowledge into a searchable vector knowledge base.

Its role is to prepare the **retrieval memory** of the assistant.

The system cannot retrieve useful context unless the knowledge documents have first been indexed.
This file performs that preparation step.

---

### What it does

This file works as the indexing engine of the lab.

Its process is conceptually simple but extremely important:

#### Discover knowledge documents

It scans the knowledge folders and finds all the text documents available for the assistant.

These documents represent the curated business knowledge used in LAB 11.

Examples include concepts related to:

* market volatility
* market shocks
* portfolio diversification
* portfolio rebalancing
* drawdown
* concentration risk
* fee logic
* financial KPIs

#### Read and structure the documents

Once found, each document is read and organized as an internal record that includes:

* the text itself
* the source path
* the business category
* the internal identifier

This creates the metadata layer of the retrieval system.

#### Generate embeddings

The file then converts each knowledge document into a numerical vector representation using an embedding model.

This step is what allows the assistant to search semantically, not just by exact keywords.

So instead of looking for exact word matches, the runtime can search for conceptual similarity.

#### Build the FAISS index

After generating the embeddings, the script stores them in a FAISS vector index.

This becomes the semantic retrieval engine used later when the user asks a question.

#### Save metadata

Finally, the script saves the document metadata separately so the runtime can later recover:

* which file was retrieved
* which business category it belongs to
* what text content should be inserted into the final prompt

---

### Why it is important

This file teaches the students how raw knowledge becomes machine-searchable knowledge.

Without this step, the assistant would have no retrieval layer and therefore no proper RAG behavior.

It also introduces an essential enterprise AI concept:

**before an agent can answer grounded questions, knowledge must be indexed and made retrievable.**

This is one of the most important differences between a simple chatbot and a real retrieval-based assistant.

---

# 3. `rag_ask.py`

### Purpose

This file is the main execution engine of the assistant.

It orchestrates the full flow from **question to answer**.

If `agent_router.py` decides the specialist and `rag_index_build_or_load.py` prepares the semantic memory, then `rag_ask.py` is the file that actually performs the complete business interaction.

This is the heart of the runtime.

---

### What it does

This file executes the end-to-end RAG process.

#### Load the retrieval assets

It begins by loading the vector index and the metadata generated previously.

This gives the runtime access to the stored knowledge memory.

#### Classify the question

It sends the user question to the agent router and receives the selected specialist.

This determines the answering perspective for the rest of the flow.

#### Retrieve relevant knowledge

Using the question plus the specialist retrieval hints, the file searches the FAISS index and finds the most relevant knowledge documents.

These retrieved documents provide the factual basis for the answer.

#### Build the final prompt

Once the relevant documents are selected, the file assembles the final prompt.

That prompt includes:

* the user question
* the selected specialist role
* the specialist style and instructions
* the retrieved contextual documents
* grounding rules
* answer format guidance

This is a key teaching point: the final answer is not generated from the question alone.
It is generated from a carefully assembled prompt containing both the question and the retrieved context.

#### Call the local LLM

The file sends the prompt to the local LLM runtime.

This means the agent can run locally without depending on an external cloud AI service.

#### Return the grounded answer

Finally, it prints the answer, the selected agent, and the retrieved source files.

This gives students visibility into the internal decision flow of the assistant.

---

### Why it is important

This file brings together all the concepts of the lab:

* orchestration
* retrieval
* prompting
* local inference
* traceability

It shows students that a good AI answer is usually the result of a pipeline, not a single model call.

It also reinforces one of the most important principles in enterprise AI:

**the answer must be grounded in retrievable, inspectable source knowledge.**

---

## How the Three Files Work Together

The three files form a sequence of responsibilities.

### Step 1 — Knowledge preparation

`rag_index_build_or_load.py` builds the semantic retrieval memory.

### Step 2 — Specialist selection

`agent_router.py` determines which business specialist should respond.

### Step 3 — Grounded answer generation

`rag_ask.py` retrieves the relevant knowledge, builds the prompt, calls the model, and returns the final answer.

This means the complete logic of LAB 11 can be understood as:

1. prepare knowledge,
2. classify the question,
3. retrieve context,
4. generate a grounded answer.

That is the core of a RAG runtime.

---

## Business Domains Covered in LAB 11

The assistant in this lab is organized around four ManTradeCoin-oriented business perspectives.

### Market perspective

Focused on:

* volatility
* price changes
* market shocks
* liquidity effects
* trends and momentum

### Portfolio perspective

Focused on:

* holdings
* diversification
* rebalancing
* allocation logic
* buy, sell, or hold reasoning

### Risk perspective

Focused on:

* drawdown
* concentration risk
* downside exposure
* alert interpretation
* stress thinking

### Finance perspective

Focused on:

* platform fees
* revenue generation
* transaction economics
* margin logic
* financial KPIs

This makes the assistant feel much closer to a business intelligence support system than to a generic chatbot.

---

## What Students Are Expected to Learn

By the end of LAB 11, students should understand:

* what a RAG architecture is
* why retrieval improves trustworthiness
* how vector search enables semantic matching
* why specialist routing improves answer quality
* how prompt engineering shapes AI behavior
* why source traceability matters
* why local AI infrastructure can be useful in controlled educational or enterprise environments

Most importantly, they should understand that enterprise AI is not magic.
It is architecture.

---

## What LAB 11 Does Not Yet Do

This lab intentionally stops before integrating with the ManTradeCoin Lakehouse.

The assistant in LAB 11 works with curated knowledge documents only.
It does not yet read Gold tables or consume analytical outputs from the platform.

That separation is deliberate.

The purpose of LAB 11 is to teach the AI runtime in isolation first, so students clearly understand:

* routing
* indexing
* retrieval
* prompt assembly
* grounded generation

before adding the extra complexity of live data integration.

---

## Transition to LAB 12

LAB 11 builds the agent runtime.
LAB 12 will make that runtime useful against the ManTradeCoin data platform.

In LAB 12, the assistant will evolve from using only static knowledge files to using **business summaries derived from the Gold layer**.

That means the next step will be:

* extracting trusted analytical context from ManTradeCoin Gold data,
* converting that context into agent-readable knowledge,
* enriching the retrieval base,
* allowing the assistant to answer business questions grounded not only in theory, but in actual platform outputs.

So LAB 11 is the **AI foundation**, and LAB 12 becomes the **AI plus Lakehouse integration**.

---

## Final Summary

LAB 11 introduces a complete local multi-agent RAG runtime for ManTradeCoin.

It is built around three core files:

* `agent_router.py` chooses the specialist
* `rag_index_build_or_load.py` prepares the searchable knowledge memory
* `rag_ask.py` executes the full retrieval and answer generation workflow

Together, they demonstrate how a business-oriented AI assistant can be designed in a controlled, explainable, and enterprise-relevant way.

This lab is one of the most important transitions in the course because it moves the student from **data engineering only** into **AI-enabled data platforms**.

And that is exactly the direction modern Big Data platforms are taking.
