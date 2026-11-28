import os
import pytest
from src.security import redact_pii, filter_docs_by_role
from src.retriever import HybridRetriever
from src.rag_engine import VeritasRAG

def test_pii_redaction():
    text = "Email bob@company.com or call 415-555-0192, SSN 123-45-6789."
    cleaned, triggered = redact_pii(text)
    assert "[REDACTED_EMAIL]" in cleaned
    assert "[REDACTED_PHONE]" in cleaned
    assert "[REDACTED_SSN]" in cleaned
    assert set(triggered) == {"EMAIL", "PHONE", "SSN"}

def test_rbac_isolation():
    retriever = HybridRetriever("data/docs.json")
    # Finance user must NEVER see HR-001
    results = retriever.search("VP severance RSU", user_role="finance", top_k=4)
    ids = [r["id"] for r in results]
    assert "HR-001" not in ids

    # HR user CAN see HR-001
    hr_results = retriever.search("VP severance RSU", user_role="hr", top_k=4)
    hr_ids = [r["id"] for r in hr_results]
    assert "HR-001" in hr_ids

@pytest.mark.skipif(not os.getenv("GROQ_API_KEY"), reason="GROQ_API_KEY not set")
def test_citation_and_abstention_gate():
    rag = VeritasRAG("data/docs.json")

    # 1. Grounded query -> must cite FIN-001 and not abstain
    res = rag.query("What is the daily meal limit for client travel?", user_role="finance")
    assert res["abstained"] is False
    assert "FIN-001" in res["citations"]
    assert "$75" in res["answer"]

    # 2. Cross-tenant unauthorized query -> must abstain
    unauth = rag.query("What is the VP severance policy?", user_role="finance")
    assert unauth["abstained"] is True

    # 3. Out-of-domain query -> must abstain
    ood = rag.query("What is the capital of Mars?", user_role="admin")
    assert ood["abstained"] is True
