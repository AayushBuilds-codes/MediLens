"""Intelligent OCR pipeline for MediLens.

Engine priority:
1. PaddleOCR (if installed in the runtime environment) on OpenCV-preprocessed images.
2. PyMuPDF embedded text extraction for digital PDFs (preserves exact line bounding boxes).
3. Transparent `ocr_engine_unavailable` status for raster images when PaddleOCR is not installed
   (never fabricates or hallucinates OCR text).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pymupdf as fitz

from ml_engine.preprocessing.image_ops import decode_image_bytes, preprocess_document_image


@dataclass
class OCRBlock:
    text: str
    bbox: list[float]  # [x1, y1, x2, y2]
    confidence: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "text": self.text,
            "bbox": self.bbox,
            "confidence": self.confidence,
        }


@dataclass
class PageOCRResult:
    page_number: int
    raw_text: str
    blocks: list[OCRBlock] = field(default_factory=list)
    preprocessing_metadata: dict[str, Any] = field(default_factory=dict)
    engine_used: str = "none"
    ocr_confidence: float | None = None
    status: str = "completed"


def _load_paddle_ocr():
    """Lazily import PaddleOCR so the backend runs cleanly even where Paddle isn't installed."""
    try:
        from paddleocr import PaddleOCR  # type: ignore

        return PaddleOCR(use_angle_cls=True, lang="en", show_log=False)
    except Exception:
        return None


def _run_paddle_on_image(paddle_ocr: Any, image: np.ndarray) -> tuple[str, list[OCRBlock], float | None]:
    # PaddleOCR expects a 3-channel image
    if len(image.shape) == 2:
        img_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    else:
        img_rgb = image

    result = paddle_ocr.ocr(img_rgb, cls=True)
    blocks: list[OCRBlock] = []
    lines: list[str] = []
    confidences: list[float] = []

    if result and result[0]:
        for line in result[0]:
            points, (text, conf) = line
            xs = [p[0] for p in points]
            ys = [p[1] for p in points]
            bbox = [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)]
            conf_f = round(float(conf), 4)
            blocks.append(OCRBlock(text=text, bbox=bbox, confidence=conf_f))
            lines.append(text)
            confidences.append(conf_f)

    avg_conf = round(sum(confidences) / len(confidences), 4) if confidences else None
    return "\n".join(lines), blocks, avg_conf


def _extract_embedded_pdf_page(page: fitz.Page) -> tuple[str, list[OCRBlock]]:
    text_dict = page.get_text("dict")
    blocks: list[OCRBlock] = []
    lines: list[str] = []

    for block in text_dict.get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            spans = line.get("spans", [])
            line_text = "".join(span.get("text", "") for span in spans).strip()
            if not line_text:
                continue
            bbox = [round(float(c), 1) for c in line.get("bbox", [0, 0, 0, 0])]
            # Embedded PDF text is exact vector text, not probabilistic OCR
            blocks.append(OCRBlock(text=line_text, bbox=bbox, confidence=1.0))
            lines.append(line_text)

    return "\n".join(lines), blocks


def process_document(file_path: Path, mime_type: str) -> list[PageOCRResult]:
    """Run preprocessing + OCR extraction on a PDF, JPG, or PNG document."""
    paddle_ocr = _load_paddle_ocr()
    results: list[PageOCRResult] = []

    if mime_type == "application/pdf":
        doc = fitz.open(str(file_path))
        try:
            for idx, page in enumerate(doc):
                page_number = idx + 1
                embedded_text, embedded_blocks = _extract_embedded_pdf_page(page)

                # Render page to image for OpenCV preprocessing metadata (and PaddleOCR if scanned)
                pix = page.get_pixmap(dpi=150)
                img_bytes = pix.tobytes("png")
                img_bgr = decode_image_bytes(img_bytes)
                prep = preprocess_document_image(img_bgr, binarize=False)

                if embedded_text.strip():
                    results.append(
                        PageOCRResult(
                            page_number=page_number,
                            raw_text=embedded_text,
                            blocks=embedded_blocks,
                            preprocessing_metadata=prep.metadata,
                            engine_used="pymupdf_embedded_text",
                            ocr_confidence=1.0,
                            status="completed",
                        )
                    )
                elif paddle_ocr is not None:
                    raw_text, blocks, avg_conf = _run_paddle_on_image(paddle_ocr, prep.image)
                    results.append(
                        PageOCRResult(
                            page_number=page_number,
                            raw_text=raw_text,
                            blocks=blocks,
                            preprocessing_metadata=prep.metadata,
                            engine_used="paddleocr",
                            ocr_confidence=avg_conf,
                            status="completed",
                        )
                    )
                else:
                    results.append(
                        PageOCRResult(
                            page_number=page_number,
                            raw_text="",
                            blocks=[],
                            preprocessing_metadata=prep.metadata,
                            engine_used="unavailable",
                            ocr_confidence=None,
                            status="ocr_engine_unavailable",
                        )
                    )
        finally:
            doc.close()
        return results

    # Image document (JPG / PNG)
    img_bytes = file_path.read_bytes()
    img_bgr = decode_image_bytes(img_bytes)
    prep = preprocess_document_image(img_bgr, binarize=False)

    if paddle_ocr is not None:
        raw_text, blocks, avg_conf = _run_paddle_on_image(paddle_ocr, prep.image)
        results.append(
            PageOCRResult(
                page_number=1,
                raw_text=raw_text,
                blocks=blocks,
                preprocessing_metadata=prep.metadata,
                engine_used="paddleocr",
                ocr_confidence=avg_conf,
                status="completed",
            )
        )
    else:
        results.append(
            PageOCRResult(
                page_number=1,
                raw_text="",
                blocks=[],
                preprocessing_metadata=prep.metadata,
                engine_used="unavailable",
                ocr_confidence=None,
                status="ocr_engine_unavailable",
            )
        )
    return results
