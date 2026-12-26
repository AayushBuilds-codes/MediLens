"""OpenCV preprocessing pipeline for scanned and photographed medical reports."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import cv2
import numpy as np


@dataclass
class PreprocessResult:
    image: np.ndarray
    metadata: dict[str, Any] = field(default_factory=dict)


def estimate_skew_angle(gray: np.ndarray) -> float:
    """Estimate document skew angle in degrees using minAreaRect on foreground text pixels."""
    inverted = cv2.bitwise_not(gray)
    _, thresh = cv2.threshold(inverted, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    coords = np.column_stack(np.where(thresh > 0))
    if coords.shape[0] < 50:
        return 0.0
    angle = cv2.minAreaRect(coords)[-1]
    if angle < -45:
        angle = -(90 + angle)
    elif angle > 45:
        angle = 90 - angle
    else:
        angle = -angle
    # Ignore tiny jitter and extreme angles (avoid flipping clean documents)
    if abs(angle) < 0.3 or abs(angle) > 25.0:
        return 0.0
    return float(round(angle, 2))


def rotate_image(image: np.ndarray, angle_deg: float) -> np.ndarray:
    """Rotate image around its center without cropping corners."""
    if abs(angle_deg) < 0.1:
        return image
    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    matrix = cv2.getRotationMatrix2D(center, angle_deg, 1.0)
    return cv2.warpAffine(
        image,
        matrix,
        (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )


def preprocess_document_image(image_bgr: np.ndarray, binarize: bool = False) -> PreprocessResult:
    """Apply grayscale, denoising, CLAHE contrast enhancement, and deskewing."""
    orig_h, orig_w = image_bgr.shape[:2]

    if len(image_bgr.shape) == 3:
        gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    else:
        gray = image_bgr.copy()

    # Mild non-local means denoising preserves sharp medical digits & decimal points
    denoised = cv2.fastNlMeansDenoising(gray, h=7, templateWindowSize=7, searchWindowSize=21)

    # Local contrast enhancement (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)

    # Deskew correction
    skew_angle = estimate_skew_angle(enhanced)
    corrected = rotate_image(enhanced, skew_angle)

    if binarize:
        final = cv2.adaptiveThreshold(
            corrected,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            11,
        )
    else:
        final = corrected

    # Basic quality proxy metrics (laplacian variance measures sharpness)
    sharpness = float(round(cv2.Laplacian(corrected, cv2.CV_64F).var(), 2))
    mean_brightness = float(round(float(np.mean(corrected)), 2))

    return PreprocessResult(
        image=final,
        metadata={
            "original_width": int(orig_w),
            "original_height": int(orig_h),
            "skew_angle_corrected_deg": skew_angle,
            "denoised": True,
            "clahe_enhanced": True,
            "binarized": binarize,
            "sharpness_score": sharpness,
            "mean_brightness": mean_brightness,
        },
    )


def decode_image_bytes(image_bytes: bytes) -> np.ndarray:
    """Decode raw image bytes (JPG/PNG) into an OpenCV BGR array."""
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Unable to decode image bytes with OpenCV.")
    return img
