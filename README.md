# Veritas: Citation-Verified Enterprise RAG + Evals + LLMOps

**Live Demo:** https://veritas-rag-evals.onrender.com | **CI/CD:** Passing (`pytest` + GitHub Actions)

Production-grade Retrieval-Augmented Generation (RAG) system built for high-stakes compliance, featuring **Role-Based Access Control (RBAC)**, **pre-LLM PII Redaction**, **Strict Citation & Abstention Gates**, **SQLite LLMOps Observability**, and a **GitHub Actions CI/CD Regression Gate**.

## Architecture
- **Security (`src/security.py`):** Enforces document-level RBAC before retrieval and scrubs `EMAIL`, `PHONE`, and `SSN` PII before any external LLM call.
- **Hybrid Retrieval (`src/retriever.py`):** Combines BM25 keyword scoring (`rank-bm25`) with token cosine similarity.
- **Citation & Abstention Gate (`src/rag_engine.py`):** Forces every factual claim to cite a chunk ID (`[FIN-001]`) or abstain (`INSUFFICIENT_EVIDENCE`).
- **LLMOps Observability (`src/llmops.py`):** Logs every query, retrieved IDs, PII triggers, abstention flags, latency (ms), and token usage to SQLite (`llmops_logs.db`).
- **Automated Evals & CI/CD (`evals/test_veritas_evals.py`, `.github/workflows/ci_evals.yml`):** Blocks merges if RBAC isolation, PII redaction, citation precision, or abstention accuracy regress.

## Quickstart
```bash
pip install -r requirements.txt
echo 'GROQ_API_KEY="your_key"' > .env
pytest -v evals/test_veritas_evals.py
