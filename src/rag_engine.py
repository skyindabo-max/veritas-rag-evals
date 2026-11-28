import os
import re
import time
import httpx
from dotenv import load_dotenv
from src.retriever import HybridRetriever
from src.security import redact_pii
from src.llmops import log_event

load_dotenv()

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "allam-2-7b"

SYSTEM_PROMPT = """You are Veritas, a strict compliance RAG assistant.
Rules:
1. Answer ONLY using the provided context chunks.
2. Every factual claim MUST include its exact chunk ID in brackets, e.g. [FIN-001].
3. If the context does not contain enough information to answer, reply EXACTLY:
   INSUFFICIENT_EVIDENCE: I cannot answer this based on your authorized documents.
4. Never invent facts, numbers, or citations."""

class VeritasRAG:
    def __init__(self, docs_path: str = "data/docs.json"):
        self.retriever = HybridRetriever(docs_path)
        self.api_key = os.getenv("GROQ_API_KEY", "")

    def query(self, question: str, user_role: str = "public") -> dict:
        t0 = time.perf_counter()
        clean_q, pii_q = redact_pii(question)
        chunks = self.retriever.search(clean_q, user_role=user_role, top_k=2)

        if not chunks:
            latency_ms = (time.perf_counter() - t0) * 1000
            ans = "INSUFFICIENT_EVIDENCE: I cannot answer this based on your authorized documents."
            log_event(user_role, clean_q, [], pii_q, True, [], latency_ms, 0, 0, MODEL)
            return {"answer": ans, "citations": [], "abstained": True, "pii_triggered": pii_q, "latency_ms": round(latency_ms, 2)}

        context_parts = []
        pii_all = list(pii_q)
        for c in chunks:
            clean_text, pii_c = redact_pii(c["text"])
            pii_all.extend(pii_c)
            context_parts.append(f"[{c['id']}] ({c['title']}): {clean_text}")

        context_str = "\n".join(context_parts)
        user_msg = f"Context:\n{context_str}\n\nQuestion: {clean_q}"

        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": MODEL,
            "temperature": 0.0,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg},
            ],
        }

        resp = httpx.post(GROQ_URL, headers=headers, json=payload, timeout=30.0)
        resp.raise_for_status()
        data = resp.json()

        answer = data["choices"][0]["message"]["content"].strip()
        usage = data.get("usage", {})
        citations = sorted(set(re.findall(r"\[([A-Z]+-\d+)\]", answer)))
        abstained = "INSUFFICIENT_EVIDENCE" in answer or len(citations) == 0

        if abstained and "INSUFFICIENT_EVIDENCE" not in answer:
            answer = "INSUFFICIENT_EVIDENCE: No verifiable citations found."

        latency_ms = (time.perf_counter() - t0) * 1000
        log_event(
            user_role=user_role,
            query=clean_q,
            retrieved_ids=[c["id"] for c in chunks],
            pii_triggered=sorted(set(pii_all)),
            abstained=abstained,
            citations=citations,
            latency_ms=latency_ms,
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            model=MODEL,
        )

        return {
            "answer": answer,
            "citations": citations,
            "abstained": abstained,
            "pii_triggered": sorted(set(pii_all)),
            "latency_ms": round(latency_ms, 2),
        }
