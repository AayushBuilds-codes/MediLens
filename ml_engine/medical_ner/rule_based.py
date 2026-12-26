"""Rule-based baseline extractor for laboratory reports (regex + medical dictionaries)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from ml_engine.validation.normalizer import (
    PARAMETER_ALIASES,
    normalize_parameter_name,
    normalize_unit,
    parse_numeric_value,
    parse_reference_range,
)
from ml_engine.validation.validator import validate_against_reference_range


UNIT_PATTERN = (
    r"(?:g/dL|gm/dL|mg/dL|mmol/L|umol/L|U/L|IU/L|uIU/mL|mIU/L|ng/dL|ng/mL|pg/mL|"
    r"10\^3/uL|K/uL|cells/uL|million/uL|mL/min/1\.73m2|mL/min|fL|%)"
)
RANGE_PATTERN = (
    r"(?:\d+(?:\.\d+)?\s*[-–—]\s*\d+(?:\.\d+)?|(?:<=|<|>=|>)\s*\d+(?:\.\d+)?)"
)
LINE_REGEX = re.compile(
    rf"^(?P<name>[A-Za-z][A-Za-z0-9\-\(\)\s/]+?)\s+"
    rf"(?P<value>[-+]?\d+(?:\.\d+)?)\s*"
    rf"(?P<unit>{UNIT_PATTERN})?\s*"
    rf"(?P<range>{RANGE_PATTERN})?\s*$",
    flags=re.IGNORECASE,
)
DATE_REGEX = re.compile(r"\b(\d{4}-\d{2}-\d{2}|\d{2}[/-]\d{2}[/-]\d{4})\b")


@dataclass
class ExtractedEntity:
    raw_test_name: str
    raw_value: str | None
    raw_unit: str | None
    raw_reference_range: str | None
    normalized_name: str
    numeric_value: float | None
    normalized_unit: str | None
    ref_low: float | None
    ref_high: float | None
    validation_status: str
    extraction_method: str
    extraction_confidence: float
    verification_status: str
    source_page: int
    source_text: str
    source_bbox: list[float] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "raw_test_name": self.raw_test_name,
            "raw_value": self.raw_value,
            "raw_unit": self.raw_unit,
            "raw_reference_range": self.raw_reference_range,
            "normalized_name": self.normalized_name,
            "numeric_value": self.numeric_value,
            "normalized_unit": self.normalized_unit,
            "ref_low": self.ref_low,
            "ref_high": self.ref_high,
            "validation_status": self.validation_status,
            "extraction_method": self.extraction_method,
            "extraction_confidence": self.extraction_confidence,
            "verification_status": self.verification_status,
            "source_page": self.source_page,
            "source_text": self.source_text,
            "source_bbox": self.source_bbox,
        }


@dataclass
class ExtractionOutput:
    entities: list[ExtractedEntity] = field(default_factory=list)
    report_date: date | None = None
    lab_name: str | None = None


def extract_report_date(text: str) -> date | None:
    match = DATE_REGEX.search(text)
    if not match:
        return None
    raw = match.group(1)
    try:
        if "-" in raw and len(raw.split("-")[0]) == 4:
            return date.fromisoformat(raw)
        parts = re.split(r"[/-]", raw)
        if len(parts) == 3 and len(parts[2]) == 4:
            day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
            return date(year, month, day)
    except ValueError:
        return None
    return None


def extract_lab_name(text: str) -> str | None:
    for line in text.splitlines()[:5]:
        cleaned = line.strip()
        if any(k in cleaned.lower() for k in ("lab", "diagnostic", "pathology", "hospital", "clinic")):
            return cleaned[:255]
    return None


def extract_from_text_rule_based(
    text: str,
    page_number: int = 1,
    blocks: list[dict[str, Any]] | None = None,
) -> ExtractionOutput:
    """Extract structured laboratory parameters from OCR text using regex & dictionary rules."""
    entities: list[ExtractedEntity] = []
    block_lookup: dict[str, list[float]] = {}
    if blocks:
        for b in blocks:
            b_text = (b.get("text") or "").strip().lower()
            if b_text and b.get("bbox"):
                block_lookup[b_text] = b["bbox"]

    skip_headers = {"test name", "parameter", "result", "date", "report date", "complete blood count", "lipid profile"}

    for raw_line in text.splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip()
        if not line or len(line) < 4:
            continue
        if line.lower().startswith(("date:", "report date:", "patient", "lab:", "name:")):
            continue

        match = LINE_REGEX.match(line)
        if not match:
            continue

        raw_name = match.group("name").strip(" :-.")
        if raw_name.lower() in skip_headers or len(raw_name) < 2:
            continue
        # Avoid false positives on date/header lines with no unit and unknown name
        is_known = raw_name.lower() in PARAMETER_ALIASES
        raw_unit = match.group("unit")
        raw_range = match.group("range")
        if not is_known and not raw_unit and not raw_range:
            continue

        raw_value = match.group("value")
        norm_name = normalize_parameter_name(raw_name)
        num_val = parse_numeric_value(raw_value)
        norm_unit = normalize_unit(raw_unit)
        ref_low, ref_high = parse_reference_range(raw_range)

        # Honest heuristic confidence score (NOT medical certainty)
        confidence = 0.55
        if is_known:
            confidence += 0.2
        if norm_unit:
            confidence += 0.1
        if ref_low is not None or ref_high is not None:
            confidence += 0.1
        confidence = round(min(confidence, 0.95), 2)

        val_status = validate_against_reference_range(
            numeric_value=num_val,
            ref_low=ref_low,
            ref_high=ref_high,
            extraction_confidence=confidence,
        )
        ver_status = "unverified" if confidence >= 0.7 else "requires_review"

        bbox = block_lookup.get(line.lower())
        entities.append(
            ExtractedEntity(
                raw_test_name=raw_name,
                raw_value=raw_value,
                raw_unit=raw_unit,
                raw_reference_range=raw_range,
                normalized_name=norm_name,
                numeric_value=num_val,
                normalized_unit=norm_unit,
                ref_low=ref_low,
                ref_high=ref_high,
                validation_status=val_status,
                extraction_method="rule_based",
                extraction_confidence=confidence,
                verification_status=ver_status,
                source_page=page_number,
                source_text=line,
                source_bbox=bbox,
            )
        )

    return ExtractionOutput(
        entities=entities,
        report_date=extract_report_date(text),
        lab_name=extract_lab_name(text),
    )
