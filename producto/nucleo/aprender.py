"""Train a small ranker from expert corrections. Does not replace protocol 2."""
from __future__ import annotations

import math

import numpy as np

FEATURES = ("s_minilm", "e_pair", "s_lexical")


def vector(features: dict) -> list[float]:
    return [float(features.get(name) or 0.0) for name in FEATURES]


def train(rows: list[dict], steps: int = 400, rate: float = 0.3) -> dict:
    usable = [row for row in rows if row["decision"] in {"aceptar", "rechazar"} and row.get("features")]
    labels = [1.0 if row["decision"] == "aceptar" else 0.0 for row in usable]
    if len(usable) < 4 or len(set(labels)) < 2:
        raise ValueError("Training needs at least four corrections and both classes: accept and reject.")
    x = np.array([vector(row["features"]) for row in usable], dtype=float)
    y = np.array(labels, dtype=float)
    weights = np.zeros(x.shape[1], dtype=float)
    bias = 0.0
    for _ in range(steps):
        logits = x @ weights + bias
        pred = 1.0 / (1.0 + np.exp(-np.clip(logits, -30, 30)))
        error = pred - y
        weights -= rate * (x.T @ error) / len(y)
        bias -= rate * float(error.mean())
    return {
        "features": list(FEATURES),
        "weights": [round(float(v), 6) for v in weights],
        "bias": round(float(bias), 6),
        "n": len(usable),
        "aceptar": int(sum(labels)),
        "rechazar": int(len(labels) - sum(labels)),
    }


def probability(features: dict, model: dict) -> float:
    weights = model["weights"]
    z = float(model["bias"]) + sum(w * v for w, v in zip(weights, vector(features)))
    z = max(-30.0, min(30.0, z))
    return 1.0 / (1.0 + math.exp(-z))


def aplicar(result: dict, model: dict | None) -> dict:
    if not model or not model.get("weights"):
        return result
    for file in result.get("files") or []:
        for op in file.get("operations") or []:
            suggestion = op.get("sugerencia")
            if not suggestion:
                continue
            suggestion["probabilidad_aprendida"] = round(probability(suggestion, model), 4)
    result["ranker"] = {
        "n": model.get("n"),
        "nota": "The learned probability does not replace the protocol 2 AlignmentScore.",
    }
    return result
