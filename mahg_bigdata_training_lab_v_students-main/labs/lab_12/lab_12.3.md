MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---

# LAB 12 — Exercises

---

## Exercise 1 — Inspect the Gold Layer Before Exporting

### Goal

Understand the data you are about to export before generating any summaries.

### Tasks

* Open a Python terminal.
* Start a PySpark local session.
* Read all four tables: `fact_customer_transaction`, `fact_crypto_market`, `dim_customer`, `dim_coin_type`.
* Print the row count of each.
* Print the schema of each.

### Expected Learning

Students confirm the Gold layer exists, understand the column names, and identify what can be aggregated before running the export.

---

## Exercise 2 — Run the Export Script for the First Time

### Goal

Generate the eight Gold summary files.

### Tasks

* Place `export_gold_summaries.py` in `runtime/rag/`.
* Run:

  ```bash
  python runtime/rag/export_gold_summaries.py
  ```
* Confirm all 8 files were written.
* Verify the `knowledge/` subfolders now contain the generated files.

### Expected Learning

Students execute the full export pipeline end-to-end and observe that PySpark local mode is sufficient to read Gold parquet tables and write structured text.

---

## Exercise 3 — Read Every Generated Summary File

### Goal

Understand the content and format of each generated summary.

### Tasks

* Open each of the 8 generated files manually.
* For each file, identify:

  * The domain it belongs to.
  * The Gold table it was derived from.
  * The key metric or insight it expresses.
  * Whether the content is readable without knowing Spark or SQL.

### Expected Learning

Students see the bridge between structured analytical data and natural language context that the agent can reason with.

---

## Exercise 4 — Rebuild the FAISS Index

### Goal

Update the retrieval index to include the new Gold summary files.

### Tasks

* Run:

  ```bash
  python runtime/rag/rag_index_build_or_load.py
  ```
* Compare the number of indexed documents before and after.
* Confirm the new files are reflected in `meta.json`.

### Expected Learning

Students understand that the FAISS index must be rebuilt whenever new knowledge files are added. The agent only retrieves what is indexed.

---

## Exercise 5 — Ask the First Data-Grounded Question

### Goal

Confirm the enriched agent can answer with real platform data.

### Tasks

* Start the agent:

  ```bash
  python runtime/rag/rag_ask.py
  ```
* Ask:

  ```
  Which coins show the highest price volatility on the ManTradeCoin platform?
  ```
* Verify the answer references specific coin names and numbers from the Gold summaries.
* Verify the source file listed is `knowledge/market/coin_volatility_report.txt`.

### Expected Learning

Students observe the difference between a vague conceptual answer (LAB 11) and a grounded answer backed by real data (LAB 12).

---

## Exercise 6 — Ask a Portfolio Question

### Goal

Test the portfolio advisor agent with enriched knowledge.

### Tasks

* Ask:

  ```
  Who are the most active traders on the platform?
  ```
* Examine the answer for:

  * Customer names or IDs present in `customer_trading_activity.txt`.
  * Whether the agent correctly routes to `portfolio_advisor`.
  * Retrieved sources listed in the output.

### Expected Learning

Students verify that the routing logic correctly directs portfolio-related questions to the appropriate agent, and that the agent retrieves the Gold-derived summary.

---

## Exercise 7 — Ask a Risk Question

### Goal

Test the risk officer agent with concentration risk data.

### Tasks

* Ask:

  ```
  Are there customers dangerously concentrated in a single cryptocurrency?
  ```
* Verify the answer references the concentration percentage from `concentration_risk_report.txt`.
* Check whether any hallucinated numbers appear (values not in the source file).

### Expected Learning

Students practice grounding validation: comparing the agent's answer line by line against the source document.

---

## Exercise 8 — Ask a Financial Question

### Goal

Test the financial controller agent with revenue data.

### Tasks

* Ask:

  ```
  Which coins generate the most revenue for the platform?
  ```
* Verify the answer references `top_coins_by_volume.txt`.
* Check whether the estimated fee calculation (0.1% of volume) appears in the answer.

### Expected Learning

Students observe how structured financial metrics from the Gold layer inform the agent's reasoning about platform economics.

---

## Exercise 9 — Compare LAB 11 vs LAB 12 Answers

### Goal

Quantify the improvement introduced by Gold enrichment.

### Tasks

