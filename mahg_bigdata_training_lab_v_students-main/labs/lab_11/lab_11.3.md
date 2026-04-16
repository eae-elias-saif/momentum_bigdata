MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---
# LAB 11.3 — Exercises

These exercises are designed to help students progressively understand how a **multi-agent RAG runtime** works, how knowledge is retrieved, and how grounded answers are generated.

---

## Exercise 1 — Explore the Lab Structure

### Goal

Understand the purpose of each folder and file in the lab.

### Tasks

* Inspect the `knowledge/` folder.
* Inspect the `runtime/rag/` folder.
* Identify which script builds the index.
* Identify which script routes the question.
* Identify which script calls the local LLM.

### Expected Learning

Students understand the overall architecture before executing anything.

---

## Exercise 2 — Review the Specialist Agents

### Goal

Understand the role of each specialist agent.

### Tasks

* Open `agent_router.py`.
* Read the `AGENTS` dictionary.
* Identify the purpose of:

  * `market_analyst`
  * `portfolio_advisor`
  * `risk_officer`
  * `financial_controller`
* Explain in your own words what each agent is expected to answer.

### Expected Learning

Students understand that the system is not one generic assistant, but a collection of specialized roles.

---

## Exercise 3 — Inspect Routing Logic

### Goal

Understand how questions are assigned to agents.

### Tasks

* Read the `route_question()` function.
* Identify the keywords used for each agent.
* Predict which agent will answer the following questions:

  * "What causes high volatility in Bitcoin?"
  * "Why is diversification important?"
  * "What is a dangerous drawdown?"
  * "How does the platform generate revenue?"

### Expected Learning

Students understand the first level of orchestration in the agent runtime.

---

## Exercise 4 — Install the Dependencies

### Goal

Prepare the Python environment.

### Tasks

* Open `requirements.txt`.
* Install the required libraries.
* Confirm that all packages were installed correctly.

### Command

```bash
pip install -r requirements.txt
```

### Expected Learning

Students understand the external packages required for embeddings, retrieval, and LLM connectivity.

---

## Exercise 5 — Start the Local LLM

### Goal

Launch the local language model runtime.

### Tasks

* Navigate to `services/llama/`.
* Start the llama.cpp service.
* Verify that the server is running on port `8080`.

### Command

```bash
docker compose up -d
```

### Expected Learning

Students understand that the LLM is a local service, independent from external APIs.

---

## Exercise 6 — Inspect the Knowledge Files

### Goal

Understand the raw domain knowledge that powers the RAG system.

### Tasks

* Open all files under:

  * `knowledge/market/`
  * `knowledge/portfolio/`
  * `knowledge/risk/`
  * `knowledge/finance/`
* Classify each file by business topic.
* Identify which files are likely to be retrieved for each specialist agent.

### Expected Learning

Students understand that knowledge quality strongly influences answer quality.

---

## Exercise 7 — Build the FAISS Index

### Goal

Transform the text knowledge into searchable vectors.

### Tasks

* Run the indexing script.
* Observe how many files were discovered.
* Observe how many documents were indexed.
* Confirm that `faiss.index` and `meta.json` were created.

### Command

```bash
python runtime/rag/rag_index_build_or_load.py
```

### Expected Learning

Students understand that the RAG system needs a vector index before answering questions.

---

## Exercise 8 — Inspect the Metadata File

### Goal

Understand what the metadata file stores.

### Tasks

* Open `runtime/rag/meta.json`.
* Inspect:

  * embedding model name
  * document count
  * document sources
  * categories
* Explain why metadata is necessary in addition to the FAISS index.

### Expected Learning

Students understand that vectors alone are not enough; source metadata is required to recover the original content.

---

## Exercise 9 — Ask the First Market Question

### Goal

Test the full agent flow with a market-related question.

### Tasks

* Run `rag_ask.py`.
* Ask:

  * "What causes strong volatility in crypto markets?"
* Observe:

  * selected agent
  * retrieved files
  * generated answer
  * cited sources

### Expected Learning

Students see the complete path from question to grounded answer.

---

## Exercise 10 — Ask the First Portfolio Question

### Goal

Validate portfolio routing.

### Tasks

* Ask:

  * "Why is diversification important in a crypto portfolio?"
* Confirm that the system routes to `portfolio_advisor`.
* Review the retrieved files and final answer.

### Expected Learning

Students understand how routing changes according to the business domain.

---

## Exercise 11 — Ask the First Risk Question

### Goal

Validate risk routing.

### Tasks

* Ask:

  * "What is a dangerous drawdown level for a crypto investor?"
* Confirm that the system routes to `risk_officer`.
* Review the answer and citations.

### Expected Learning

Students see how risk concepts are handled differently from portfolio or market concepts.

---

## Exercise 12 — Ask the First Finance Question

### Goal

Validate finance routing.

### Tasks

* Ask:

  * "How does a trading platform generate revenue?"
* Confirm that the system routes to `financial_controller`.
* Identify the retrieved files used in the answer.

### Expected Learning

Students understand how platform economics can be explained by a specialist agent.

---

## Exercise 13 — Compare Two Similar Questions

### Goal

Observe how small wording changes affect routing and retrieval.

### Tasks

Ask both questions:

* "What is portfolio concentration?"
* "What is concentration risk?"

Then compare:

* selected agent
* retrieved files
* answer style
* source files

