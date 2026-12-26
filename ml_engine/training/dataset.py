"""Leakage-free dataset preprocessing and patient-grouped splitting."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class LabReportSample:
    document_id: str
    patient_group_id: str
    category: str
    lab_name: str | None
    report_date: str | None
    text: str
    entities: list[dict[str, str]]


def load_synthetic_dataset(path: Path) -> list[LabReportSample]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    samples: list[LabReportSample] = []
    for item in raw:
        assert "document_id" in item and "patient_group_id" in item and "text" in item
        samples.append(
            LabReportSample(
                document_id=item["document_id"],
                patient_group_id=item["patient_group_id"],
                category=item.get("category", "Other"),
                lab_name=item.get("lab_name"),
                report_date=item.get("report_date"),
                text=item["text"],
                entities=item.get("entities", []),
            )
        )
    return samples


def grouped_split(
    samples: list[LabReportSample],
    train_ratio: float = 0.6,
    val_ratio: float = 0.2,
    seed: int = 42,
) -> dict[str, list[LabReportSample]]:
    """Split strictly by `patient_group_id` to prevent patient or document leakage."""
    groups: dict[str, list[LabReportSample]] = {}
    for s in samples:
        groups.setdefault(s.patient_group_id, []).append(s)

    group_ids = sorted(groups.keys())
    rng = random.Random(seed)
    rng.shuffle(group_ids)

    n = len(group_ids)
    n_train = max(1, int(round(n * train_ratio)))
    n_val = max(1, int(round(n * val_ratio)))

    train_ids = set(group_ids[:n_train])
    val_ids = set(group_ids[n_train : n_train + n_val])
    test_ids = set(group_ids[n_train + n_val :])

    if not test_ids and len(group_ids) >= 3:
        moved = val_ids.pop()
        test_ids.add(moved)

    splits: dict[str, list[LabReportSample]] = {"train": [], "val": [], "test": []}
    for gid, grp_samples in groups.items():
        if gid in train_ids:
            splits["train"].extend(grp_samples)
        elif gid in val_ids:
            splits["val"].extend(grp_samples)
        else:
            splits["test"].extend(grp_samples)

    # Assert zero leakage
    train_g = {s.patient_group_id for s in splits["train"]}
    val_g = {s.patient_group_id for s in splits["val"]}
    test_g = {s.patient_group_id for s in splits["test"]}
    assert train_g.isdisjoint(val_g) and train_g.isdisjoint(test_g) and val_g.isdisjoint(test_g)
    return splits


def validate_annotations(samples: list[LabReportSample]) -> dict[str, Any]:
    total_entities = 0
    missing_fields = 0
    for s in samples:
        for e in s.entities:
            total_entities += 1
            if not e.get("test_name") or not e.get("value"):
                missing_fields += 1
    return {
        "document_count": len(samples),
        "unique_patient_groups": len({s.patient_group_id for s in samples}),
        "total_entities": total_entities,
        "entities_missing_required_fields": missing_fields,
    }
