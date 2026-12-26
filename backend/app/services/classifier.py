"""Rule-based baseline classifier for medical report categories."""

from __future__ import annotations


VALID_CATEGORIES = [
    "CBC",
    "Lipid Profile",
    "Liver Function Test",
    "Kidney Function Test",
    "Thyroid Profile",
    "Blood Glucose",
    "Urine Test",
    "Vitamin Profile",
    "Other",
]

CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "CBC": ["hemoglobin", "haemoglobin", "wbc", "rbc", "platelet", "hematocrit", "mcv", "mch", "complete blood count", "cbc"],
    "Lipid Profile": ["cholesterol", "ldl", "hdl", "triglyceride", "vldl", "lipid profile"],
    "Liver Function Test": ["bilirubin", "sgot", "sgpt", "ast", "alt", "alkaline phosphatase", "albumin", "liver function", "lft"],
    "Kidney Function Test": ["creatinine", "urea", "bun", "egfr", "uric acid", "kidney function", "renal", "kft"],
    "Thyroid Profile": ["tsh", "triiodothyronine", "thyroxine", "free t3", "free t4", "thyroid"],
    "Blood Glucose": ["glucose", "hba1c", "fasting blood sugar", "fbs", "ppbs", "blood sugar"],
    "Urine Test": ["urinalysis", "urine", "specific gravity", "leukocyte esterase", "nitrite"],
    "Vitamin Profile": ["vitamin d", "vitamin b12", "25-oh", "folate", "ferritin"],
}


def classify_report_text(text: str, filename: str = "") -> str:
    """Return the best-matching report category based on filename and OCR text."""
    combined = f"{filename} {text}".lower()
    best_category = "Other"
    best_score = 0

    for category, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in combined)
        if score > best_score:
            best_score = score
            best_category = category

    return best_category
