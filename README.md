# MediLens — AI-Powered Medical Report Intelligence Platform

> **Understand Your Health Records, Intelligently.**

> **Medical Disclaimer:** MediLens is an informational medical-document intelligence platform. It **does not** diagnose diseases, prescribe medication, or recommend treatment changes. Always consult a qualified healthcare professional.

---

## Key Features
- **Secure Authentication & Isolation:** FastAPI JWT (access + refresh tokens), `bcrypt` password hashing, `token_version` logout invalidation, account deletion, and strict per-user ownership checks on every query.
- **Private Document Storage & Validation:** Local private storage during development, magic-byte signature validation (PDF, JPG, PNG), file-size limits, SHA-256 duplicate detection, and safe cascading deletion.
- **Intelligent OCR & Preprocessing:** OpenCV pipeline (grayscale, non-local means denoising, CLAHE contrast enhancement, skew deskewing), PyMuPDF embedded PDF text extraction with exact bounding boxes, and lazy PaddleOCR integration hook.
- **Structured Medical Extraction & Explainability:** Rule-based baseline extraction, parameter normalization, safe parameter-specific unit conversion, BioBERT (`dmis-lab/biobert-base-cased-v1.2`) integration wrapper, validation strictly against printed lab reference ranges, source text/page tracking, and inline manual corrections with edit history.
- **Neon pgvector RAG Assistant (English & Hindi):** Document chunking, dynamic-dimension vector storage in Neon Serverless PostgreSQL (`pgvector 0.8.7`), strict user-isolated cosine-similarity retrieval, grounded answers with page citations, separated general medical education glossary, and optional Gemini API enhancement.
- **Health Trends & Doctor Visit Summary PDFs:** Recharts time-series visualization grouped by matching parameter and unit, plus downloadable informational PDF summaries.

---

## System Architecture

```mermaid
flowchart LR
  UI[React + TypeScript + Tailwind + Recharts] --> API[FastAPI Backend]
  API --> AUTH[JWT + bcrypt + Rate Limiter]
  API --> STORAGE[Private Storage: PDF/JPG/PNG]
  API --> ML[ML Engine: OpenCV + OCR + NER + Validation]
  API --> RAG[RAG Engine: Chunking + Embeddings + Glossary]
  API --> DB[(Neon Serverless PostgreSQL + pgvector)]
```

---

## Database Schema (Neon PostgreSQL `medilens_db`)

10 tables managed by SQLAlchemy 2.0 & Alembic:
`users`, `documents`, `ocr_results`, `medical_parameters`, `medical_history`, `document_chunks` (dimensionless `pgvector` column), `chat_history`, `report_summaries`, `model_experiments`, `audit_logs`.

---

## Actual Evaluation Results (No Fabricated Metrics)

All results below were produced by running real scripts on `data/sample/synthetic_lab_reports.json` (100% synthetic data, 12 reports, 11 patient groups, 42 annotated entities, zero real patient records):

### Week 2 Extraction Evaluation (`scripts/run_week2_eval.py`)
| Metric | Full Dataset (42 entities) | Held-Out Test Split (5 entities) |
| --- | ---: | ---: |
| Precision | 1.0000 | 1.0000 |
| Recall | 1.0000 | 1.0000 |
| F1-Score | 1.0000 | 1.0000 |
| Exact Match Accuracy | 1.0000 | 1.0000 |

- **BioBERT status (`dmis-lab/biobert-base-cased-v1.2`):** Wrapper implemented; `transformers`/`torch` not installed in the local Python 3.13 runtime (`available_in_runtime: false`).
- **OCR perturbation sanity check:** Clean CER `0.0`, perturbed CER `0.0083`, perturbed WER `0.0476`.

### Week 3 RAG Evaluation (`scripts/run_week3_eval.py`)
- **Embedding model:** `lexical_hash_v1` (128-dim local fallback; pluggable with `NeuML/pubmedbert-base-embeddings`)
- **Retrieval Precision@1:** `0.6667` (4/6 supported questions)
- **Citation Correctness:** `1.0000`
- **Groundedness Rate:** `1.0000`
- **Unsupported Answer Rate:** `0.0000`

---

## Quick Start

### 1. Backend (FastAPI + Neon PostgreSQL)
```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
API docs: `http://localhost:8000/docs`

### 2. Frontend (React + Vite + Tailwind)
```powershell
cd frontend
npm run dev
```
App URL: `http://localhost:5173`

### 3. Run Evaluations & Tests
```powershell
backend\.venv\Scripts\python.exe scripts\run_week2_eval.py
backend\.venv\Scripts\python.exe scripts\run_week3_eval.py
backend\.venv\Scripts\pytest.exe backend\tests -v
```

### 4. Docker Compose
```powershell
docker compose up --build
```

---

## Known Limitations & Future Improvements
- **PaddleOCR runtime:** Not installed in the local Python 3.13 venv; digital PDFs extract via PyMuPDF with exact coordinates, while scanned raster images return `ocr_engine_unavailable` until run in a Python 3.12 / Docker image with PaddleOCR installed.
- **Dense Biomedical Models:** Installing `torch`, `transformers`, and `sentence-transformers` enables BioBERT (`dmis-lab/biobert-base-cased-v1.2`) and `NeuML/pubmedbert-base-embeddings` to improve retrieval precision on clinical synonyms.
- **Regulatory Scope:** MediLens is a portfolio/educational prototype using synthetic data and does **not** claim HIPAA/DPDP regulatory compliance.
