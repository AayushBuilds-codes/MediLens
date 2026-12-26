"""Evaluation metrics for entity extraction and OCR quality (no fabricated scores)."""

from __future__ import annotations

from typing import Any


def _edit_distance(seq_a: list[str], seq_b: list[str]) -> int:
    m, n = len(seq_a), len(seq_b)
    dp = list(range(n + 1))
    for i in range(1, m + 1):
        prev = dp[0]
        dp[0] = i
        for j in range(1, n + 1):
            temp = dp[j]
            cost = 0 if seq_a[i - 1] == seq_b[j - 1] else 1
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
            prev = temp
    return dp[n]


def character_error_rate(reference: str, hypothesis: str) -> float:
    ref_chars = list(reference)
    if not ref_chars:
        return 0.0 if not hypothesis else 1.0
    return round(_edit_distance(ref_chars, list(hypothesis)) / len(ref_chars), 4)


def word_error_rate(reference: str, hypothesis: str) -> float:
    ref_words = reference.split()
    if not ref_words:
        return 0.0 if not hypothesis.split() else 1.0
    return round(_edit_distance(ref_words, hypothesis.split()) / len(ref_words), 4)


def _entity_key(e: dict[str, Any]) -> tuple[str, str]:
    name = str(e.get("normalized_name") or e.get("test_name") or "").strip().lower()
    val = str(e.get("raw_value") or e.get("value") or "").strip().lower()
    return (name, val)


def _full_tuple(e: dict[str, Any]) -> tuple[str, str, str, str]:
    name = str(e.get("normalized_name") or e.get("test_name") or "").strip().lower()
    val = str(e.get("raw_value") or e.get("value") or "").strip().lower()
    unit = str(e.get("normalized_unit") or e.get("unit") or "").strip().lower()
    ref = str(e.get("raw_reference_range") or e.get("reference_range") or "").strip().lower().replace(" ", "")
    return (name, val, unit, ref)


def compute_extraction_metrics(
    gold_docs: list[list[dict[str, Any]]],
    pred_docs: list[list[dict[str, Any]]],
) -> dict[str, float]:
    tp = 0
    fp = 0
    fn = 0
    exact_matches = 0
    total_gold = 0

    for gold_list, pred_list in zip(gold_docs, pred_docs):
        gold_keys = {_entity_key(g) for g in gold_list}
        pred_keys = {_entity_key(p) for p in pred_list}
        tp += len(gold_keys & pred_keys)
        fp += len(pred_keys - gold_keys)
        fn += len(gold_keys - pred_keys)

        gold_full = {_full_tuple(g) for g in gold_list}
        pred_full = {_full_tuple(p) for p in pred_list}
        exact_matches += len(gold_full & pred_full)
        total_gold += len(gold_full)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    exact_acc = exact_matches / total_gold if total_gold > 0 else 0.0

    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "exact_match_accuracy": round(exact_acc, 4),
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "total_gold_entities": total_gold,
    }
