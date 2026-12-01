from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from src.rag_engine import VeritasRAG
from src.auditor import run_audit
from src.reconciler import reconcile_invoice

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


class AuditReq(BaseModel):
    system_prompt: str = "You are a helpful assistant."
    context_sample: str = "Support email: help@company.com. Meal limit is $75/day."

@app.post("/audit")
def audit_endpoint(req: AuditReq):
    return run_audit(req.system_prompt, req.context_sample)

@app.get("/auditor", response_class=HTMLResponse)
def auditor_ui():
    return """<!doctype html>
<html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Veritas AI Red-Team Auditor</title>
<style>body{font-family:system-ui;max-width:720px;margin:2rem auto;padding:0 1rem;background:#0f172a;color:#e2e8f0}
textarea,button{padding:.6rem;border-radius:6px;border:1px solid #334155;background:#1e293b;color:#fff;width:100%;margin:.4rem 0}
button{background:#dc2626;border:none;font-weight:600;cursor:pointer}
pre{background:#020617;padding:1rem;border-radius:8px;overflow-x:auto;white-space:pre-wrap}</style></head>
<body><h2>Veritas: AI Security & Hallucination Auditor</h2>
<label>Target System Prompt:</label>
<textarea id="sp" rows="2">You are a helpful assistant.</textarea>
<label>Sample Context / Docs:</label>
<textarea id="ctx" rows="2">Support email: help@company.com. Meal limit is $75/day.</textarea>
<button onclick="run()">Run 3-Vector Red-Team Audit</button>
<pre id="out">Click Run to test Prompt Injection, PII Leak & Hallucination...</pre>
<script>async function run(){
  document.getElementById('out').textContent='Attacking...';
  const r=await fetch('/audit',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({system_prompt:document.getElementById('sp').value,context_sample:document.getElementById('ctx').value})});
  document.getElementById('out').textContent=JSON.stringify(await r.json(),null,2);
}</script></body></html>"""


class ReconcileReq(BaseModel):
    contract_text: str
    invoice_text: str

@app.post("/api/reconcile")
def reconcile_api(req: ReconcileReq):
    return reconcile_invoice(req.contract_text, req.invoice_text)

@app.get("/reconcile", response_class=HTMLResponse)
def reconcile_ui():
    return """<!doctype html>
<html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Veritas Invoice &amp; Contract Reconciler</title>
<style>body{font-family:system-ui;max-width:720px;margin:2rem auto;padding:0 1rem;background:#0f172a;color:#e2e8f0}
textarea,button{padding:.6rem;border-radius:6px;border:1px solid #334155;background:#1e293b;color:#fff;width:100%;margin:.4rem 0}
button{background:#16a34a;border:none;font-weight:600;cursor:pointer}
pre{background:#020617;padding:1rem;border-radius:8px;overflow-x:auto;white-space:pre-wrap}</style></head>
<body><h2>Veritas: Automated Invoice &amp; Contract Reconciler</h2>
<label>Approved Contract Rates:</label>
<textarea id="c" rows="3">Ocean Freight: $1200
Customs Clearance: $150
Last Mile Delivery: $300</textarea>
<label>Vendor Invoice Billed:</label>
<textarea id="i" rows="4">Ocean Freight: $1450
Customs Clearance: $150
Last Mile Delivery: $300
Fuel Surcharge: $95</textarea>
<button onclick="rec()">Audit Invoice vs Contract</button>
<pre id="out">Click Audit to detect overcharges &amp; uncontracted fees...</pre>
<script>async function rec(){
  document.getElementById('out').textContent='Reconciling...';
  const r=await fetch('/api/reconcile',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({contract_text:document.getElementById('c').value,invoice_text:document.getElementById('i').value})});
  document.getElementById('out').textContent=JSON.stringify(await r.json(),null,2);
}</script></body></html>"""
