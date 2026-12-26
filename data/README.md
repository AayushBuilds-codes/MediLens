# MediLens Data Directory

## Important Rules
- **NO real patient records or identifiable PHI** are stored in this repository.
- All sample files in `data/sample/` are **100% synthetic** laboratory reports created strictly for pipeline testing and reproducible evaluation.

## Research Notes on External Datasets
- **BC5CDR:** Biomedical entity recognition corpus (chemicals and diseases from PubMed abstracts). Useful for biomedical NER pre-training/sanity checks, **not** a clinical laboratory-report key-value extraction dataset.
- **SROIE / CORD:** Receipt/document OCR benchmarks. Useful for preliminary OCR layout experiments, **not** representative of medical laboratory-report OCR accuracy.
- **PhysioNet (e.g., MIMIC):** Requires credentialed access, ethics/DUA compliance, and appropriate de-identification verification before use. Not bundled here.

## Synthetic Dataset (`data/sample/synthetic_lab_reports.json`)
Contains 12 synthetic laboratory reports spanning:
- CBC (Complete Blood Count)
- Lipid Profile
- Liver Function Test (LFT)
- Kidney Function Test (KFT)
- Thyroid Profile
- Blood Glucose / HbA1c
- Vitamin Profile
- Urine Test

Each report has a unique `document_id`, synthetic `patient_group_id` (to guarantee zero patient/document leakage across train/val/test splits), raw OCR-like text, and ground-truth structured parameter annotations (`test_name`, `value`, `unit`, `reference_range`).
