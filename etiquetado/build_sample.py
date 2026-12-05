#!/usr/bin/env python3
"""Build the M1 sheet so a specialist can label it.

La hoja del especialista no lleva scores. La field_name del equipo queda en otro file.
Requiere openpyxl. No etiqueta, no calcula F1 ni kappa.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

TESIS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TESIS / "src"))

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from alignment.matching import annotate_schemas, is_candidate, greedy_pairs, sd_heads, last_segment_token
from alignment.parser import process_file
from alignment.protocol import current, round_value

CORPUS = TESIS / "corpus"
BIAN = CORPUS / "bian" / "release14.0.0" / "semantic-apis" / "oas3 " / "yamls"
SALIDA = TESIS / "labeled"

CR_POR_VERBO = {
    "GET": "Retrieve",
    "HEAD": "Retrieve",
    "POST": "Initiate",
    "PUT": "Update",
    "PATCH": "Update",
    "DELETE": "Control",
}

# Operations that cover the pairs protocol 2 assigned, the gate that closed,
# and resources left without a pair. Not a draw from the 70 operations.
CUENTAS_UK = [
    ("POST", "/account-access-consents"),
    ("GET", "/accounts"),
    ("GET", "/accounts/{AccountId}"),
    ("GET", "/accounts/{AccountId}/balances"),
    ("GET", "/accounts/{AccountId}/transactions"),
    ("GET", "/accounts/{AccountId}/beneficiaries"),
    ("GET", "/accounts/{AccountId}/direct-debits"),
    ("GET", "/accounts/{AccountId}/scheduled-payments"),
    ("GET", "/accounts/{AccountId}/product"),
    ("GET", "/accounts/{AccountId}/statements"),
]
PAGOS_UK = [
    ("POST", "/domestic-payment-consents"),
    ("POST", "/domestic-payments"),
    ("GET", "/domestic-payments/{DomesticPaymentId}"),
    ("POST", "/domestic-standing-orders"),
    ("GET", "/domestic-standing-orders/{DomesticStandingOrderId}"),
    ("POST", "/domestic-scheduled-payments"),
    ("POST", "/international-payments"),
    ("POST", "/file-payments"),
]
DOMINIOS_CUENTAS = ["VirtualAccount.yaml", "SavingsAccount.yaml", "CurrentAccount.yaml"]
DOMINIOS_PAGOS = ["StandingOrder.yaml", "PaymentOrderInitiation.yaml", "PaymentRail.yaml"]
OTROS = [
    ("Berlin Group XS2A", "berlin-group-xs2a/core/psd2-api_v1.3.16-2025-11-27.openapi.yaml"),
    ("STET", "francia-stet/stetpsd2api-1.6.3.2.final-oas3.json"),
    ("Chequia COBS", "chequia-cobs/COBS_RuleBook_AISP_PISP_V09.0.0.0.yaml"),
    ("Australia CDR", "australia-cdr/cds_banking.json"),
]

NAVY = "1B365D"
GOLD = "C48A12"
BANDA = "F4F7FB"
VEREDICTO_FILL = "FFF6E0"
THIN = Border(
    left=Side(style="thin", color="D5DCE3"),
    right=Side(style="thin", color="D5DCE3"),
    top=Side(style="thin", color="D5DCE3"),
    bottom=Side(style="thin", color="D5DCE3"),
)


def clean_text(text: str, n: int = 420) -> str:
    t = re.sub(r"<[^>]+>", " ", text or "")
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0] + "…"


def operation_text(op: dict) -> str:
    resumen = clean_text(op.get("summary") or "", 220)
    details = clean_text(op.get("description") or "", 420)
    if details and details != resumen:
        return details
    return resumen


def find_operation(ops: list[dict], method: str, path: str) -> dict:
    for op in ops:
        if op["method"] == method and op["path"] == path:
            return op
    raise SystemExit(f"Not found: {method} {path}")


def por_id(ops: list[dict], operation_id: str) -> dict | None:
    for op in ops:
        if op["operation_id"] == operation_id:
            return op
    return None


def choose_account(ops: list[dict]) -> dict | None:
    candidatos = []
    for op in ops:
        if op["method"] != "GET":
            continue
        if last_segment_token(op["path"]) != "account":
            continue
        if "consent" in op["path"].lower():
            continue
        candidatos.append(op)
    candidatos.sort(key=lambda op: (op["path"].count("/"), op["path"]))
    return candidatos[0] if candidatos else None


def choose_payment(ops: list[dict]) -> dict | None:
    candidatos = []
    for op in ops:
        if op["method"] != "POST":
            continue
        path = op["path"].lower()
        if "consent" in path or "authoris" in path:
            continue
        if "payment" not in path and "pago" not in path:
            continue
        candidatos.append(op)
    candidatos.sort(key=lambda op: (op["path"].count("/"), len(op["path"]), op["path"]))
    return candidatos[0] if candidatos else None


def load(cache: dict, path: Path) -> dict:
    key = str(path.resolve())
    if key not in cache:
        cache[key] = process_file(path, "sample", "")
    return cache[key]


def rows_for(cache: dict, standard: str, relative_path: str, operations: list[tuple[str, str] | dict], domains: list[str], prefix: str) -> list[dict]:
    contract = load(cache, CORPUS / relative_path)
    annotate_schemas(contract["operations"], contract.get("bags") or {})
    output = []
    for index, item in enumerate(operations, start=1):
        if isinstance(item, dict):
            contract = find_operation(contract["operations"], item["method"], item["path"])
        else:
            contract = find_operation(contract["operations"], item[0], item[1])
        group = f"{prefix}{index:02d}"
        for domain in domains:
            bian = load(cache, BIAN / domain)
            annotate_schemas(bian["operations"], bian.get("bags") or {})
            heads = sd_heads(bian["operations"])
            asignado = None
            for row in greedy_pairs(contract["operations"], bian["operations"]):
                if not row["bian"]:
                    continue
                if row["contract"]["method"] == contract["method"] and row["contract"]["path"] == contract["path"]:
                    asignado = row["bian"]
                    break
            seen: list[dict] = []
            if asignado is not None:
                seen.append(asignado)
            cr = por_id(bian["operations"], CR_POR_VERBO[contract["method"]])
            if cr is not None and all(cr["operation_id"] != op["operation_id"] for op in seen):
                seen.append(cr)
            for bian_op in seen:
                ok, metrics = is_candidate(contract, bian_op, heads)
                instrumento = asignado is not None and asignado["operation_id"] == bian_op["operation_id"]
                output.append(
                    {
                        "group": group,
                        "standard": standard,
                        "file": relative_path,
                        "method": contract["method"],
                        "path": contract["path"],
                        "operation_id": contract.get("operation_id", ""),
                        "texto_banco": operation_text(contract),
                        "domain": domain,
                        "bian_operation_id": bian_op.get("operation_id", ""),
                        "bian_method": bian_op["method"],
                        "bian_path": bian_op["path"],
                        "resource": bian_op.get("tag") or "",
                        "texto_bian": operation_text(bian_op),
                        "instrumento_asigno": instrumento,
                        "paso_puerta": bool(ok and metrics["e_pair"] > 0),
                        "e_pair": round_value(metrics["e_pair"]),
                        "reason": "par_del_instrumento" if instrumento else "recurso_del_dominio",
                    }
                )
    return output


def other_block(cache: dict) -> list[dict]:
    rows = []
    for i, (standard, relative_path) in enumerate(OTROS, start=1):
        contract = load(cache, CORPUS / relative_path)
        cuenta = choose_account(contract["operations"])
        pago = choose_payment(contract["operations"])
        if cuenta is not None:
            rows.extend(
                rows_for(
                    cache,
                    standard,
                    relative_path,
                    [cuenta],
                    ["SavingsAccount.yaml"],
                    f"O{i}C",
                )
            )
        if pago is not None:
            rows.extend(
                rows_for(
                    cache,
                    standard,
                    relative_path,
                    [pago],
                    ["PaymentOrderInitiation.yaml"],
                    f"O{i}P",
                )
            )
    return rows


def bank_cell(row: dict) -> str:
    return (
        f"{row['method']} {row['path']}\n"
        f"{row['operation_id']}\n"
        f"{row['texto_banco']}"
    )


def bian_cell(row: dict) -> str:
    return (
        f"{row['domain'].removesuffix('.yaml')} · {row['bian_operation_id']}\n"
        f"{row['bian_method']} {row['bian_path']}\n"
        f"{row['resource']}\n"
        f"{row['texto_bian']}"
    )


def write_excel(rows: list[dict], destination: Path) -> None:
    wb = Workbook()
    guide = wb.active
    guide.title = "How to label"
    pairs = wb.create_sheet("Pares")
    values = wb.create_sheet("Valores")
    values.sheet_state = "hidden"

    values["A1"] = "veredicto"
    for i, value in enumerate(("coincide", "no coincide", "no puedo decirlo"), start=2):
        values.cell(i, 1, value)
    values["B1"] = "confianza"
    for i, value in enumerate(("alta", "media", "baja"), start=2):
        values.cell(i, 2, value)

    title = Font(name="Calibri", size=16, bold=True, color=NAVY)
    body = Font(name="Calibri", size=12, color="1F2933")
    guide.sheet_view.showGridLines = False
    guide.page_setup.orientation = "landscape"
    guide.page_setup.fitToPage = True
    guide.page_setup.fitToWidth = 1
    guide.page_setup.fitToHeight = 1
    guide.page_setup.paperSize = guide.PAPERSIZE_A4
    guide.oddHeader.left.text = "M1 sample · alignment with BIAN"
    guide.oddFooter.left.text = "Un especialista. No mire el file de la otra persona."
    lines = [
        (title, "M1 sample for labeling"),
        (body, ""),
        (body, "Nombre del especialista:"),
        (body, "Fecha:"),
        (body, ""),
        (body, f"{len(rows)} rows. About an hour and a half in one sitting."),
        (body, "Work on the Pairs sheet from top to bottom. Do not change the id or the operation text."),
        (body, ""),
        (body, "What you are deciding"),
        (body, "Each row places one bank operation next to one BIAN operation. Mark whether both are about the same business resource."),
        (body, "The HTTP verb does not decide. GET and Retrieve can be the same resource. Initiate on both sides can still be a different resource."),
        (body, "Consent to view or pay is not the account and not the payment. A balance query is not, by itself, the account."),
        (body, ""),
        (body, "Veredicto, en la lista de la celda"),
        (body, "coincide: both operations manage the same resource."),
        (body, "no coincide: they are different resources, even if they share a word or the same verb."),
        (body, "no puedo decirlo: the text is not enough. Use it rarely. An empty row does not count."),
        (body, ""),
        (body, "Confidence: alta, media or baja. If time is short, leave it blank."),
        (body, "Other BIAN operation: fill it only when no row in the same group matches and you know which one is missing. Otherwise leave it empty."),
        (body, "Comment: one sentence, only when the case is doubtful."),
        (body, ""),
        (body, "Rows with the same group are the same bank operation, seen against different BIAN operations. You may mark more than one as coincide, or none."),
        (body, "If there is a second person, that person works on a blank copy of this file. Do not discuss the rows until both have finished."),
        (body, ""),
        (body, "Ejemplos de criterion, no son rows de esta hoja"),
        (body, "Coincide: querying an account and the BIAN operation that retrieves that same account."),
        (body, "No coincide: asking permission to view accounts is not opening the account."),
        (body, "No coincide: starting a transfer is not managing the rail the bank settles on."),
    ]
    guide.column_dimensions["A"].width = 118
    for i, (source, text) in enumerate(lines, start=1):
        celda = guide.cell(i, 1, text)
        celda.font = source
        celda.alignment = Alignment(wrap_text=True, vertical="center")
    guide.row_dimensions[1].height = 28
    guide.row_dimensions[9].height = 22
    guide.freeze_panes = "A2"
    guide.sheet_properties.pageSetUpPr.fitToPage = True
    guide.print_title_rows = "1:1"
    guide.page_setup.horizontalCentered = True
    guide.sheet_view.view = "normal"
    # Wide margin so the sheet can be read on screen and printed.
    guide.page_margins.left = 0.6
    guide.page_margins.right = 0.6
    guide.page_margins.top = 0.7
    guide.page_margins.bottom = 0.6

    encabezados = [
        "id",
        "group",
        "standard",
        "bank operation",
        "BIAN operation",
        "veredicto",
        "confianza",
        "other BIAN operation",
        "comentario",
    ]
    header_font = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill("solid", fgColor=NAVY)
    veredicto_header = PatternFill("solid", fgColor=GOLD)
    texto_font = Font(name="Calibri", size=11, color="1F2933")
    id_font = Font(name="Calibri", size=11, color="5E6A75")
    wrap = Alignment(wrap_text=True, vertical="top")
    for col, name in enumerate(encabezados, start=1):
        celda = pairs.cell(1, col, name)
        celda.font = header_font
        celda.fill = veredicto_header if name == "veredicto" else header_fill
        celda.alignment = Alignment(wrap_text=True, vertical="center")
    pairs.row_dimensions[1].height = 22
    pairs.auto_filter.ref = f"A1:I{len(rows) + 1}"
    pairs.freeze_panes = "A2"
    pairs.auto_filter.ref = f"A1:I{len(rows) + 1}"
    pairs.page_setup.orientation = "landscape"
    pairs.page_setup.fitToPage = True
    pairs.page_setup.fitToWidth = 1
    pairs.page_setup.fitToHeight = 0
    pairs.page_setup.paperSize = pairs.PAPERSIZE_A4
    pairs.page_setup.horizontalCentered = True
    pairs.sheet_properties.pageSetUpPr.fitToPage = True
    pairs.print_title_rows = "1:1"
    pairs.page_margins.left = 0.4
    pairs.page_margins.right = 0.4
    pairs.page_margins.top = 0.6
    pairs.page_margins.bottom = 0.5
    pairs.oddHeader.left.text = "M1 · do not change the operation text"
    pairs.oddFooter.right.text = "Page &P of &N"
    pairs.sheet_view.zoomScale = 110
    anchos = [12, 10, 22, 62, 62, 20, 14, 28, 28]
    for i, ancho in enumerate(anchos, start=1):
        pairs.column_dimensions[get_column_letter(i)].width = ancho

    banda = PatternFill("solid", fgColor=BANDA)
    blanco = PatternFill("solid", fgColor="FFFFFF")
    marca = PatternFill("solid", fgColor=VEREDICTO_FILL)
    grupo_anterior = None
    usar_banda = False
    for n, row in enumerate(rows, start=2):
        if row["group"] != grupo_anterior:
            usar_banda = not usar_banda
            grupo_anterior = row["group"]
        fondo = banda if usar_banda else blanco
        valores_fila = [
            row["row_id"],
            row["group"],
            row["standard"],
            bank_cell(row),
            bian_cell(row),
            "",
            "",
            "",
            "",
        ]
        for col, value in enumerate(valores_fila, start=1):
            celda = pairs.cell(n, col, value)
            celda.font = id_font if col <= 2 else texto_font
            celda.alignment = wrap
            celda.border = THIN
            celda.fill = marca if col == 6 else fondo
        pairs.row_dimensions[n].height = 78

    veredicto = DataValidation(
        type="list",
        formula1="='Valores'!$A$2:$A$4",
        allow_blank=False,
        showDropDown=False,
        showErrorMessage=True,
        errorTitle="Veredicto",
        error="Elija coincide, no coincide o no puedo decirlo.",
        promptTitle="Veredicto",
        prompt="Is it the same business resource?",
        showInputMessage=True,
    )
    confianza = DataValidation(
        type="list",
        formula1="='Valores'!$B$2:$B$4",
        allow_blank=True,
        showDropDown=False,
        showErrorMessage=True,
        errorTitle="Confianza",
        error="Choose alta, media or baja, or leave it blank.",
    )
    ultima = len(rows) + 1
    veredicto.add(f"F2:F{ultima}")
    confianza.add(f"G2:G{ultima}")
    pairs.add_data_validation(veredicto)
    pairs.add_data_validation(confianza)
    pairs.auto_filter.ref = f"A1:I{ultima}"
    pairs.sheet_view.zoomScale = 110
    # The printed header repeats. The specialist can filter one standard and continue.
    pairs.oddHeader.center.text = "Same group = same bank operation"
    pairs.page_setup.scale = 70
    pairs.sheet_properties.pageSetUpPr.fitToPage = True

    guide.sheet_view.zoomScale = 120
    wb.properties.title = "Muestra M1 de labeled"
    wb.properties.creator = "Grupo 10"
    wb.active = guide
    destination.parent.mkdir(parents=True, exist_ok=True)
    wb.save(destination)


def main() -> None:
    current()
    cache: dict = {}
    rows = []
    rows.extend(
        rows_for(
            cache,
            "Reino Unido · cuentas",
            "reino-unido/account-info-openapi.yaml",
            CUENTAS_UK,
            DOMINIOS_CUENTAS,
            "C",
        )
    )
    rows.extend(
        rows_for(
            cache,
            "Reino Unido · pagos",
            "reino-unido/payment-initiation-openapi.yaml",
            PAGOS_UK,
            DOMINIOS_PAGOS,
            "P",
        )
    )
    rows.extend(other_block(cache))
    for i, row in enumerate(rows, start=1):
        row["row_id"] = f"M1-{i:03d}"
    seen = set()
    for row in rows:
        llave = (row["group"], row["method"], row["path"])
        if llave in seen:
            continue
        seen.add(llave)
        print(f"{row['group']} {row['standard']}: {row['method']} {row['path']}")

    field_name = {
        "sample": "M1",
        "protocol": current().version,
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "do_not_send_to_specialist": True,
        "labeled": False,
        "F1": None,
        "kappa": None,
        "rule": (
            "United Kingdom accounts: 10 operations against VirtualAccount, SavingsAccount and CurrentAccount. "
            "United Kingdom payments: 8 operations against StandingOrder, PaymentOrderInitiation and PaymentRail. "
            "Each domain includes the pair the protocol assigned, when one exists, and the CR operation of the same verb "
            "(GET Retrieve, POST Initiate, PUT Update, DELETE Control) when that operation is different. "
            "XS2A, STET, the Czech standard and Australia contribute one accounts query against SavingsAccount "
            "and, when the file has one, a payment initiation against PaymentOrderInitiation. "
            "openFinance stays out. The specialist sheet does not sample scores."
        ),
        "rows": [
            {
                "row_id": row["row_id"],
                "group": row["group"],
                "standard": row["standard"],
                "file": row["file"],
                "method": row["method"],
                "path": row["path"],
                "operation_id": row["operation_id"],
                "domain": row["domain"],
                "bian_operation_id": row["bian_operation_id"],
                "instrumento_asigno": row["instrumento_asigno"],
                "paso_puerta": row["paso_puerta"],
                "e_pair": row["e_pair"],
                "reason": row["reason"],
            }
            for row in rows
        ],
    }
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "field_name-equipo.json").write_text(
        json.dumps(field_name, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    write_excel(rows, SALIDA / "sample-especialista.xlsx")
    print(f"rows {len(rows)} grupos {len({f['group'] for f in rows})}")
    print("escrito", SALIDA / "sample-especialista.xlsx")


if __name__ == "__main__":
    main()
