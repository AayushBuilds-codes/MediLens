"""BioBERT token-classification integration wrapper (dmis-lab/biobert-base-cased-v1.2).

Important honesty note:
- `dmis-lab/biobert-base-cased-v1.2` is a pretrained biomedical encoder, NOT a fine-tuned
  laboratory-report key-value extraction model out of the box.
- When `torch` + `transformers` are installed and weights are available locally/remotely,
  this module loads BioBERT for biomedical token encoding / NER inference.
- When unavailable in the runtime, it reports `available=False` transparently so the
  backend falls back cleanly to the evaluated rule-based baseline without fabricating ML results.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


BIOBERT_MODEL_ID = "dmis-lab/biobert-base-cased-v1.2"


@dataclass
class BioBERTStatus:
    model_id: str
    available: bool
    fine_tuned_for_lab_ner: bool = False
    note: str = ""


class BioBERTExtractor:
    """Lazy-loading wrapper around Hugging Face BioBERT."""

    def __init__(self, model_id: str = BIOBERT_MODEL_ID) -> None:
        self.model_id = model_id
        self._tokenizer: Any = None
        self._model: Any = None
        self._load_error: str | None = None

    def _try_load(self) -> bool:
        if self._tokenizer is not None and self._model is not None:
            return True
        if self._load_error is not None:
            return False
        try:
            from transformers import AutoModelForTokenClassification, AutoTokenizer  # type: ignore

            self._tokenizer = AutoTokenizer.from_pretrained(self.model_id)
            self._model = AutoModelForTokenClassification.from_pretrained(self.model_id)
            return True
        except Exception as exc:
            self._load_error = f"{type(exc).__name__}: {exc}"
            return False

    def status(self) -> BioBERTStatus:
        ok = self._try_load()
        return BioBERTStatus(
            model_id=self.model_id,
            available=ok,
            fine_tuned_for_lab_ner=False,
            note=(
                "Pretrained BioBERT loaded (not fine-tuned on clinical lab tables)."
                if ok
                else f"BioBERT runtime unavailable ({self._load_error}). Using rule-based baseline."
            ),
        )

    def extract_tokens(self, text: str) -> list[dict[str, Any]]:
        """Return token-level predictions if BioBERT is available, else empty list."""
        if not self._try_load():
            return []
        import torch  # type: ignore

        inputs = self._tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            outputs = self._model(**inputs)
        probs = torch.softmax(outputs.logits, dim=-1)[0]
        pred_ids = torch.argmax(probs, dim=-1).tolist()
        tokens = self._tokenizer.convert_ids_to_tokens(inputs["input_ids"][0])

        results: list[dict[str, Any]] = []
        for idx, (tok, label_id) in enumerate(zip(tokens, pred_ids)):
            if tok in ("[CLS]", "[SEP]", "[PAD]"):
                continue
            results.append(
                {
                    "token": tok,
                    "label_id": int(label_id),
                    "confidence": round(float(probs[idx][label_id].item()), 4),
                }
            )
        return results
