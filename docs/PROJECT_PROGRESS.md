# MediLens – Project Progress Checklist

**Tagline:** Understand Your Health Records, Intelligently.  
**Database:** Neon Serverless PostgreSQL (`weathered-art-56504802` / `medilens_db`)  
**Vector Search:** `pgvector 0.8.7`

## Week 1 – Foundation (Completed & Verified)
- [x] Link existing Neon project (`weathered-art-56504802`, org `org-wild-dream-39174370`, branch `production`)
- [x] Create `medilens_db` and verify `pgvector 0.8.7`
- [x] Install Neon workspace skills (7 skills) and configure Neon MCP (`codex`)
- [x] Configure SQLAlchemy 2.0 + Alembic migrations (10 tables)
- [x] FastAPI bcrypt + JWT auth with `token_version` logout invalidation
- [x] Private local storage, magic-byte validation, SHA-256 duplicate detection
- [x] OpenCV preprocessing + PyMuPDF embedded PDF OCR + PaddleOCR hook
- [x] `backend/tests/test_week1.py` passed (`2 passed`)

## Week 2 – ML/DL Engine (Completed & Verified)
- [x] Synthetic annotated laboratory report dataset (`data/sample/synthetic_lab_reports.json`) + `data/README.md`
- [x] Leakage-free patient-grouped split loader (`ml_engine/training/dataset.py`)
- [x] Rule-based extraction baseline (`ml_engine/medical_ner/rule_based.py`)
- [x] BioBERT wrapper (`dmis-lab/biobert-base-cased-v1.2`) + LayoutLMv3 evaluation note
- [x] Parameter normalization & safe unit conversion (`ml_engine/validation/normalizer.py`)
- [x] Reference-range validation engine (`ml_engine/validation/validator.py`)
- [x] Real evaluation run (`scripts/run_week2_eval.py` -> `experiments/week2_eval_results.json`)
- [x] Analysis APIs (`/api/analysis/*`) saving `medical_parameters` & `medical_history`
- [x] `backend/tests/test_week2.py` passed (`2 passed`)

## Week 3 – RAG, pgvector, Medical Intelligence & Analytics (Completed & Verified)
- [x] Chunking & embedding module with dynamic dimension detection (`ml_engine/embeddings/embedder.py`)
- [x] pgvector semantic search with strict `user_id` isolation (`backend/app/api/assistant.py`)
- [x] Grounded RAG assistant (English & Hindi, citations, optional Gemini API)
- [x] Separated general medical knowledge glossary (`ml_engine/rag/knowledge_base.py`)
- [x] Historical timeline & Recharts trends APIs (`backend/app/api/history.py`)
- [x] Downloadable Doctor Visit Summary PDF generator (`backend/app/services/pdf_summary.py`)
- [x] Real RAG evaluation run (`scripts/run_week3_eval.py` -> `experiments/week3_rag_eval.json`)
- [x] `backend/tests/test_week3.py` passed (`1 passed`)

## Week 4 – Frontend, Security, Docker, CI & Docs (Completed & Verified)
- [x] React + TypeScript + Vite + Tailwind CSS + Recharts frontend (all 12 pages)
- [x] Light/dark theme, responsive sidebar, inline parameter correction, PDF download
- [x] Rate-limiting middleware (`backend/app/middleware/rate_limit.py`) & account deletion (`DELETE /api/auth/account`)
- [x] Backend & frontend Dockerfiles + `docker-compose.yml`
- [x] GitHub Actions CI workflow (`.github/workflows/ci.yml`)
- [x] Portfolio `README.md` with architecture diagram & real evaluation metrics
