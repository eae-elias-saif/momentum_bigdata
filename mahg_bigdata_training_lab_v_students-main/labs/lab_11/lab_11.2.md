MIT License

Copyright (c) 2026 Manuel Alejandro Hernández Giuliani
---
# Full ready-to-paste Python scripts for the RAG engine

## File 1 — `runtime/rag/agent_router.py`

```python
from typing import Dict


AGENTS: Dict[str, Dict[str, str]] = {
    "market_analyst": {
        "title": "Crypto Market Analyst",
        "retrieval_hint": "coin price volatility trend market shock momentum historical performance liquidity sentiment recovery crash pump",
        "style": (
            "Explain market behavior, volatility patterns, price movements, shocks, "
            "momentum, and trend interpretation in clear business language."
        ),
    },
    "portfolio_advisor": {
        "title": "Portfolio Advisor",
        "retrieval_hint": "customer portfolio diversification return holdings allocation buy sell hold rebalance exposure strategy",
        "style": (
            "Focus on portfolio composition, diversification, allocation, concentration, "
            "and buy/sell/hold reasoning."
        ),
    },
    "risk_officer": {
        "title": "Risk Officer",
        "retrieval_hint": "drawdown concentration risk exposure volatility loss alert threshold stress scenario downside",
        "style": (
            "Focus on downside risk, drawdown, concentration risk, abnormal exposure, "
            "and operational risk alerts."
        ),
    },
    "financial_controller": {
        "title": "Financial Controller",
        "retrieval_hint": "platform revenue fees transaction profitability margin kpi cost economics monthly finance",
        "style": (
            "Explain revenue metrics, fee economics, platform profitability, transaction "
            "economics, and financial KPIs."
        ),
    },
}


def route_question(question: str) -> str:
    """
    Simple rule-based router for LAB 11.
    In LAB 12 this can be replaced or enriched with a classifier or LLM router.
    """
    q = question.lower()

    finance_keywords = [
        "revenue", "fee", "fees", "profit", "profitability", "margin", "kpi",
        "income", "economics", "financial", "controller", "cost"
    ]
    risk_keywords = [
        "risk", "drawdown", "exposure", "loss", "losses", "concentration",
        "alert", "danger", "dangerous", "stress", "downside"
    ]
    portfolio_keywords = [
        "portfolio", "diversification", "diversify", "holdings", "allocation",
        "rebalance", "rebalancing", "buy", "sell", "hold", "investor", "customer"
    ]
    market_keywords = [
        "price", "trend", "market", "coin", "volatility", "shock", "pump",
        "crash", "momentum", "liquidity", "sentiment", "token"
    ]

    if any(k in q for k in finance_keywords):
        return "financial_controller"

    if any(k in q for k in risk_keywords):
        return "risk_officer"

    if any(k in q for k in portfolio_keywords):
        return "portfolio_advisor"

    if any(k in q for k in market_keywords):
        return "market_analyst"

    return "market_analyst"


def get_agent_config(agent_name: str) -> Dict[str, str]:
    if agent_name not in AGENTS:
        return AGENTS["market_analyst"]
    return AGENTS[agent_name]
```

---

## File 2 — `runtime/rag/rag_index_build_or_load.py`

