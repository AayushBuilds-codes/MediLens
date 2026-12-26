"""Week 2 tests: parameter extraction, normalization, validation, manual correction, and comparison."""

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
from ml_engine.validation.normalizer import convert_compatible_unit  # noqa: E402
from ml_engine.validation.validator import validate_against_reference_range  # noqa: E402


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


def test_unit_conversion_and_validation():
    assert convert_compatible_unit("Fasting Glucose", 5.5, "mmol/L", "mg/dL") == pytest.approx(99.1, rel=1e-2)
    assert convert_compatible_unit("Hemoglobin", 13.0, "g/dL", "U/L") is None
    assert validate_against_reference_range(13.8, 13.0, 17.0, 0.9) == "Within Reference Range"
    assert validate_against_reference_range(11.0, 13.0, 17.0, 0.9) == "Below Reference Range"
    assert validate_against_reference_range(19.0, 13.0, 17.0, 0.9) == "Above Reference Range"
    assert validate_against_reference_range(13.8, None, None, 0.9) == "Unable to Determine"
    assert validate_against_reference_range(13.8, 13.0, 17.0, 0.4) == "Requires Manual Verification"


def test_week2_extraction_verify_and_compare():
    email = f"medilens_w2_{uuid.uuid4().hex[:10]}@example.com"
    pw = "StrongTestPassword!123"
    try:
        client.post("/api/auth/register", json={"email": email, "full_name": "W2 Tester", "password": pw})
        tok = client.post("/api/auth/login", json={"email": email, "password": pw}).json()["access_token"]
        headers = {"Authorization": f"Bearer {tok}"}

        pdf1 = _make_pdf([
            "SUNRISE SYNTHETIC LAB",
            "Date: 2026-01-10",
            "Complete Blood Count (CBC)",
            "Hemoglobin 13.8 g/dL 13.0 - 17.0",
            "WBC Count 6.4 10^3/uL 4.0 - 11.0",
        ])
        pdf2 = _make_pdf([
            "SUNRISE SYNTHETIC LAB",
            "Date: 2026-03-10",
            "Complete Blood Count (CBC)",
            "Hemoglobin 11.5 g/dL 13.0 - 17.0",
            "WBC Count 12.2 10^3/uL 4.0 - 11.0",
        ])

        d1 = client.post("/api/documents/upload", headers=headers, files={"file": ("cbc1.pdf", pdf1, "application/pdf")}).json()["id"]
        d2 = client.post("/api/documents/upload", headers=headers, files={"file": ("cbc2.pdf", pdf2, "application/pdf")}).json()["id"]

        client.post(f"/api/documents/{d1}/analyze", headers=headers)
        client.post(f"/api/documents/{d2}/analyze", headers=headers)

        ex1 = client.post(f"/api/analysis/extract/{d1}", headers=headers)
        assert ex1.status_code == 200, ex1.text
        params1 = ex1.json()["parameters"]
        assert len(params1) == 2
        hb1 = next(p for p in params1 if p["normalized_name"] == "Hemoglobin")
        assert hb1["validation_status"] == "Within Reference Range"

        ex2 = client.post(f"/api/analysis/extract/{d2}", headers=headers)
        assert ex2.status_code == 200
        params2 = ex2.json()["parameters"]
        hb2 = next(p for p in params2 if p["normalized_name"] == "Hemoglobin")
        assert hb2["validation_status"] == "Below Reference Range"

        # Manual correction & verification
        ver = client.post(
            "/api/analysis/verify",
            headers=headers,
            json={
                "parameter_id": hb2["id"],
                "corrected_value": "13.2",
                "verification_status": "verified",
                "reason": "Confirmed from printed PDF",
            },
        )
        assert ver.status_code == 200
        assert ver.json()["is_manually_corrected"] is True
        assert ver.json()["validation_status"] == "Within Reference Range"
        assert len(ver.json()["correction_history"]) == 1

        # Historical comparison
        cmp = client.post("/api/analysis/compare", headers=headers, json={"document_ids": [d1, d2]})
        assert cmp.status_code == 200
        hb_cmp = next(c for c in cmp.json()["comparisons"] if c["parameter_name"] == "Hemoglobin")
        assert hb_cmp["compatible"] is True
        assert len(hb_cmp["values"]) == 2
    finally:
        with SessionLocal() as db:
            db.execute(delete(User).where(User.email == email))
            db.commit()
