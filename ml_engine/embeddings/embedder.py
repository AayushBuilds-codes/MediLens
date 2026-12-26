"""Document chunking and embedding generation for pgvector RAG.

Priority:
1. `NeuML/pubmedbert-base-embeddings` via `sentence-transformers` (if installed & loadable).
2. Deterministic L2-normalized character/word hashing projection (`lexical_hash_v1`, dim=128)
   so real pgvector cosine-similarity indexing & retrieval work locally without downloading
   multi-hundred-MB model weights.

In both cases, `embedding_model` and `embedding_dim` are recorded dynamically from the
actual vector output — never hardcoded in the database schema.
"""

from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass
from typing import Any


PREFERRED_EMBEDDING_MODEL = "NeuML/pubmedbert-base-embeddings"
FALLBACK_MODEL_ID = "lexical_hash_v1"
FALLBACK_DIM = 128


@dataclass
class ChunkItem:
    page_number: int
    chunk_index: int
    content: str
    metadata: dict[str, Any]


def chunk_document_pages(
    pages: list[tuple[int, str]],
    max_chars: int = 500,
    overlap_chars: int = 80,
) -> list[ChunkItem]:
    """Split page OCR text into searchable overlapping chunks preserving page numbers."""
    chunks: list[ChunkItem] = []
    chunk_idx = 0
    for page_num, text in pages:
        cleaned = re.sub(r"[ \t]+", " ", text).strip()
        if not cleaned:
            continue
        start = 0
        while start < len(cleaned):
            end = min(len(cleaned), start + max_chars)
            snippet = cleaned[start:end].strip()
            if snippet:
                chunks.append(
                    ChunkItem(
                        page_number=page_num,
                        chunk_index=chunk_idx,
                        content=snippet,
                        metadata={"char_start": start, "char_end": end},
                    )
                )
                chunk_idx += 1
            if end == len(cleaned):
                break
            start = max(start + 1, end - overlap_chars)
    return chunks


class EmbeddingEngine:
    """Lazy-loading embedding engine with dynamic dimension reporting."""

    def __init__(self, preferred_model: str = PREFERRED_EMBEDDING_MODEL) -> None:
        self.preferred_model = preferred_model
        self._st_model: Any = None
        self._checked_st = False

    def _load_sentence_transformer(self) -> Any:
        if self._checked_st:
            return self._st_model
        self._checked_st = True
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore

            self._st_model = SentenceTransformer(self.preferred_model)
        except Exception:
            self._st_model = None
        return self._st_model

    @staticmethod
    def _hash_embed(text: str, dim: int = FALLBACK_DIM) -> list[float]:
        """Deterministic signed feature-hashing vector over words & character 3-grams."""
        vec = [0.0] * dim
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        features: list[str] = list(tokens)
        for tok in tokens:
            if len(tok) >= 4:
                for i in range(len(tok) - 2):
                    features.append(f"c3:{tok[i:i+3]}")
        for feat in features:
            h = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
            idx = int.from_bytes(h[:4], "little") % dim
            sign = 1.0 if (h[4] & 1) == 0 else -1.0
            vec[idx] += sign
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [round(v / norm, 6) for v in vec]

    def embed_texts(self, texts: list[str]) -> tuple[list[list[float]], str, int]:
        """Return `(vectors, model_name_used, actual_dimension)`."""
        if not texts:
            return [], FALLBACK_MODEL_ID, 0
        st = self._load_sentence_transformer()
        if st is not None:
            raw = st.encode(texts, normalize_embeddings=True)
            vecs = [[float(x) for x in row] for row in raw]
            return vecs, self.preferred_model, len(vecs[0])
        vecs = [self._hash_embed(t, FALLBACK_DIM) for t in texts]
        return vecs, FALLBACK_MODEL_ID, len(vecs[0])
