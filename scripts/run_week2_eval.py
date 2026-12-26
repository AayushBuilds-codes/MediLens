"""Run real Week 2 evaluation on the annotated synthetic dataset (zero fabricated metrics)."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ml_engine.evaluation.metrics import (  # noqa: E402
    character_error_rate,
    compute_extraction_metrics,
    word_error_rate,
)
from ml_engine.medical_ner.biobert_ner import BioBERTExtractor  # noqa: E402
from ml_engine.medical_ner.rule_based import extract_from_text_rule_based  # noqa: E402
from ml_engine.training.dataset import (  # noqa: E402
    grouped_split,
    load_synthetic_dataset,
    validate_annotations,
)


def main() -> int:
    dataset_path = ROOT_DIR / "data" / "sample" / "synthetic_lab_reports.json"
    samples = load_synthetic_dataset(dataset_path)
    stats = validate_annotations(samples)
    splits = grouped_split(samples, train_ratio=0.6, val_ratio=0.2, seed=42)

    # Evaluate rule-based baseline on full dataset and strictly held-out test split
    def eval_split(split_samples):
        gold_docs = [s.entities for s in split_samples]
        pred_docs = [[e.to_dict() for e in extract_from_text_rule_based(s.text).entities] for s in split_samples]
        return compute_extraction_metrics(gold_docs, pred_docs)

    full_metrics = eval_split(samples)
    test_metrics = eval_split(splits["test"])

    # Synthetic OCR noise sanity check (measures real edit-distance CER/WER)
    sample_ref = samples[0].text
    sample_noisy = sample_ref.replace("13.8", "13,8").replace("Hemoglobin", "Hemoglobn")
    ocr_check = {
        "note": "Illustrative synthetic OCR perturbation sanity check (not clinical OCR benchmark).",
        "clean_cer": character_error_rate(sample_ref, sample_ref),
        "perturbed_cer": character_error_rate(sample_ref, sample_noisy),
        "perturbed_wer": word_error_rate(sample_ref, sample_noisy),
    }

    # Check BioBERT availability honestly
    biobert_status = BioBERTExtractor().status()

    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "path": str(dataset_path.relative_to(ROOT_DIR)),
            "type": "100% synthetic laboratory reports (no real patient data)",
            "validation": stats,
            "split_sizes": {k: len(v) for k, v in splits.items()},
        },
        "rule_based_baseline": {
            "full_dataset_metrics": full_metrics,
            "held_out_test_metrics": test_metrics,
        },
        "biobert_status": {
            "model_id": biobert_status.model_id,
            "available_in_runtime": biobert_status.available,
            "fine_tuned_for_lab_ner": biobert_status.fine_tuned_for_lab_ner,
            "note": biobert_status.note,
        },
        "ocr_metrics_check": ocr_check,
    }

    out_dir = ROOT_DIR / "experiments"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "week2_eval_results.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(json.dumps(report, indent=2))
    print(f"\nSaved real evaluation results to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
