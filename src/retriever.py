import json
import math
from collections import Counter
from pathlib import Path
from typing import List, Dict
from src.security import filter_docs_by_role

def _tokenize(text: str) -> List[str]:
    return [w.strip(".,!?()[]{}:;\"'").lower() for w in text.split() if w.strip()]

def _cosine_sim(q_tokens: List[str], d_tokens: List[str]) -> float:
    qc, dc = Counter(q_tokens), Counter(d_tokens)
    common = set(qc.keys()) & set(dc.keys())
    num = sum(qc[w] * dc[w] for w in common)
    den = math.sqrt(sum(v*v for v in qc.values())) * math.sqrt(sum(v*v for v in dc.values()))
    return num / den if den else 0.0

class HybridRetriever:
    def __init__(self, docs_path: str = "data/docs.json"):
        self.docs = json.loads(Path(docs_path).read_text())

    def search(self, query: str, user_role: str, top_k: int = 2) -> List[Dict]:
        allowed = filter_docs_by_role(self.docs, user_role)
        if not allowed:
            return []

        tokenized_corpus = [_tokenize(d["title"] + " " + d["text"]) for d in allowed]
        q_tokens = _tokenize(query)
        n_docs = len(tokenized_corpus)
        avg_dl = sum(len(d) for d in tokenized_corpus) / n_docs

        bm25_scores = []
        for doc_tokens in tokenized_corpus:
            dc = Counter(doc_tokens)
            dl = len(doc_tokens)
            score = 0.0
            for qt in q_tokens:
                df = sum(1 for d in tokenized_corpus if qt in d)
                idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
                tf = dc[qt]
                score += idf * (tf * 2.5) / (tf + 1.5 * (0.25 + 0.75 * dl / avg_dl)) if tf else 0.0
            bm25_scores.append(score)

        max_bm25 = max(bm25_scores) if max(bm25_scores) > 0 else 1.0
        scored = []
        for idx, doc in enumerate(allowed):
            bm25_norm = bm25_scores[idx] / max_bm25
            vec_sim = _cosine_sim(q_tokens, tokenized_corpus[idx])
            hybrid_score = 0.6 * bm25_norm + 0.4 * vec_sim
            scored.append((hybrid_score, doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            {**doc, "score": round(score, 4)}
            for score, doc in scored[:top_k]
            if score > 0.05
        ]
