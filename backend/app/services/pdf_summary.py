"""Generate downloadable Doctor Visit Summary PDFs using PyMuPDF."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pymupdf

from app.core.config import get_settings


def generate_doctor_summary_pdf(
    user_id: str,
    title: str,
    documents: list[dict[str, Any]],
    unverified_items: list[dict[str, Any]],
    disclaimer: str,
) -> str:
    """Render an informational Doctor Visit Summary PDF into private local storage."""
    settings = get_settings()
    base_dir = Path(settings.LOCAL_STORAGE_PATH).resolve()
    summaries_dir = (base_dir / "summaries" / str(user_id)).resolve()
    summaries_dir.mkdir(parents=True, exist_ok=True)

    pdf_path = summaries_dir / f"summary_{uuid.uuid4().hex}.pdf"
    doc = pymupdf.open()
    page = doc.new_page()
    y = 48

    def write_line(text: str, fontsize: int = 10, bold: bool = False, color=(0.08, 0.12, 0.2)):
        nonlocal page, y
        if y > 760:
            page = doc.new_page()
            y = 48
        page.insert_text(
            (46, y),
            text[:115],
            fontsize=fontsize,
            fontname="hebo" if bold else "helv",
            color=color,
        )
        y += fontsize + 6

    write_line("MediLens - Doctor Visit Summary (Informational)", fontsize=15, bold=True, color=(0.05, 0.35, 0.45))
    write_line(f"Title: {title}", fontsize=11, bold=True)
    write_line(f"Generated (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')}")
    y += 4
    write_line(disclaimer, fontsize=8, color=(0.55, 0.2, 0.15))
    y += 10

    for d in documents:
        write_line(
            f"Report: {d['filename']} | Category: {d['category']} | Date: {d.get('report_date') or 'N/A'}",
            fontsize=11,
            bold=True,
        )
        if d.get("lab_name"):
            write_line(f"  Lab: {d['lab_name']}", fontsize=9)
        params = d.get("parameters", [])
        if not params:
            write_line("  (No structured parameters extracted yet.)", fontsize=9)
        for p in params:
            line = (
                f"  - {p['name']}: {p.get('value') or 'N/A'} {p.get('unit') or ''} "
                f"| Ref: {p.get('reference_range') or 'N/A'} | {p.get('validation_status')}"
            )
            write_line(line, fontsize=9)
        y += 6

    if unverified_items:
        write_line("Items Requiring Manual Verification", fontsize=11, bold=True, color=(0.6, 0.35, 0.05))
        for item in unverified_items:
            write_line(
                f"  - {item['name']} ({item.get('value') or 'N/A'}) from {item['filename']} "
                f"[status: {item['verification_status']}]",
                fontsize=9,
            )
        y += 6

    write_line("Suggested Questions to Discuss With Your Healthcare Professional", fontsize=11, bold=True)
    questions = [
        "1. Which of these results are clinically meaningful in the context of my health history?",
        "2. Should any values outside the printed reference range be re-tested?",
        "3. Are there lifestyle, dietary, or follow-up steps you recommend?",
    ]
    for q in questions:
        write_line(f"  {q}", fontsize=9)

    doc.save(str(pdf_path))
    doc.close()
    return pdf_path.relative_to(base_dir).as_posix()
