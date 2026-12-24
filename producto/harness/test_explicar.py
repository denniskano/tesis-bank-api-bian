import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nucleo.explicar import explicar_archivo


def test_paired_operation_keeps_official_scores_and_adds_evidence():
    contract = {
        "file": "contract.yaml",
        "operations": [
            {
                "file": "contract.yaml",
                "method": "GET",
                "path": "/accounts",
                "operation_id": "listAccounts",
                "operation_id_normalized": "list account",
                "summary": "List accounts",
            }
        ],
        "bags": {},
        "corpus": [
            {
                "file": "contract.yaml",
                "element_id": "listAccounts",
                "element_type": "operation",
                "normalized_text": "list accounts",
            }
        ],
    }
    bian = {
        "file": "bian/VirtualAccount.yaml",
        "operations": [
            {
                "file": "bian/VirtualAccount.yaml",
                "method": "GET",
                "path": "/VirtualAccount/{virtualaccountid}/Retrieve",
                "operation_id": "Retrieve",
                "operation_id_normalized": "retrieve",
                "tag": "CR - VirtualAccountFacility",
            }
        ],
        "bags": {},
        "corpus": [
            {
                "file": "bian/VirtualAccount.yaml",
                "element_id": "Retrieve",
                "element_type": "operation",
                "normalized_text": "retrieve details about virtual account",
            }
        ],
    }
    reported = {
        "bian": "VirtualAccount.yaml",
        "pairs": [
            {
                "method": "GET",
                "path": "/accounts",
                "bian_method": "GET",
                "bian_path": "/VirtualAccount/{virtualaccountid}/Retrieve",
                "bian_operation_id": "Retrieve",
                "e_pair": 0.55,
                "s_lexical": 0.1,
                "s_minilm": 0.4507,
            }
        ],
    }
    operations = [
        {
            "method": "GET",
            "path": "/accounts",
            "operation_id": "listAccounts",
            "estado": "alineada",
            "sugerencia": {"bian_operation_id": "Retrieve", "e_pair": 0.55, "s_minilm": 0.4507, "s_lexical": 0.1},
            "razon": "",
        }
    ]
    from alignment.protocol import load

    load()
    explicar_archivo(
        contract,
        reported,
        {"contract.yaml": contract, "bian/VirtualAccount.yaml": bian},
        [{"file": "bian/VirtualAccount.yaml"}],
        operations,
    )
    evidence = operations[0]["explicacion"]
    assert evidence["outcome"] == "paired"
    assert evidence["semantics"]["computed"] is True
    assert evidence["semantics"]["s_minilm"] == 0.4507
    assert evidence["semantics"]["contract_text"] == "list accounts"
    assert evidence["structure"]["e_pair"] == 0.55
    assert len(evidence["structure"]["components"]) == 6
    assert evidence["structure"]["gate"]["last_token"] == "account"
    assert evidence["structure"]["gate"]["same_verb"] is True
    assert evidence["structure"]["gate"]["head_pass"] is True
    assert "head" in evidence["structure"]["opened_by"]
    path = next(item for item in evidence["structure"]["components"] if item["key"] == "path")
    assert path["floor_applied"] is True
    assert path["raw_value"] < path["value"]
    assert evidence["semantics"]["contract_source"] == "summary, normalized"
    assert operations[0]["sugerencia"]["s_minilm"] == 0.4507


def test_missing_domain_explains_every_operation():
    operations = [
        {
            "method": "POST",
            "path": "/payments",
            "operation_id": "initiatePayment",
            "estado": "no_alineada",
            "sugerencia": None,
            "razon": "",
        }
    ]
    explicar_archivo({"file": "contract.yaml", "operations": []}, None, {}, [], operations)
    assert operations[0]["explicacion"]["outcome"] == "no_domain"
    assert operations[0]["explicacion"]["semantics"]["computed"] is False
    assert "no evidence" in operations[0]["razon"]


if __name__ == "__main__":
    test_paired_operation_keeps_official_scores_and_adds_evidence()
    test_missing_domain_explains_every_operation()
    print("ok")
