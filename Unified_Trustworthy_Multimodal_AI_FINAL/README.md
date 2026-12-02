# Unified Trustworthy Multimodal Autonomous AI Intelligence Platform

One integrated project combining the ten requested domains in a single Streamlit application. No paid API keys or hosted AI APIs are required. Optional generation can run through a self-hosted Ollama instance; otherwise the application returns retrieved evidence excerpts and safe abstentions.

## Ten integrated domains
1. AI Hallucination Prevention — evidence-grounded answer policy and abstention.
2. Self-Correcting RAG — chunking, lexical retrieval, scoring, evidence overlap check and direct-evidence fallback.
3. Autonomous Agent Reliability — bounded workflow stages; no arbitrary shell or browser tools.
4. AI Security and Prompt Injection — heuristic prompt-injection detection, untrusted context handling, common PII masking.
5. Continual Learning — evaluation and data hooks; automatic model weight training is intentionally not enabled.
6. Long-Term Memory — opt-in SQLite memory, local-only, with clear-memory action.
7. AI Model Verification — heuristic evidence-overlap check; not formal proof.
8. Multimodal Reasoning — PDF, DOCX, CSV, XLSX, JSON, XML, text, image OCR, audio transcription, video metadata/frame OCR where dependencies work.
9. AI Privacy and Federated Learning — local-first processing, PII masking, a numeric federated averaging educational module.
10. Trustworthy Enterprise AI — workflow trace, verification results, local persistence foundations. Enterprise SSO/RBAC, tenant isolation, compliance and audit hardening remain deployment tasks.

## Quick start (Docker)
```powershell
Copy-Item .env.example .env # if using the example file
docker compose build
docker compose up -d
docker compose logs -f
```
Open http://localhost:8501

Stop:
```powershell
docker compose down
```

## Local run (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Optional local LLM with Ollama
Install Ollama separately and pull a locally supported model. Configure `.env`.
- Docker Desktop: `OLLAMA_HOST=http://host.docker.internal:11434`
- Linux: configure host gateway/network access.
- Set `OLLAMA_MODEL` to the exact locally installed model name.
No API key is used. Model weights are downloaded by Ollama separately and need sufficient disk/RAM/VRAM.

## Tests
```powershell
pip install -r requirements.txt
pytest -q
```

## Supported inputs
TXT, MD, PDF, DOCX, CSV, XLSX, JSON, XML, PNG, JPG/JPEG, WEBP, WAV, MP3, M4A, MP4, MOV. Actual extraction depends on file validity and installed parsers. OCR requires Tesseract; audio transcription requires faster-whisper and model weights; video processing requires OpenCV, FFmpeg and Tesseract.

## Architecture
- `src/ingestion.py`: format-specific extraction and table profiling
- `src/security.py`: upload limits, injection screening, PII masking
- `src/rag.py`: chunking, retrieval, optional local generation, correction fallback
- `src/agents.py`: bounded multi-step analysis workflow
- `src/memory.py`: opt-in SQLite memory
- `src/analytics.py`: data profiling
- `src/verification.py`: evidence overlap heuristic
- `src/federated_demo.py`: synthetic federated averaging demonstration
- `app.py`: normal-page Streamlit dashboard (sidebar hidden)

## Important limitations / production hardening
This is an advanced runnable reference implementation, not a certified enterprise AI product.
- Evidence overlap is lexical and can miss semantic contradictions; it cannot prove truth or prevent every hallucination.
- RAG uses lexical retrieval, not dense embeddings or cross-encoder reranking. Add a local embedding model and vector index for larger corpora.
- Agent execution is deliberately bounded; it does not execute uploaded code or invoke arbitrary tools.
- Continual learning is not automatic model fine-tuning. Build a reviewed dataset, offline training pipeline, evaluation gates and rollback before enabling updates.
- Memory is local SQLite and opt-in per request; add encryption, expiry, user/tenant scoping and deletion audit for production.
- Federated averaging is a mathematical demo, not a complete secure federated learning protocol. Add authenticated clients, secure aggregation, differential privacy and poisoning defenses.
- PII patterns are incomplete; never treat regex masking as complete DLP.
- Video processing samples frames and OCRs text; it does not yet provide general visual scene understanding.
- For public/enterprise deployment add SSO, RBAC, TLS, tenant isolation, encrypted storage, malware scanning, quotas, backups, audit retention, observability, threat modeling and penetration testing.
- Review all outputs before high-impact decisions.

## Data handling
Uploaded bytes are processed in memory and are not automatically saved as original files by the application. Analysis memory is saved only when the user opts in. SQLite data persists in `data/memory` through the Docker volume. Clear it using the dashboard memory tab or stop the service and remove the database file.

## Environment
Copy `.env.example` to `.env` if using the sample template. Never commit `.env`.


## V3 additions
- `src/retrieval.py`: hybrid lexical + optional CPU sentence-transformer retrieval.
- `src/agent_graph.py`: bounded, explicit, traceable agent workflow with abstention and self-correction fallback.
- `src/contradictions.py`: heuristic contradiction signals across retrieved evidence.
- Dashboard includes retrieval trace, possible conflicts, evidence and verification tabs.
- Optional local embeddings are enabled from the UI and configured by `EMBEDDING_MODEL`; the model is downloaded locally on first use. Keep it disabled for strictly offline operation after installation.
- Tests include hybrid lexical retrieval and agent graph behavior.

V3 still does not claim formal factual verification, full scene-level video understanding, automatic continual training, secure production federated learning, or enterprise SSO/RBAC. These require dedicated evaluation and deployment work.


## Final consolidated release additions
- Optional local Ollama text generation grounded in retrieved evidence (`OLLAMA_HOST`, `OLLAMA_MODEL`).
- Optional local Ollama vision model for image interpretation (`OLLAMA_VISION_MODEL`).
- Local JSONL audit events with metadata only; raw document contents are not written to audit log.
- Existing V3 hybrid retrieval, bounded agent graph, contradiction signals, memory, data analytics and federated averaging demo are retained.

## Optional Ollama setup
Run Ollama on the host and download compatible local models yourself. Configure:
```dotenv
OLLAMA_HOST=http://host.docker.internal:11434
OLLAMA_MODEL=<your-local-text-model>
OLLAMA_VISION_MODEL=<your-local-vision-model>
```
Model names must match models installed in your Ollama instance. Keep these blank to use evidence-only mode. No paid API key is used.

## Final release scope
This single package consolidates the prior project iterations. It includes the complete runnable baseline and extension points for all ten domains. It does **not** claim complete enterprise-grade autonomous learning, secure production federated learning, formal theorem-based verification, or universal understanding of every file format. Audio/video/image capabilities depend on installed local model/parser support. Production deployment still requires authentication, authorization, encryption, tenant isolation, retention controls, malware scanning, backup/restore, monitoring and independent security assessment.