### Expected Learning

Students learn that phrasing influences orchestration and context retrieval.

---

## Exercise 14 — Test Out-of-Scope Questions

### Goal

See how the agent behaves when the knowledge base is insufficient.

### Tasks

Ask:

* "What will be the price of Bitcoin next month?"
* "Which exchange has the lowest fees in Europe?"

Observe whether the system:

* stays grounded
* avoids inventing unsupported facts
* admits knowledge limitations

### Expected Learning

Students understand the importance of bounded knowledge and responsible AI behavior.

---

## Exercise 15 — Add a New Market Knowledge File

### Goal

Expand the knowledge base.

### Tasks

* Create a new file:

  * `knowledge/market/liquidity_crisis.txt`
* Add a short explanation of liquidity crises.
* Rebuild the index.
* Ask:

  * "What happens during a liquidity crisis in crypto markets?"

### Expected Learning

Students understand how new knowledge can be injected into the RAG engine.

---

## Exercise 16 — Add a New Risk Knowledge File

### Goal

Extend the risk domain.

### Tasks

* Create:

  * `knowledge/risk/stress_scenarios.txt`
* Describe a simple market stress scenario.
* Rebuild the index.
* Ask:

  * "How should investors think about stress scenarios?"

### Expected Learning

Students practice evolving a domain-specific RAG knowledge base.

---

## Exercise 17 — Change Routing Keywords

### Goal

Tune the router.

### Tasks

* Update `route_question()` to include:

  * `rebalance`
  * `crash`
  * `income`
* Test new questions for those keywords.
* Verify that the intended specialist is selected.

### Expected Learning

Students understand how routing logic can be tuned and improved.

---

## Exercise 18 — Make Routing More Conservative

### Goal

Reduce wrong routing.

### Tasks

* Modify the routing rules so that ambiguous terms do not immediately trigger a specialist.
* Test questions with overlapping meanings.
* Compare old vs new behavior.

### Expected Learning

Students discover that routing design impacts precision and user experience.

---

## Exercise 19 — Increase Retrieved Documents

### Goal

Study retrieval breadth.

### Tasks

* Change `TOP_K` from `3` to `5`.
* Re-run the same question:

  * "What causes volatility in crypto markets?"
* Compare:

  * retrieved files
  * answer length
  * answer relevance
  * source list

### Expected Learning

Students see the tradeoff between more context and more noise.

---

## Exercise 20 — Reduce Retrieved Documents

### Goal

Study retrieval precision.

### Tasks

* Change `TOP_K` from `3` to `1`.
* Ask the same question again.
* Compare answer quality to the previous version.

### Expected Learning

Students understand the tradeoff between narrow retrieval and missing useful supporting context.

---

## Exercise 21 — Change Temperature

### Goal

Observe answer stability.

### Tasks

* Change `TEMPERATURE` from `0.2` to `0.7`.
* Ask the same question three times.
* Compare:

  * consistency
  * structure
  * factual grounding

### Expected Learning

Students see why lower temperature is better for enterprise-style analytical assistants.

---

## Exercise 22 — Strengthen the Prompt Rules

### Goal

Improve grounding discipline.

### Tasks

* Update the prompt so the model must:

  * avoid unsupported claims
  * explicitly mention when context is insufficient
  * keep answers under 150 words
* Re-test several questions.

### Expected Learning

Students understand that prompt design is part of system engineering.

---

## Exercise 23 — Inspect the Sources in Detail

### Goal

Trace the origin of the answer.

### Tasks

* Ask a question.
* Open each retrieved file manually.
* Identify which sentences likely influenced the final answer.
* Compare source content vs generated explanation.

### Expected Learning

Students learn how to validate grounding and traceability.

---

## Exercise 24 — Create a False or Weak Knowledge File

### Goal

Understand why knowledge quality matters.

### Tasks

* Add a poorly written or vague `.txt` file in one domain.
* Rebuild the index.
* Ask a related question.
* Observe whether answer quality drops.

### Expected Learning

Students understand that RAG systems are only as strong as their underlying knowledge.

---

## Exercise 25 — Final Mini-Challenge

### Goal

Demonstrate end-to-end mastery of the lab.

### Tasks

Each student must:

* add one new knowledge document
* rebuild the FAISS index
* ask one question in the relevant domain
* explain:

  * selected agent
  * why that agent was selected
  * which files were retrieved
  * whether the answer was well grounded
  * what they would improve next

### Expected Learning

Students consolidate the full architecture:

* knowledge
* retrieval
* routing
* prompt building
* grounded answering

---

# Final Reflection Questions

Students should answer the following at the end of the lab:

1. Why is a RAG system usually safer than a pure LLM answer?
2. Why is agent specialization useful in enterprise AI systems?
3. What is the purpose of FAISS in this architecture?
4. Why are citations important in business-facing AI assistants?
5. What limitations still exist in this LAB 11 runtime?
6. Why is LAB 12 necessary to connect the agent to the Gold layer?

---

# Suggested Closing Message for the README

In LAB 11 you built a **local multi-agent RAG runtime** that uses specialist routing and domain knowledge to generate grounded answers.

In LAB 12 this runtime will evolve into a **ManTradeCoin Lakehouse Intelligence Assistant**, where the agent will consume trusted outputs from the Gold layer and answer real business questions using analytical data from the platform.