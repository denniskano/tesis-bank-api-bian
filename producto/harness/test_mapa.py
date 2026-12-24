import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nucleo.evaluar import mapa_de_operaciones


def test_unpaired_operation_is_marked():
    parsed = {
        "operations": [
            {"method": "GET", "path": "/accounts", "operation_id": "listAccounts", "summary": "List"},
            {"method": "POST", "path": "/payments", "operation_id": "pay", "summary": "Pay"},
        ]
    }
    reported = {
        "pairs": [
            {
                "method": "GET",
                "path": "/accounts",
                "bian_operation_id": "Retrieve",
                "bian_method": "GET",
                "bian_path": "/accounts",
                "e_pair": 0.4,
                "s_lexical": 0.2,
                "s_minilm": 0.5,
            }
        ]
    }
    rows = mapa_de_operaciones(parsed, reported)
    assert rows[0]["estado"] == "alineada"
    assert rows[0]["sugerencia"]["bian_operation_id"] == "Retrieve"
    assert rows[1]["estado"] == "no_alineada"
    assert rows[1]["sugerencia"] is None


if __name__ == "__main__":
    test_unpaired_operation_is_marked()
    print("ok")
