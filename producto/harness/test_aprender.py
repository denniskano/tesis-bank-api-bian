import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nucleo.aprender import aplicar, train


def row(decision, s, e):
    return {"decision": decision, "features": {"s_minilm": s, "e_pair": e, "s_lexical": s}}


def test_train_requires_both_classes():
    rows = [row("aceptar", 0.8, 0.4) for _ in range(4)]
    try:
        train(rows)
    except ValueError as exc:
        assert "both classes" in str(exc)
    else:
        raise AssertionError("debía rechazar una sola clase")


def test_train_separates_accept_and_reject():
    rows = [
        row("aceptar", 0.9, 0.6),
        row("aceptar", 0.8, 0.5),
        row("rechazar", 0.2, 0.1),
        row("rechazar", 0.1, 0.05),
    ]
    model = train(rows)
    assert model["n"] == 4
    result = {
        "files": [
            {
                "operations": [
                    {"sugerencia": {"s_minilm": 0.9, "e_pair": 0.6, "s_lexical": 0.9}},
                    {"sugerencia": None},
                ]
            }
        ]
    }
    aplicar(result, model)
    high = result["files"][0]["operations"][0]["sugerencia"]["probabilidad_aprendida"]
    assert high > 0.5
    assert "does not replace" in result["ranker"]["nota"]


if __name__ == "__main__":
    test_train_requires_both_classes()
    test_train_separates_accept_and_reject()
    print("ok")
