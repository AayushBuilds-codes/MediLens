"""Parameter name normalization, numeric parsing, reference-range parsing, and safe unit conversion."""

from __future__ import annotations

import re


# Canonical aliases mapping raw lab label variations to normalized parameter names.
PARAMETER_ALIASES: dict[str, str] = {
    "hemoglobin": "Hemoglobin",
    "haemoglobin": "Hemoglobin",
    "hb": "Hemoglobin",
    "hgb": "Hemoglobin",
    "wbc": "WBC Count",
    "wbc count": "WBC Count",
    "white blood cell": "WBC Count",
    "white blood cell count": "WBC Count",
    "total leukocyte count": "WBC Count",
    "tlc": "WBC Count",
    "rbc": "RBC Count",
    "rbc count": "RBC Count",
    "red blood cell": "RBC Count",
    "platelet": "Platelet Count",
    "platelet count": "Platelet Count",
    "platelets": "Platelet Count",
    "hematocrit": "Hematocrit",
    "haematocrit": "Hematocrit",
    "pcv": "Hematocrit",
    "mcv": "MCV",
    "mch": "MCH",
    "mchc": "MCHC",
    "fasting glucose": "Fasting Glucose",
    "fasting blood sugar": "Fasting Glucose",
    "fbs": "Fasting Glucose",
    "glucose fasting": "Fasting Glucose",
    "postprandial glucose": "Postprandial Glucose",
    "ppbs": "Postprandial Glucose",
    "random glucose": "Random Glucose",
    "rbs": "Random Glucose",
    "hba1c": "HbA1c",
    "glycated hemoglobin": "HbA1c",
    "total cholesterol": "Total Cholesterol",
    "cholesterol total": "Total Cholesterol",
    "hdl": "HDL Cholesterol",
    "hdl cholesterol": "HDL Cholesterol",
    "ldl": "LDL Cholesterol",
    "ldl cholesterol": "LDL Cholesterol",
    "vldl": "VLDL Cholesterol",
    "triglycerides": "Triglycerides",
    "triglyceride": "Triglycerides",
    "tg": "Triglycerides",
    "tsh": "TSH",
    "free t3": "Free T3",
    "ft3": "Free T3",
    "free t4": "Free T4",
    "ft4": "Free T4",
    "total bilirubin": "Total Bilirubin",
    "bilirubin total": "Total Bilirubin",
    "alt": "ALT",
    "sgpt": "ALT",
    "ast": "AST",
    "sgot": "AST",
    "alkaline phosphatase": "Alkaline Phosphatase",
    "alp": "Alkaline Phosphatase",
    "albumin": "Albumin",
    "creatinine": "Creatinine",
    "serum creatinine": "Creatinine",
    "blood urea nitrogen": "Blood Urea Nitrogen",
    "bun": "Blood Urea Nitrogen",
    "urea": "Urea",
    "uric acid": "Uric Acid",
    "egfr": "eGFR",
    "vitamin d": "Vitamin D",
    "25-oh vitamin d": "Vitamin D",
    "vitamin b12": "Vitamin B12",
    "ferritin": "Ferritin",
}

UNIT_ALIASES: dict[str, str] = {
    "g/dl": "g/dL",
    "gm/dl": "g/dL",
    "mg/dl": "mg/dL",
    "mmol/l": "mmol/L",
    "umol/l": "umol/L",
    "u/l": "U/L",
    "iu/l": "IU/L",
    "uiu/ml": "uIU/mL",
    "miu/l": "uIU/mL",
    "ng/dl": "ng/dL",
    "ng/ml": "ng/mL",
    "pg/ml": "pg/mL",
    "%": "%",
    "fl": "fL",
    "10^3/ul": "10^3/uL",
    "k/ul": "10^3/uL",
    "cells/ul": "cells/uL",
    "million/ul": "million/uL",
    "ml/min": "mL/min",
    "ml/min/1.73m2": "mL/min/1.73m2",
}

# Only strictly verified, parameter-specific unit conversions.
SAFE_CONVERSIONS: dict[tuple[str, str, str], float] = {
    ("Fasting Glucose", "mmol/L", "mg/dL"): 18.0182,
    ("Fasting Glucose", "mg/dL", "mmol/L"): 1.0 / 18.0182,
    ("Postprandial Glucose", "mmol/L", "mg/dL"): 18.0182,
    ("Postprandial Glucose", "mg/dL", "mmol/L"): 1.0 / 18.0182,
    ("Random Glucose", "mmol/L", "mg/dL"): 18.0182,
    ("Total Cholesterol", "mmol/L", "mg/dL"): 38.67,
    ("HDL Cholesterol", "mmol/L", "mg/dL"): 38.67,
    ("LDL Cholesterol", "mmol/L", "mg/dL"): 38.67,
    ("Triglycerides", "mmol/L", "mg/dL"): 88.57,
}


def normalize_parameter_name(raw_name: str) -> str:
    cleaned = re.sub(r"\s+", " ", raw_name.strip(" :-.\t")).lower()
    if cleaned in PARAMETER_ALIASES:
        return PARAMETER_ALIASES[cleaned]
    return raw_name.strip(" :-.\t")


def normalize_unit(raw_unit: str | None) -> str | None:
    if not raw_unit:
        return None
    cleaned = raw_unit.strip().replace("μ", "u").replace("µ", "u")
    lower = cleaned.lower()
    return UNIT_ALIASES.get(lower, cleaned)


def parse_numeric_value(raw_value: str | None) -> float | None:
    if raw_value is None:
        return None
    cleaned = raw_value.strip().replace(",", "")
    match = re.search(r"[-+]?\d+(?:\.\d+)?", cleaned)
    if not match:
        return None
    try:
        return float(match.group(0))
    except ValueError:
        return None


def parse_reference_range(raw_range: str | None) -> tuple[float | None, float | None]:
    """Parse common lab reference range formats such as '13.0 - 17.0', '< 200', '> 40'."""
    if not raw_range:
        return None, None
    text = raw_range.strip().replace("–", "-").replace("—", "-").replace(" to ", "-")

    between = re.search(r"(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)", text)
    if between:
        low, high = float(between.group(1)), float(between.group(2))
        if low <= high:
            return low, high
        return None, None

    upper = re.search(r"(?:<=|<|up\s*to)\s*(\d+(?:\.\d+)?)", text, flags=re.IGNORECASE)
    if upper:
        return 0.0, float(upper.group(1))

    lower = re.search(r"(?:>=|>)\s*(\d+(?:\.\d+)?)", text, flags=re.IGNORECASE)
    if lower:
        return float(lower.group(1)), None

    return None, None


def convert_compatible_unit(
    parameter_name: str,
    value: float | None,
    from_unit: str | None,
    to_unit: str | None,
) -> float | None:
    """Convert only when parameter+unit equivalence is explicitly defined; otherwise return None."""
    if value is None or not from_unit or not to_unit:
        return None
    f_norm = normalize_unit(from_unit)
    t_norm = normalize_unit(to_unit)
    if f_norm == t_norm:
        return value
    factor = SAFE_CONVERSIONS.get((parameter_name, f_norm or "", t_norm or ""))
    if factor is None:
        return None
    return round(value * factor, 3)
