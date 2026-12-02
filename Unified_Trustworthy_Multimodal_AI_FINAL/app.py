import streamlit as st, json, os, re
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
import os
import sys

# Automatically adds the 'src' folder to Python's search path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from verification import verify_answer
from src.ingestion import ingest_file, ALLOWED
from src.security import redact_pii, enforce_upload_limit
from src.retrieval import HybridRetriever
from src.memory import LocalMemory
from src.agent_graph import ReliableAgentGraph
from src.analytics import profile_dataframe
from src.local_models import analyze_image_with_ollama
from src.audit import AuditLog
load_dotenv()
st.set_page_config(page_title="Unified Trustworthy AI V3",page_icon="🧠",layout="wide",initial_sidebar_state="collapsed")
st.markdown("""<style>
[data-testid="stSidebar"],[data-testid="collapsedControl"]{display:none!important}
.block-container{max-width:1500px;padding-top:1.2rem}
.hero{padding:1.55rem 1.8rem;border-radius:18px;background:linear-gradient(115deg,#102a43,#176b87);color:white}
.hero h1{color:white;margin:0}.hero p{color:#e4f3f8;margin:.45rem 0 0}
div[data-testid="stFileUploader"]{border:1px dashed #6c8996;border-radius:14px;padding:.5rem}
.kpi{border:1px solid rgba(128,128,128,.25);border-radius:14px;padding:.8rem}
</style>""",unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>Unified Trustworthy Multimodal AI</h1><p>Enterprise V3 · Hybrid Retrieval · Reliable Agent Graph · Evidence Verification · Privacy-Aware Analytics</p></div>',unsafe_allow_html=True)
memory=LocalMemory(os.getenv("MEMORY_DB","data/memory/memory.sqlite3"))
audit=AuditLog(os.getenv("AUDIT_LOG","data/audit/events.jsonl"))
with st.container(border=True):
    st.subheader("Universal Input")
    uploads=st.file_uploader("Upload PDF, DOCX, TXT, CSV, XLSX, JSON, XML, images, audio or video",type=[x[1:] for x in sorted(ALLOWED)],accept_multiple_files=True)
    query=st.text_area("Enter a question, task or analysis request",height=100,placeholder="Example: Find problems, root causes, supporting evidence, contradictions, solutions and data trends.")
    c1,c2,c3=st.columns(3)
    with c1: consent=st.checkbox("Save this run to local memory",value=False)
    with c2: redact=st.checkbox("Redact common PII patterns",value=True)
    with c3: use_embeddings=st.checkbox("Try local semantic embeddings (optional)",value=False)
    run=st.button("Run integrated analysis",type="primary",use_container_width=True)
if run:
    if not uploads and not query.strip(): st.warning("Upload a file or enter a question.")
    else:
        docs=[]; tables=[]; max_mb=int(os.getenv("MAX_UPLOAD_MB","200"))
        embedding_model=os.getenv("EMBEDDING_MODEL","sentence-transformers/all-MiniLM-L6-v2") if use_embeddings else ""
        retriever=HybridRetriever(embedding_model)
        with st.spinner("Parsing inputs, indexing evidence and executing the bounded agent graph..."):
            for up in uploads or []:
                try:
                    enforce_upload_limit(up.size,max_mb)
                    d=ingest_file(up.name,up.getvalue(),max_mb)
                    if redact: d["text"],d["pii_redactions"]=redact_pii(d.get("text",""))
                    docs.append(d); tables.extend(d.get("tables",[]))
                    if d.get("text"): retriever.add(d["name"],d["text"])
                    if d.get("kind") in {".png",".jpg",".jpeg",".webp"}:
                        vision_text=analyze_image_with_ollama(up.getvalue())
                        if vision_text:
                            d["vision_analysis"]=vision_text
                            retriever.add(d["name"]+" [local vision model]",vision_text)
                except Exception as e:
                    docs.append({"name":up.name,"status":"failed","text":"","warnings":[str(e)]})
            out=ReliableAgentGraph(retriever,memory).run(query or "Summarize uploaded evidence and identify issues.",docs,consent)
            out["files"]=docs; out["tables"]=tables
            audit.write("analysis_completed",{"file_count":len(docs),"evidence_count":len(out["evidence"]),
                                              "security_findings":len(out["security_findings"]),
                                              "consented_memory":bool(consent)})
            st.session_state["result"]=out
r=st.session_state.get("result")
if r:
    st.divider(); st.header("Intelligence Dashboard")
    a,b,c,d=st.columns(4)
    a.metric("Files",len(r["files"])); b.metric("Evidence chunks",len(r["evidence"]))
    c.metric("Possible conflicts",len(r["contradictions"])); d.metric("Security signals",len(r["security_findings"]))
    tabs=st.tabs(["Answer","Problems & Solutions","Evidence & Verification","Data Analytics","Multimodal Files","Security & Privacy","Agent Workflow","Memory & Audit","10 Domains"])
    with tabs[0]:
        st.subheader("Evidence-grounded response")
        st.write(r["answer"])
        st.caption("V3 defaults to direct evidence excerpts unless a future reviewed local generation adapter is configured. This minimizes unsupported claims.")
    with tabs[1]:
        combined=" ".join(d.get("text","") for d in r["files"])
        rules=[("Operational failure",r"\b(error|failed|failure|exception|crash|timeout)\b","Reproduce the issue, inspect logs and dependencies, isolate root cause, apply a fix and add regression tests."),
               ("Security risk",r"\b(vulnerability|unauthorized|breach|prompt injection|secret)\b","Quarantine untrusted input, review permissions, rotate exposed credentials and perform a security assessment."),
               ("Data quality",r"\b(missing|inaccurate|incorrect|mismatch|duplicate|inconsistent)\b","Profile the dataset, reconcile against source records and add schema/completeness/consistency validation.")]
        found=False
        for title,pat,solution in rules:
            m=re.search(pat,combined,re.I)
            if m:
                found=True
                with st.container(border=True):
                    st.markdown(f"**{title}**")
                    st.write("Evidence signal:",combined[max(0,m.start()-100):m.end()+180])
                    st.write("Recommended action:",solution)
        if not found: st.info("No configured problem patterns were detected. This is not proof that no issue exists.")
        if r["contradictions"]:
            st.subheader("Possible evidence contradictions")
            st.json(r["contradictions"])
    with tabs[2]:
        st.write("Verification:",r["verification"])
        for e in r["evidence"]:
            with st.container(border=True):
                st.caption(f"{e['source']} · chunk {e['chunk_id']} · score {e['score']}")
                st.write(e["text"])
    with tabs[3]:
        if r["tables"]:
            for t in r["tables"]:
                st.subheader(t["name"])
                df=pd.DataFrame(t["preview"])
                st.write(f"{t['rows']} rows · {len(t['columns'])} columns")
                st.dataframe(df,use_container_width=True)
                if not df.empty:
                    nums=df.select_dtypes(include="number")
                    if len(nums.columns):
                        col=nums.columns[0]
                        st.plotly_chart(px.histogram(df,x=col,title=f"{t['name']} · {col} distribution"),use_container_width=True)
                    st.json(profile_dataframe(df))
        else: st.info("No spreadsheet or tabular content extracted.")
    with tabs[4]:
        for f in r["files"]:
            with st.container(border=True):
                st.markdown(f"**{f['name']}** · {f.get('status','unknown')}")
                st.caption(f.get("kind",""))
                st.write(f.get("metadata",{}))
                if f.get("vision_analysis"):
                    st.markdown("**Local vision-model interpretation**")
                    st.write(f["vision_analysis"])
                for warning in f.get("warnings",[]): st.warning(warning)
    with tabs[5]:
        st.write("Prompt injection pattern findings"); st.json(r["security_findings"])
        st.caption("PII masking and injection detection use heuristics. They do not replace enterprise DLP, sandboxing or security review.")
    with tabs[6]:
        for event in r["trace"]:
            st.markdown(f"- **{event['node']}** — {event['status']} · {event['detail']}")
    with tabs[7]:
        st.write("Memory is opt-in per analysis and stored in local SQLite.")
        if st.button("Clear all local memory"):
            memory.clear(); st.success("Local memory cleared.")
        for item in memory.recent(12):
            st.markdown(f"**{item['category']} · #{item['id']}**")
            st.caption(item["query"])
        st.subheader("Recent audit events")
        st.json(audit.recent(30))
    with tabs[8]:
        domains=[
        ("01 · Hallucination Prevention","Evidence-grounded excerpts and abstention."),
        ("02 · Self-Correcting RAG","Hybrid lexical retrieval, optional local embeddings, reranking and correction fallback."),
        ("03 · Autonomous Agent Reliability","Bounded auditable workflow graph with explicit trace."),
        ("04 · AI Security","Prompt-injection heuristics, untrusted content handling and PII minimization."),
        ("05 · Continual Learning","Evaluation hooks; model updates require a reviewed training pipeline."),
        ("06 · Long-Term Memory","Opt-in local SQLite memory with clear operation."),
        ("07 · Model Verification","Evidence overlap heuristic and contradiction signals; not formal proof."),
        ("08 · Multimodal Reasoning","Document, spreadsheet, image OCR, audio transcription and sampled video frame OCR when dependencies work."),
        ("09 · Privacy & Federated Learning","Local processing and federated averaging educational module."),
        ("10 · Trustworthy Enterprise AI","Audit trace and policy foundations; production IAM and compliance integrations remain required.")]
        for name,desc in domains:
            st.markdown(f"**{name}**"); st.caption(desc)
    st.download_button("Download analysis JSON",json.dumps(r,ensure_ascii=False,indent=2),file_name="trustworthy_ai_v3_report.json",mime="application/json")
st.divider()
st.caption("No paid APIs. Optional semantic embeddings download a public model locally on first use. For regulated production, add SSO/RBAC, TLS, tenant isolation, encryption, malware scanning, monitoring, backups and independent security validation.")
