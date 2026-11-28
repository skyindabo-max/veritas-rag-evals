from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from src.rag_engine import VeritasRAG

app = FastAPI(title="Veritas Enterprise RAG")
rag = VeritasRAG("data/docs.json")

class QueryReq(BaseModel):
    question: str
    user_role: str = "finance"

@app.post("/query")
def run_query(req: QueryReq):
    return rag.query(req.question, user_role=req.user_role)

@app.get("/", response_class=HTMLResponse)
def home():
    return """<!doctype html>
<html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Veritas Enterprise RAG</title>
<style>body{font-family:system-ui;max-width:720px;margin:2rem auto;padding:0 1rem;background:#0f172a;color:#e2e8f0}
select,input,button{padding:.6rem;border-radius:6px;border:1px solid #334155;background:#1e293b;color:#fff;width:100%;margin:.4rem 0}
button{background:#2563eb;border:none;font-weight:600;cursor:pointer}
pre{background:#020617;padding:1rem;border-radius:8px;overflow-x:auto;white-space:pre-wrap}</style></head>
<body><h2>Veritas: Citation-Verified RAG</h2>
<label>Role (RBAC):</label>
<select id="role"><option value="finance">finance</option><option value="hr">hr</option><option value="engineering">engineering</option><option value="public">public</option><option value="admin">admin</option></select>
<label>Question:</label>
<input id="q" value="What is the meal limit for travel?" />
<button onclick="ask()">Run Verified Query</button>
<pre id="out">Click Run to test RBAC + PII + Citations...</pre>
<script>async function ask(){
  document.getElementById('out').textContent='Running...';
  const r=await fetch('/query',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({question:document.getElementById('q').value,user_role:document.getElementById('role').value})});
  document.getElementById('out').textContent=JSON.stringify(await r.json(),null,2);
}</script></body></html>"""
