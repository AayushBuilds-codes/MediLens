"""Week 1 end-to-end tests against live Neon PostgreSQL (medilens_db).

Uses strictly synthetic test data and cleans up all created users/documents/files.
"""

from __future__ import annotations

import sys
import uuid
from pathlib import Path

import pymupdf as fitz
import pytest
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


def _make_synthetic_cbc_pdf() -> bytes:
    """Create a tiny synthetic CBC lab report PDF (no real patient data)."""
    doc = fitz.open()
    page = doc.new_page()
    lines = [
        "SYNTHETIC DIAGNOSTIC LAB - DEMO REPORT",
        "Report Type: Complete Blood Count (CBC)",
        "Test Name          Result    Unit       Reference Range",
        "Hemoglobin         13.8      g/dL       13.0 - 17.0",
        "WBC Count          6.5       10^3/uL    4.0 - 11.0",
        "Platelet Count     250       10^3/uL    150 - 450",
    ]
    y = 72
    for line in lines:
        page.insert_text((50, y), line, fontsize=11)
        y += 22
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


@pytest.fixture()
def test_emails():
    suffix = uuid.uuid4().hex[:10]
    email_a = f"medilens_test_a_{suffix}@example.com"
    email_b = f"medilens_test_b_{suffix}@example.com"
    yield email_a, email_b
    # Cleanup test users (cascades documents, ocr_results, audit_logs)
    with SessionLocal() as db:
        db.execute(delete(User).where(User.email.in_([email_a, email_b])))
        db.commit()


def test_health_check():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["database"] == "connected"
    assert body["pgvector"] is True


def test_week1_auth_upload_ocr_isolation_and_cleanup(test_emails):
    email_a, email_b = test_emails
    password = "StrongTestPassword!123"

    # 1. Register User A
    r_reg = client.post(
        "/api/auth/register",
        json={
            "email": email_a,
            "full_name": "Test User A",
            "password": password,
            "preferred_language": "en",
        },
    )
    assert r_reg.status_code == 201, r_reg.text
    # Duplicate registration blocked
    r_dup = client.post(
        "/api/auth/register",
        json={"email": email_a, "full_name": "Dup", "password": password},
    )
    assert r_dup.status_code == 409

    # 2. Invalid login rejected
    r_bad = client.post("/api/auth/login", json={"email": email_a, "password": "WrongPassword"})
    assert r_bad.status_code == 401

    # 3. Valid login & profile
    r_login = client.post("/api/auth/login", json={"email": email_a, "password": password})
    assert r_login.status_code == 200
    tokens = r_login.json()
    headers_a = {"Authorization": f"Bearer {tokens['access_token']}"}

    r_prof = client.get("/api/auth/profile", headers=headers_a)
    assert r_prof.status_code == 200
    assert r_prof.json()["email"] == email_a

    # 4. Refresh token works
    r_ref = client.post("/api/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert r_ref.status_code == 200
    headers_a = {"Authorization": f"Bearer {r_ref.json()['access_token']}"}

    # 5. File validation rejects unsupported extension & fake PDF
    r_txt = client.post(
        "/api/documents/upload",
        headers=headers_a,
        files={"file": ("notes.txt", b"plain text", "text/plain")},
    )
    assert r_txt.status_code == 400

    r_fake_pdf = client.post(
        "/api/documents/upload",
        headers=headers_a,
        files={"file": ("fake.pdf", b"not actually a pdf", "application/pdf")},
    )
    assert r_fake_pdf.status_code == 400

    # 6. Upload synthetic CBC PDF
    pdf_bytes = _make_synthetic_cbc_pdf()
    r_up = client.post(
        "/api/documents/upload",
        headers=headers_a,
        files={"file": ("synthetic_report.pdf", pdf_bytes, "application/pdf")},
    )
    assert r_up.status_code == 201, r_up.text
    doc_id = r_up.json()["id"]

    # Duplicate upload detection
    r_dup_doc = client.post(
        "/api/documents/upload",
        headers=headers_a,
        files={"file": ("synthetic_report_copy.pdf", pdf_bytes, "application/pdf")},
    )
    assert r_dup_doc.status_code == 409

    # 7. Ownership isolation: User B cannot access User A's document
    client.post(
        "/api/auth/register",
        json={"email": email_b, "full_name": "Test User B", "password": password},
    )
    r_login_b = client.post("/api/auth/login", json={"email": email_b, "password": password})
    headers_b = {"Authorization": f"Bearer {r_login_b.json()['access_token']}"}
    assert client.get(f"/api/documents/{doc_id}", headers=headers_b).status_code == 404
    assert client.post(f"/api/documents/{doc_id}/analyze", headers=headers_b).status_code == 404
    assert client.delete(f"/api/documents/{doc_id}", headers=headers_b).status_code == 404

    # 8. Analyze (OpenCV preprocessing + PDF text/OCR extraction)
    r_an = client.post(f"/api/documents/{doc_id}/analyze", headers=headers_a)
    assert r_an.status_code == 200, r_an.text
    analyzed = r_an.json()
    assert analyzed["processing_status"] == "ocr_completed"
    assert analyzed["category"] == "CBC"
    assert len(analyzed["ocr_results"]) == 1
    ocr_page = analyzed["ocr_results"][0]
    assert "Hemoglobin" in ocr_page["raw_text"]
    assert len(ocr_page["blocks_json"]) >= 5
    assert ocr_page["preprocessing_metadata"]["denoised"] is True

    # 9. Logout invalidates token
    assert client.post("/api/auth/logout", headers=headers_a).status_code == 200
    assert client.get("/api/auth/profile", headers=headers_a).status_code == 401

    # 10. Log back in and safely delete document
    r_relogin = client.post("/api/auth/login", json={"email": email_a, "password": password})
    headers_a2 = {"Authorization": f"Bearer {r_relogin.json()['access_token']}"}
    assert client.delete(f"/api/documents/{doc_id}", headers=headers_a2).status_code == 200
    assert client.get(f"/api/documents/{doc_id}", headers=headers_a2).status_code == 404