* Ask the same question twice using `rag_ask.py` — once before Exercise 4 (with only LAB 11 conceptual files) and once after:

  ```
  What is the current volatility situation on the platform?
  ```
* Compare:

  * specificity of the answer
  * presence of real data values
  * sources retrieved
  * overall usefulness for a business user

### Expected Learning

Students see concretely that knowledge grounding with real data produces more actionable and trustworthy answers than conceptual knowledge alone.

---

## Exercise 10 — Identify a Hallucinated Answer

### Goal

Understand the limits of RAG systems.

### Tasks

* Ask:

  ```
  What is the exact trading fee rate applied to BTC transactions last month?
  ```
* Inspect the answer.
* Open the source files and verify whether the exact number the agent stated is present.
* If the agent invented a number, this is a hallucination.

### Expected Learning

Students understand that even RAG systems can hallucinate when:

* the question is too specific
* the knowledge files do not contain the exact fact requested
* the LLM fills gaps with plausible but unsupported values

---

## Exercise 11 — Change the Concentration Threshold

### Goal

Understand how aggregation thresholds affect risk alerts.

### Tasks

* Open `export_gold_summaries.py`.
* In `export_risk_summaries`, change:

  ```python
  .filter(F.col("concentration_pct") >= 60)
  ```

  to:

  ```python
  .filter(F.col("concentration_pct") >= 40)
  ```
* Re-run the export script.
* Rebuild the FAISS index.
* Ask the same risk question from Exercise 7.
* Compare the number of customers flagged.

### Expected Learning

Students see that changing an analytical threshold in the export script directly changes the agent's answers — no prompt engineering needed.

---

## Exercise 12 — Add a New Knowledge Domain

### Goal

Extend the agent with a new analytical domain: `compliance`.

### Tasks

* Create a new folder:

  ```
  knowledge/compliance/
  ```
* Manually write a file `knowledge/compliance/large_transaction_policy.txt` with content such as:

  ```
  [DOMAIN: compliance | GENERATED: manual]
  TITLE: Large Transaction Reporting Policy

  ManTradeCoin requires internal review for all transactions above 50,000 USDT gross value.
  Transactions above 100,000 USDT must be reported to the compliance officer within 24 hours.
  Repeated large transactions from the same customer within 7 days trigger an automatic flag.

  SOURCE: ManTradeCoin Compliance Policy v2.1
  ```
* Rebuild the FAISS index.
* Ask: `What transactions require compliance review?`
* Verify the agent retrieves the new file.

### Expected Learning

Students understand that the knowledge base is extensible — any domain expertise can be added as a `.txt` file without modifying the agent code.

---

## Exercise 13 — Add Routing Keywords for the New Domain

### Goal

Make the router aware of the compliance domain.

### Tasks

* Open `agent_router.py`.
* Add a new agent entry for `compliance_officer`:

  ```python
  "compliance_officer": {
      "title": "Compliance Officer",
      "retrieval_hint": "compliance policy reporting large transaction regulatory flag review audit",
      "style": "Focus on regulatory requirements, transaction limits, reporting obligations, and risk flags.",
  }
  ```
* Add routing keywords:

  ```python
  compliance_keywords = ["compliance", "policy", "reporting", "regulatory", "audit", "limit"]
  if any(k in q for k in compliance_keywords):
      return "compliance_officer"
  ```
* Re-run `rag_ask.py` and ask the compliance question from Exercise 12.
* Verify the correct agent is now selected.

### Expected Learning

Students practice the full cycle: data → knowledge file → routing rule → agent response.

---

## Exercise 14 — Export a Monthly Trend Summary

### Goal

Add temporal context to the financial knowledge.

### Tasks

* In `export_gold_summaries.py`, modify `export_financial_summaries` to also export a new file `financial/monthly_volume_trend.txt`.
* The file should list the monthly trading volume in ascending order with a trend note:

  * If volume increased month-over-month → `TREND: growing`
  * If volume decreased → `TREND: declining`
  * If flat → `TREND: stable`
* Re-run the export script, rebuild the index, and ask:

  ```
  Is the platform's trading volume growing or declining?
  ```

### Expected Learning

Students practice extending the export script with custom business logic beyond simple aggregations.

---

## Exercise 15 — Limit the Number of Retrieved Documents

### Goal

Study retrieval precision vs. breadth.

### Tasks

