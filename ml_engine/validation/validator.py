"""Medical parameter validation engine using ONLY the original laboratory's reference range."""

from __future__ import annotations


VALID_STATUSES = (
    "Within Reference Range",
    "Below Reference Range",
    "Above Reference Range",
    "Unable to Determine",
    "Requires Manual Verification",
)


def validate_against_reference_range(
    numeric_value: float | None,
    ref_low: float | None,
    ref_high: float | None,
    extraction_confidence: float | None = None,
    min_confidence_threshold: float = 0.65,
) -> str:
    """Classify a numeric result strictly against its report-printed reference range.

    This is NOT a medical diagnosis.
    """
    if numeric_value is None:
        return "Requires Manual Verification"

    if extraction_confidence is not None and extraction_confidence < min_confidence_threshold:
        return "Requires Manual Verification"

    if ref_low is None and ref_high is None:
        return "Unable to Determine"

    if ref_low is not None and numeric_value < ref_low:
        return "Below Reference Range"

    if ref_high is not None and numeric_value > ref_high:
        return "Above Reference Range"

    return "Within Reference Range"