```python
import json
from pathlib import Path
from typing import Dict, List

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_DIR = PROJECT_ROOT / "knowledge"
RAG_DIR = PROJECT_ROOT / "runtime" / "rag"

INDEX_FILE = RAG_DIR / "faiss.index"
META_FILE = RAG_DIR / "meta.json"

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def discover_text_files(knowledge_dir: Path) -> List[Path]:
    return sorted([p for p in knowledge_dir.rglob("*.txt") if p.is_file()])


def read_document(file_path: Path) -> str:
    return file_path.read_text(encoding="utf-8").strip()


def build_documents(files: List[Path]) -> List[Dict]:
    documents: List[Dict] = []

    for i, file_path in enumerate(files):
        text = read_document(file_path)
        if not text:
            continue

        rel_path = file_path.relative_to(PROJECT_ROOT).as_posix()
        category = file_path.parent.name

        documents.append(
            {
                "id": i,
                "source": rel_path,
                "category": category,
                "text": text,
            }
        )

    return documents


def create_faiss_index(embeddings: np.ndarray) -> faiss.IndexFlatL2:
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings.astype("float32"))
    return index


def save_metadata(meta_file: Path, metadata: List[Dict]) -> None:
    payload = {
        "embedding_model": EMBEDDING_MODEL_NAME,
        "document_count": len(metadata),
        "documents": metadata,
    }
    meta_file.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    print("=" * 80)
    print("LAB 11 — Building FAISS RAG Index")
    print("=" * 80)

    if not KNOWLEDGE_DIR.exists():
        raise FileNotFoundError(f"Knowledge directory not found: {KNOWLEDGE_DIR}")

    RAG_DIR.mkdir(parents=True, exist_ok=True)

    files = discover_text_files(KNOWLEDGE_DIR)
    if not files:
        raise ValueError(f"No .txt files found under: {KNOWLEDGE_DIR}")

    print(f"Discovered text files: {len(files)}")

    documents = build_documents(files)
    if not documents:
        raise ValueError("No valid text documents found to index.")

    print(f"Valid documents loaded: {len(documents)}")

    texts = [doc["text"] for doc in documents]

    print(f"Loading embedding model: {EMBEDDING_MODEL_NAME}")
    model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    print("Generating embeddings...")
    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    print(f"Embeddings shape: {embeddings.shape}")

    print("Building FAISS index...")
    index = create_faiss_index(embeddings)

    print(f"Saving index to: {INDEX_FILE}")
    faiss.write_index(index, str(INDEX_FILE))

    print(f"Saving metadata to: {META_FILE}")
    save_metadata(META_FILE, documents)

    print("-" * 80)
    print(f"Indexed documents: {len(documents)}")
    print("FAISS index saved successfully.")
    print("-" * 80)


if __name__ == "__main__":
    main()
```

---

## File 3 — `runtime/rag/rag_ask.py`