* In `rag_index_build_or_load.py`, find the `TOP_K` parameter.
* Set it to `1`.
* Ask a risk question.
* Then set it to `5`.
* Ask the same question.
* Compare:

  * number of sources cited
  * answer completeness
  * answer accuracy

### Expected Learning

Students understand that `TOP_K` controls how much context the LLM receives. Lower values are more precise but may miss relevant documents. Higher values provide richer context but introduce more noise.

---

## Exercise 16 — Inspect the FAISS Index Metadata

### Goal

Understand what is inside `meta.json`.

### Tasks

* Open `runtime/rag/meta.json`.
* Count how many documents are indexed.
* Identify which domain has the most documents.
* Identify any LAB 11 files that might now overlap with LAB 12 files on the same topic.

### Expected Learning

Students understand the structure of the retrieval layer and how document metadata maps to FAISS vectors.

---

## Exercise 17 — Force the Agent to Use Only Gold Summaries

### Goal

Test the agent with only data-grounded knowledge.

### Tasks

* Temporarily move all LAB 11 conceptual `.txt` files out of the `knowledge/` folder.
* Rebuild the FAISS index.
* Ask several questions.
* Observe which questions the agent answers well vs. poorly.
* Restore the files and rebuild the index again.

### Expected Learning

Students see that conceptual knowledge (LAB 11) and Gold-derived summaries (LAB 12) are complementary — removing either one degrades specific question types.

---

## Exercise 18 — Re-run Export After Changing Source Data

### Goal

Simulate a platform analytics refresh.

### Tasks

* Open `export_gold_summaries.py`.
* In `export_market_summaries`, change `limit(10)` to `limit(5)` in the volatility query.
* Re-run the export script.
* Rebuild the FAISS index.
* Ask the volatility question again.
* Observe whether the answer now reflects fewer coins.

### Expected Learning

Students understand that the knowledge base is not static — it reflects the state of the Gold layer at the time of the last export. Re-running the script refreshes the agent's analytical awareness.

---

## Exercise 19 — Stress Test the Routing Logic

### Goal

Identify edge cases where the router makes wrong decisions.

### Tasks

* Ask five questions that mix domains:

  * `Which customers with high concentration in volatile coins are most at risk?`
  * `What are the most profitable coins for the platform and for customers?`
  * `Is the fee revenue growing alongside trading activity?`
* For each question, note:

  * Which agent was selected.
  * Whether the selection was appropriate.
  * What agent you would have selected and why.
* Suggest routing rule improvements.

### Expected Learning

Students discover that keyword-based routing is imperfect for questions spanning multiple domains and begin to think about classifier-based or LLM-based routing as a next step.

---

## Exercise 20 — Final Capstone: Build a Business Intelligence Report

### Goal

Demonstrate end-to-end mastery of LAB 12.

### Tasks

Each student must produce a written Business Intelligence Report (plain text or markdown) that answers the following five questions using only information traceable to Gold summary files:

1. Which three coins show the highest volatility on the platform?
2. Which customer is the most active trader, and what coins do they trade?
3. Is there any customer at high concentration risk? Name them and explain the risk.
4. What is the platform's approximate monthly fee revenue based on trading volume?
5. Which coin generates the most revenue for the platform?

For each answer, the student must cite:

* The exact summary file used.
* The specific line in the file where the data was found.
* Whether the agent's answer matched the file (grounding validation).

### Expected Learning

Students consolidate the full LAB 12 architecture:

* Gold layer as the trusted source
* Export pipeline as the knowledge refresh mechanism
* FAISS as the retrieval layer
* Agent routing as the question classifier
* llama.cpp as the grounded answer generator
* Traceability as the quality control mechanism

---

# Final Reflection Questions

Students should answer the following at the end of LAB 12:

1. Why is it better for an AI assistant to consume Gold layer outputs rather than Bronze or Silver data?
2. What would happen if the export script ran on stale or incorrect data?
3. Why is a scheduled re-export important in a production system?
4. What is the difference between a grounded answer and a hallucinated answer in this context?
5. How would you extend this architecture to support 10 new analytical domains?
6. What would need to change to replace the keyword router with an LLM-based classifier?

---

# Suggested Closing Message

In LAB 12 you completed the ManTradeCoin AI platform.

You connected a Gold layer analytical pipeline to a multi-agent RAG system, demonstrated that AI assistants can reason with real data platform outputs, and validated that answers are traceable to their analytical sources.

This is the architecture pattern behind modern **AI-powered data platforms**.
