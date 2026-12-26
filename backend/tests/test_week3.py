"""Week 3 tests: pgvector RAG indexing, cross-user leakage prevention, trends, and PDF summaries."""

from __future__ import annotations

import sys
import uuid
from pathlib import Path

import pymupdf as fitz
from fastapi.testclient import TestClient
from sqlalchemy import delete

BACKEND_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BACKEND_DIR.parent
for p in (str(BACKEND_DIR), str(ROOT_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.database.session import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models.user import User  # noqa: E402


client = TestClient(app)


def _make_pdf(lines: list[str]) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    y = 72
    for line in lines:
        page.insert_text((50, y), line, fontsize=11)
        y += 22
    b = doc.tobytes()
    doc.close()
    return b


def test_week3_rag_isolation_trends_and_pdf():
    suffix = uuid.uuid4().hex[:10]
    email_a = f"medilens_w3_a_{suffix}@example.com"
    email_b = f"medilens_w3_b_{suffix}@example.com"
    pw = "StrongTestPassword!123"
    try:
        # User A registers, uploads, analyzes, extracts, indexes
        client.post("/api/auth/register", json={"email": email_a, "full_name": "W3 A", "password": pw})
        tok_a = client.post("/api/auth/login", json={"email": email_a, "password": pw}).json()["access_token"]
        h_a = {"Authorization": f"Bearer {tok_a}"}

        pdf_a = _make_pdf([
            "METRO SYNTHETIC LAB",
            "Date: 2026-04-01",
            "Complete Blood Count (CBC)",
            "Hemoglobin 14.2 g/dL 13.0 - 17.0",
            "Fasting Glucose 95 mg/dL 70 - 99",
        ])
        doc_id = client.post(
            "/api/documents/upload",
            headers=h_a,
            files={"file": ("w3_report.pdf", pdf_a, "application/pdf")},
        ).json()["id"]
        client.post(f"/api/documents/{doc_id}/analyze", headers=h_a)
        client.post(f"/api/analysis/extract/{doc_id}", headers=h_a)

        idx = client.post(f"/api/assistant/index/{doc_id}", headers=h_a)
        assert idx.status_code == 200, idx.text
        assert idx.json()["chunks_indexed"] >= 1
        assert idx.json()["embedding_dim"] > 0

        # English RAG query
        chat_en = client.post(
            "/api/assistant/chat",
            headers=h_a,
            json={"question": "What is my hemoglobin value?", "language": "en"},
        )
        assert chat_en.status_code == 200, chat_en.text
        body_en = chat_en.json()
        assert body_en["grounded"] is True
        assert "14.2" in body_en["answer"]
        assert len(body_en["sources"]) >= 1
        session_id = body_en["session_id"]

        # Hindi RAG query
        chat_hi = client.post(
            "/api/assistant/chat",
            headers=h_a,
            json={"question": "Explain hemoglobin", "session_id": session_id, "language": "hi"},
        )
        assert chat_hi.status_code == 200
        assert "हीमोग्लोबिन" in chat_hi.json()["answer"]

        # Cross-user RAG isolation: User B must NEVER retrieve User A's report
        client.post("/api/auth/register", json={"email": email_b, "full_name": "W3 B", "password": pw})
        tok_b = client.post("/api/auth/login", json={"email": email_b, "password": pw}).json()["access_token"]
        h_b = {"Authorization": f"Bearer {tok_b}"}
        chat_b = client.post(
            "/api/assistant/chat",
            headers=h_b,
            json={"question": "What is my hemoglobin value?", "language": "en"},
        )
        assert chat_b.status_code == 200
        assert "14.2" not in chat_b.json()["answer"]
        assert len(chat_b.json()["sources"]) == 0

        # History, timeline & trends
        assert len(client.get("/api/history", headers=h_a).json()) >= 2
        assert len(client.get("/api/history/timeline", headers=h_a).json()) == 1
        trends = client.get("/api/history/trends", headers=h_a).json()["series"]
        assert any("Hemoglobin" in k for k in trends.keys())

        # Doctor Visit Summary PDF generation & download
        sum_resp = client.post(
            "/api/summary/generate",
            headers=h_a,
            json={"title": "Annual Checkup Summary", "document_ids": [doc_id], "language": "en"},
        )
        assert sum_resp.status_code == 200, sum_resp.text
        sum_id = sum_resp.json()["id"]
        dl = client.get(f"/api/summary/{sum_id}/download", headers=h_a)
        assert dl.status_code == 200
        assert dl.content.startswith(b"%PDF-")

        # Delete conversation
        assert client.delete(f"/api/assistant/history/{session_id}", headers=h_a).status_code == 200
        # Account deletion endpoint test on User B
        assert client.delete("/api/auth/account", headers=h_b).status_code == 200
    finally:
        with SessionLocal() as db:
            db.execute(delete(User).where(User.email.in_([email_a, email_b])))
            db.commit()
