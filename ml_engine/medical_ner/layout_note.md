# LayoutLMv3 Evaluation Note

- **Model Reference:** `microsoft/layoutlmv3-base`
- **Status:** Architectural evaluation only — **not enabled as the active extractor** in this runtime.
- **Why:** LayoutLMv3 requires synchronized inputs of (1) OCR tokens, (2) normalized 2D bounding boxes (`[0, 1000]`), (3) page images, and (4) BIO/key-value training annotations matching target laboratory-report layouts.
- **Honesty Guardrail:** BioBERT alone operates on text sequences and does **not** understand 2D document layout. In Week 1–2, MediLens preserves exact bounding boxes in `ocr_results.blocks_json` and `medical_parameters.source_bbox` so a future fine-tuned LayoutLMv3 checkpoint can be plugged in once annotated multi-layout clinical lab data and GPU compute are available.