```python
import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import faiss
import numpy as np
import requests
from sentence_transformers import SentenceTransformer

from agent_router import get_agent_config, route_question


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAG_DIR = PROJECT_ROOT / "runtime" / "rag"

INDEX_FILE = RAG_DIR / "faiss.index"
META_FILE = RAG_DIR / "meta.json"

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

LLAMA_BASE_URL = "http://localhost:8080"
CHAT_COMPLETIONS_URL = f"{LLAMA_BASE_URL}/v1/chat/completions"
DEFAULT_MODEL_NAME = "local-model"

TOP_K = 3
TEMPERATURE = 0.2
MAX_TOKENS = 500


def load_metadata(meta_file: Path) -> Dict:
    if not meta_file.exists():
        raise FileNotFoundError(f"Metadata file not found: {meta_file}")
    return json.loads(meta_file.read_text(encoding="utf-8"))


def load_index(index_file: Path) -> faiss.Index:
    if not index_file.exists():
        raise FileNotFoundError(f"FAISS index file not found: {index_file}")
    return faiss.read_index(str(index_file))


def load_embedder() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_MODEL_NAME)


def embed_query(embedder: SentenceTransformer, text: str) -> np.ndarray:
    vector = embedder.encode(
        [text],
        convert_to_numpy=True,
        normalize_embeddings=True,
    )
    return vector.astype("float32")


def search_documents(
    question: str,
    retrieval_hint: str,
    index: faiss.Index,
    metadata: Dict,
    embedder: SentenceTransformer,
    top_k: int = TOP_K,
) -> List[Dict]:
    query_text = f"{question}\n\nRetrieval hint: {retrieval_hint}"
    query_vector = embed_query(embedder, query_text)

    distances, indices = index.search(query_vector, top_k)

    results: List[Dict] = []
    docs = metadata["documents"]

    for rank, (doc_idx, distance) in enumerate(zip(indices[0], distances[0]), start=1):
        if doc_idx < 0 or doc_idx >= len(docs):
            continue

        doc = docs[doc_idx]
        results.append(
            {
                "rank": rank,
                "distance": float(distance),
                "source": doc["source"],
                "category": doc["category"],
                "text": doc["text"],
            }
        )

    return results


def build_context(retrieved_docs: List[Dict]) -> str:
    chunks = []
    for doc in retrieved_docs:
        chunk = (
            f"[Source: {doc['source']}]\n"
            f"{doc['text']}\n"
        )
        chunks.append(chunk)
    return "\n\n".join(chunks)


def build_prompt(question: str, agent_name: str, agent_cfg: Dict[str, str], retrieved_docs: List[Dict]) -> str:
    context = build_context(retrieved_docs)

    prompt = f"""
You are acting as a specialist AI assistant for the ManTradeCoin lab.

Selected specialist role:
- Agent key: {agent_name}
- Agent title: {agent_cfg['title']}

Behavior instructions:
- {agent_cfg['style']}
- Use only the retrieved knowledge context when supporting factual claims.
- If the context is insufficient, explicitly say that the available knowledge is insufficient.
- Do not invent metrics, prices, percentages, or policies not present in the context.
- Keep the answer clear, precise, and business-oriented.
- End with a short "Sources" section listing the retrieved files used.

Question:
{question}

Retrieved knowledge context:
{context}

Required answer format:
1. Short answer
2. Explanation
3. Sources
""".strip()

    return prompt


def call_llama(prompt: str) -> str:
    payload = {
        "model": DEFAULT_MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": "You are a grounded enterprise AI assistant. Prefer accuracy over fluency.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
    }

    response = requests.post(
        CHAT_COMPLETIONS_URL,
        json=payload,
        timeout=120,
    )
    response.raise_for_status()

    data = response.json()
    return data["choices"][0]["message"]["content"].strip()


def pretty_print_retrieval(retrieved_docs: List[Dict]) -> None:
    print("\nTop retrieved documents:")
    for doc in retrieved_docs:
        print(
            f"  {doc['rank']}. {doc['source']} "
            f"(category={doc['category']}, distance={doc['distance']:.4f})"
        )


def collect_sources(retrieved_docs: List[Dict]) -> List[str]:
    return [doc["source"] for doc in retrieved_docs]


def ask_question(question: str) -> Tuple[str, str, List[Dict]]:
    metadata = load_metadata(META_FILE)
    index = load_index(INDEX_FILE)
    embedder = load_embedder()

    agent_name = route_question(question)
    agent_cfg = get_agent_config(agent_name)

    retrieved_docs = search_documents(
        question=question,
        retrieval_hint=agent_cfg["retrieval_hint"],
        index=index,
        metadata=metadata,
        embedder=embedder,
        top_k=TOP_K,
    )

    prompt = build_prompt(question, agent_name, agent_cfg, retrieved_docs)
    answer = call_llama(prompt)

    return agent_name, answer, retrieved_docs


def interactive_mode() -> None:
    print("=" * 80)
    print("LAB 11 — ManTradeCoin Multi-Agent RAG")
    print("=" * 80)
    print("Type your question and press Enter.")
    print("Type 'exit' to stop.")
    print("-" * 80)

    while True:
        question = input("\nQuestion> ").strip()
        if not question:
            continue

        if question.lower() in {"exit", "quit"}:
            print("Exiting.")
            break

        try:
            agent_name, answer, retrieved_docs = ask_question(question)
            agent_cfg = get_agent_config(agent_name)

            print("\nSelected agent:")
            print(f"  {agent_name} — {agent_cfg['title']}")

            pretty_print_retrieval(retrieved_docs)

            print("\nAnswer:")
            print(answer)

            print("\nRetrieved source files:")
            for source in collect_sources(retrieved_docs):
                print(f"  - {source}")

        except Exception as exc:
            print(f"\nERROR: {exc}")


def single_question_mode(question: str) -> None:
    try:
        agent_name, answer, retrieved_docs = ask_question(question)
        agent_cfg = get_agent_config(agent_name)

        print("=" * 80)
        print("LAB 11 — ManTradeCoin Multi-Agent RAG")
        print("=" * 80)
        print(f"Question: {question}")
        print(f"Selected agent: {agent_name} — {agent_cfg['title']}")
        pretty_print_retrieval(retrieved_docs)

        print("\nAnswer:")
        print(answer)

        print("\nRetrieved source files:")
        for source in collect_sources(retrieved_docs):
            print(f"  - {source}")

    except Exception as exc:
        print(f"ERROR: {exc}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        user_question = " ".join(sys.argv[1:])
        single_question_mode(user_question)
    else:
        interactive_mode()
```

---

## Optional test commands

Run index build:

```bash
python runtime/rag/rag_index_build_or_load.py
```

Run interactive mode:

```bash
python runtime/rag/rag_ask.py
```

Run one direct question:

```bash
python runtime/rag/rag_ask.py "What causes strong volatility in crypto markets?"
```

---

In LAB 11 you built a **local multi-agent RAG runtime** that uses specialist routing and domain knowledge to generate grounded answers.

In LAB 12 this runtime will evolve into a **ManTradeCoin Lakehouse Intelligence Assistant**, where the agent will consume trusted outputs from the Gold layer and answer real business questions using analytical data from the platform.