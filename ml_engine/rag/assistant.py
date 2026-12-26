"""Grounded RAG response synthesis for MediLens Assistant (English & Hindi)."""

from __future__ import annotations

import os
from typing import Any

from ml_engine.rag.knowledge_base import lookup_medical_knowledge


DISCLAIMER_EN = (
    "Informational only: MediLens does not diagnose diseases, prescribe medication, "
    "or recommend treatment changes. Please consult a qualified healthcare professional."
)
DISCLAIMER_HI = (
    "केवल जानकारी के लिए: MediLens बीमारी का निदान नहीं करता, दवा नहीं लिखता, "
    "और उपचार बदलने की सलाह नहीं देता। कृपया योग्य डॉक्टर से परामर्श लें।"
)


def synthesize_grounded_answer(
    question: str,
    retrieved_chunks: list[dict[str, Any]],
    structured_params: list[dict[str, Any]],
    language: str = "en",
) -> dict[str, Any]:
    """Build a strictly grounded response separating report facts from general education.

    Uses Gemini API only if `GEMINI_API_KEY` is explicitly configured; otherwise produces
    a deterministic, strictly grounded extractive summary with full citations.
    """
    lang = "hi" if language == "hi" else "en"
    disclaimer = DISCLAIMER_HI if lang == "hi" else DISCLAIMER_EN
    knowledge = lookup_medical_knowledge(question, language=lang)

    sources = [
        {
            "document_id": c["document_id"],
            "filename": c["filename"],
            "page_number": c["page_number"],
            "similarity": c.get("similarity"),
            "excerpt": c["content"][:220],
        }
        for c in retrieved_chunks
    ]

    # Match structured parameters mentioned in the question
    q_low = question.lower()
    matched_params = [
        p
        for p in structured_params
        if (p.get("normalized_name") or "").lower() in q_low
        or any(tok in (p.get("normalized_name") or "").lower() for tok in q_low.split() if len(tok) >= 3)
    ]

    if not retrieved_chunks and not matched_params and not knowledge:
        msg = (
            "आपकी अपलोड की गई रिपोर्टों में इस प्रश्न का उत्तर देने के लिए पर्याप्त जानकारी नहीं मिली। "
            "कृपया संबंधित रिपोर्ट अपलोड और इंडेक्स करें।"
            if lang == "hi"
            else "I could not find sufficient information in your uploaded reports to answer this question. "
            "Please upload and analyze the relevant report first."
        )
        return {
            "answer": f"{msg}\n\n{disclaimer}",
            "sources": [],
            "general_knowledge": [],
            "grounded": False,
        }

    parts: list[str] = []

    if matched_params:
        heading = "आपकी रिपोर्ट से निकाले गए तथ्य:" if lang == "hi" else "From Your Uploaded Reports (Extracted Facts):"
        parts.append(heading)
        for p in matched_params[:6]:
            val_str = f"{p.get('raw_value')} {p.get('normalized_unit') or ''}".strip()
            ref_str = p.get("raw_reference_range") or ("उपलब्ध नहीं" if lang == "hi" else "Not printed")
            date_str = p.get("report_date") or "Unknown date"
            parts.append(
                f"- **{p.get('normalized_name')}**: {val_str} "
                f"(Ref: {ref_str}, Status: {p.get('validation_status')}, "
                f"Report: {p.get('filename')}, Date: {date_str}, Page: {p.get('source_page')})"
            )
    elif retrieved_chunks:
        heading = "आपकी रिपोर्टों के प्रासंगिक अंश:" if lang == "hi" else "Relevant Excerpts From Your Reports:"
        parts.append(heading)
        for c in retrieved_chunks[:3]:
            parts.append(f"- [{c['filename']}, Page {c['page_number']}]: \"{c['content'][:240]}\"")

    if knowledge:
        k_heading = (
            "\nसामान्य शैक्षिक जानकारी (आपकी रिपोर्ट से अलग):"
            if lang == "hi"
            else "\nGeneral Educational Information (Separate From Your Report):"
        )
        parts.append(k_heading)
        for k in knowledge[:3]:
            parts.append(f"- **{k['term']}**: {k['explanation']} ({k['source']})")

    # Optional Gemini enhancement only when user explicitly configured GEMINI_API_KEY
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if gemini_key and gemini_key != "replace_me":
        # Keep deterministic grounded fallback if API call fails or SDK isn't installed
        try:
            import httpx

            prompt = (
                f"Answer strictly using the facts below in {'Hindi' if lang == 'hi' else 'English'}. "
                "Do not diagnose, prescribe, or invent values.\n\n"
                + "\n".join(parts)
                + f"\n\nQuestion: {question}"
            )
            resp = httpx.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_key}",
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=15.0,
            )
            if resp.status_code == 200:
                text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                return {
                    "answer": f"{text}\n\n{disclaimer}",
                    "sources": sources,
                    "general_knowledge": knowledge,
                    "grounded": bool(sources or matched_params),
                }
        except Exception:
            pass

    parts.append(f"\n{disclaimer}")
    return {
        "answer": "\n".join(parts),
        "sources": sources,
        "general_knowledge": knowledge,
        "grounded": bool(sources or matched_params),
    }
