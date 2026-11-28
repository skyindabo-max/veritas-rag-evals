import sqlite3
import time
from pathlib import Path

DB_PATH = "llmops_logs.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS query_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                user_role TEXT,
                query TEXT,
                retrieved_ids TEXT,
                pii_triggered TEXT,
                abstained INTEGER,
                citations TEXT,
                latency_ms REAL,
                prompt_tokens INTEGER,
                completion_tokens INTEGER,
                model TEXT
            )
        """)

def log_event(
    user_role: str,
    query: str,
    retrieved_ids: list[str],
    pii_triggered: list[str],
    abstained: bool,
    citations: list[str],
    latency_ms: float,
    prompt_tokens: int,
    completion_tokens: int,
    model: str,
):
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """INSERT INTO query_logs
               (timestamp, user_role, query, retrieved_ids, pii_triggered, abstained, citations, latency_ms, prompt_tokens, completion_tokens, model)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                time.time(),
                user_role,
                query,
                ",".join(retrieved_ids),
                ",".join(pii_triggered),
                int(abstained),
                ",".join(citations),
                round(latency_ms, 2),
                prompt_tokens,
                completion_tokens,
                model,
            ),
        )
