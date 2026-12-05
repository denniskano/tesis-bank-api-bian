"""S v1. MiniLM scores pairs the gate has already closed. It does not open new pairs."""
from __future__ import annotations

from alignment.protocol import current

_MODEL = None
_VECTORS: dict[str, object] = {}


def load_model():
    global _MODEL
    if _MODEL is None:
        from sentence_transformers import SentenceTransformer

        _MODEL = SentenceTransformer(current().v1_model)
    return _MODEL


def vectors(texts: list[str]):
    missing = []
    for text in texts:
        if text not in _VECTORS and text not in missing:
            missing.append(text)
    if missing:
        encoded = load_model().encode(
            missing,
            normalize_embeddings=current().normalize_embeddings,
            show_progress_bar=False,
        )
        for text, vector in zip(missing, encoded):
            _VECTORS[text] = vector
    return [_VECTORS[text] for text in texts]


def cosines(texts_a: list[str], texts_b: list[str]) -> list[float]:
    if not texts_a:
        return []
    left = vectors(texts_a)
    right = vectors(texts_b)
    return [float(left[i] @ right[i]) for i in range(len(texts_a))]
