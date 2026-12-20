#!/usr/bin/env python3
"""Download the thesis corpus from sources/apis-bancarias-publicas.md.

Pins the version recorded on 21 November 2026. Does not download FDX, the
CBI Globe portal, PDFs, or Australia energy and telecommunications.
Does not compute a score.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TESIS = Path(__file__).resolve().parents[2]
ROOT = TESIS / "corpus"
PILOTO_OFB = TESIS.parent / "piloto-bank-api-bian" / "data" / "contract"
FECHA = "2026-12-02"
UA = {"User-Agent": "grupo10-tesis-corpus"}


def gh_raw(repo: str, ref: str, path: str) -> str:
    return f"https://raw.githubusercontent.com/{repo}/{ref}/{urllib.parse.quote(path, safe='/')}"


def gl_raw(project: str, path: str) -> str:
    return (
        f"https://gitlab.com/{project}/-/raw/main/"
        f"{urllib.parse.quote(path, safe='/')}"
    )


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as fh:
        return fh.read()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def detected_license(data: bytes) -> str:
    text = data[:12000].decode("utf-8", "replace")
    if text.lstrip().startswith("{"):
        try:
            info = json.loads(data.decode("utf-8")).get("info") or {}
            lic = info.get("license") or {}
            name = lic.get("name") or ""
            url = lic.get("url") or ""
            return " ".join(x for x in (name, url) if x)
        except json.JSONDecodeError:
            return ""
    for line in text.splitlines():
        if line.strip().lower().startswith("license:"):
            return line.split(":", 1)[1].strip()
        if "name:" in line and "licen" in text[max(0, text.find(line) - 80): text.find(line)].lower():
            return line.split(":", 1)[1].strip().strip("'\"")
    return ""


FUENTES: list[dict] = [
    {
        "id": "open-finance-brasil",
        "name": "Open Finance Brasil",
        "rol": "sample-piloto",
        "version": "38 YAML files already stored from the earlier checkout",
        "pin": "copia de piloto-bank-api-bian/data/contract",
        "url": "https://github.com/OpenBanking-Brasil/openapi",
        "license_note": "License of the Open Finance Brasil repository. This copy was not downloaded again.",
        "copia_ofb": True,
        "files": [],
    },
    {
        "id": "reino-unido",
        "name": "Open Banking Read/Write, Open Banking Limited",
        "rol": "standard",
        "version": "4.0.1",
        "pin": "tag v4.0.1. No se usa master ni v4.0.1-Update-1.",
        "url": "https://github.com/OpenBankingUK/read-write-api-specs",
        "license_note": "open-licence de Open Banking Limited.",
        "files": [
            ("account-info-openapi.yaml", gh_raw("OpenBankingUK/read-write-api-specs", "v4.0.1", "dist/openapi/account-info-openapi.yaml")),
            ("payment-initiation-openapi.yaml", gh_raw("OpenBankingUK/read-write-api-specs", "v4.0.1", "dist/openapi/payment-initiation-openapi.yaml")),
            ("confirmation-funds-openapi.yaml", gh_raw("OpenBankingUK/read-write-api-specs", "v4.0.1", "dist/openapi/confirmation-funds-openapi.yaml")),
            ("vrp-openapi.yaml", gh_raw("OpenBankingUK/read-write-api-specs", "v4.0.1", "dist/openapi/vrp-openapi.yaml")),
            ("events-openapi.yaml", gh_raw("OpenBankingUK/read-write-api-specs", "v4.0.1", "dist/openapi/events-openapi.yaml")),
            ("event-notifications-openapi.yaml", gh_raw("OpenBankingUK/read-write-api-specs", "v4.0.1", "dist/openapi/event-notifications-openapi.yaml")),
        ],
    },
    {
        "id": "berlin-group-xs2a",
        "name": "Berlin Group NextGenPSD2 XS2A",
        "rol": "standard",
        "version": "1.3.16 (27 nov 2025)",
        "pin": "psd2-api_v1.3.16-2025-11-27. The recent alias and the historical file are not copied.",
        "url": "https://gitlab.com/the-berlin-group/nextgenpsd2",
        "license_note": "The OpenAPI file is CC BY 4.0. The guide PDFs are CC BY-ND and are not downloaded.",
        "files": [
            ("core/psd2-api_v1.3.16-2025-11-27.openapi.yaml", gl_raw("the-berlin-group/nextgenpsd2", "Core PSD2 Compliancy/psd2-api_v1.3.16-2025-11-27.openapi.yaml")),
            ("extendida/psd2-api-ais-single-cards_v1.3.0_2021-06-30.openapi.yaml", gl_raw("the-berlin-group/nextgenpsd2", "Extended Value-added Service/psd2-api-ais-single-cards_v1.3.0_2021-06-30.openapi.yaml")),
            ("extendida/psd2-api-confirmation-of-funds-consent_v2.0_2019-06-07.openapi.yaml", gl_raw("the-berlin-group/nextgenpsd2", "Extended Value-added Service/psd2-api-confirmation-of-funds-consent_v2.0_2019-06-07.openapi.yaml")),
            ("extendida/psd2-api-securitiesAIS_v1.0.0_2024-10-31.openapi.yaml", gl_raw("the-berlin-group/nextgenpsd2", "Extended Value-added Service/psd2-api-securitiesAIS_v1.0.0_2024-10-31.openapi.yaml")),
            ("extendida/psd2-api-trusted_beneficiaries_v1.0.0_2020-05-19v1.openapi.yaml", gl_raw("the-berlin-group/nextgenpsd2", "Extended Value-added Service/psd2-api-trusted_beneficiaries_v1.0.0_2020-05-19v1.openapi.yaml")),
        ],
    },
    {
        "id": "berlin-group-openfinance",
        "name": "Berlin Group openFinance",
        "rol": "standard",
        "version": "AIS, payments and funds confirmation 2.4.1 (2026-07-13). Otherwise, the newest dated file of each service.",
        "pin": "one YAML per service, on the highest version line. No history.",
        "url": "https://gitlab.com/the-berlin-group/openfinance",
        "license_note": "In November the AIS file said CC BY 4.0. In the December GitLab those YAML files sit under licenceRestricted folders. They download because the raw URL answers without an account. Do not redistribute them until the file license is confirmed.",
        "files": [
            (rel, gl_raw("the-berlin-group/openfinance", path))
            for rel, path in [
                ("diccionario/BG_oFA_dataDictionary_v2.4.0_20260713.openapi.yaml", "V2 Architecture/licenceFree/Data Dictionary/tagged/v2.4/BG_oFA_dataDictionary_v2.4.0_20260713.openapi.yaml"),
                ("core/BG_oFA_AIS_v2.4.1_20260713.openapi.yaml", "V2 Core-PSD2 Compliance/licenceRestricted/Account Information Service/tagged/v2.4/BG_oFA_AIS_v2.4.1_20260713.openapi.yaml"),
                ("core/BG_oFA_PIS_v2.4.1_20260713.openapi.yaml", "V2 Core-PSD2 Compliance/licenceRestricted/Payment Initiation Service/tagged/v2.4/BG_oFA_PIS_v2.4.1_20260713.openapi.yaml"),
                ("core/BG_oFA_PIIS_v2.4.1_20260713.openapi.yaml", "V2 Core-PSD2 Compliance/licenceRestricted/Confirmation of Funds Service/tagged/v2.4/BG_oFA_PIIS_v2.4.1_20260713.openapi.yaml"),
                ("core/BG_oFA_Consent_v2.1_20260713.openapi.yaml", "V2 Architecture/licenceRestricted/Consent API/tagged/v2.1/BG_oFA_Consent_v2.1_20260713.openapi.yaml"),
                ("core/BG_oFA_BASK_v2.4_20260713.openapi.yaml", "V2 Architecture/licenceRestricted/Signing Basket/tagged/v2.4/BG_oFA_BASK_v2.4_20260713.openapi.yaml"),
                ("core/BG_oFA_PUSH_v2.4_20260713.openapi.yaml", "V2 Architecture/licenceRestricted/Resource Status Notification/tagged/v2.4/BG_oFA_PUSH_v2.4_20260713.openapi.yaml"),
                ("extendida/BG_oFA_XAIS_v2.2_20260713.openapi.yaml", "V2 Extended Services/licenceRestricted/Extended Account Information Services/tagged/v2.2/BG_oFA_XAIS_v2.2_20260713.openapi.yaml"),
                ("extendida/BG_oFA_XPIS_v2.2_20260713.openapi.yaml", "V2 Extended Services/licenceRestricted/Extended Payment Initiation Services/tagged/v2.2/BG_oFA_XPIS_v2.2_20260713.openapi.yaml"),
                ("extendida/BG_oFA_Mandates_v2.0_20260713.openapi.yaml", "V2 Extended Services/licenceRestricted/Mandate Services/tagged/v2.0/BG_oFA_Mandates_v2.0_20260713.openapi.yaml"),
                ("extendida/BG_oFA_PushAIS_Notification_v2.3_20260713.openapi.yaml", "V2 Extended Services/licenceRestricted/Push Account Information Services - Notification/tagged/v2.3/BG_oFA_PushAIS_Notification_v2.3_20260713.openapi.yaml"),
                ("extendida/BG_oFA_PushAIS_Subscription_v2.3_20260713.openapi.yaml", "V2 Extended Services/licenceRestricted/Push Account Information Services - Subscription/tagged/v2.3/BG_oFA_PushAIS_Subscription_v2.3_20260713.openapi.yaml"),
                ("extendida/BG_oFA_RTP_v2.2_20260522.openapi.yaml", "V2 Extended Services/licenceRestricted/Request to Pay/tagged/v2.2/BG_oFA_RTP_v2.2_20260522.openapi.yaml"),
                ("extendida/BG_oFA_VOP_v1.1_20260713.openapi.yaml", "V2 Extended Services/licenceRestricted/Verification of Party (VOP)/tagged/v1.1/BG_oFA_VOP_v1.1_20260713.openapi.yaml"),
                ("extendida/BG_oFA_Admin_v1.1_20260713.openapi.yaml", "V2 Extended Services/licenceRestricted/Admin Services/tagged/v1.1/BG_oFA_Admin_v1.1_20260713.openapi.yaml"),
                ("extendida/BG_oFA_Discovery_v1.2_20260713.openapi.yaml", "V2 Extended Services/licenceRestricted/Discovery Services/tagged/v1.2/BG_oFA_Discovery_v1.2_20260713.openapi.yaml"),
                ("extendida/BG_oFA_Document_v1.0_20260713.openapi.yaml", "V2 Extended Services/licenceRestricted/Document Services/tagged/v1.0/BG_oFA_Document_v1.0_20260713.openapi.yaml"),
                ("extendida/BG_oFA_DigitalCheques_v1.0.0_20261201.openapi.yaml", "V2 Extended Services/licenceRestricted/Digital Cheques/tagged/v1.0/BG_oFA_DigitalCheques_v1.0.0_20261201.openapi.yaml"),
            ]
        ],
    },
    {
        "id": "francia-stet",
        "name": "STET PSD2 API",
        "rol": "standard",
        "version": "1.6.3.2",
        "pin": "OAS3 JSON and the Swagger 2 file of the same version. No earlier releases.",
        "url": "https://www.stet.eu/en/psd2/",
        "license_note": "CC BY 3.0 Francia, declarada dentro del JSON.",
        "files": [
            ("stetpsd2api-1.6.3.2.final-oas3.json", "https://www.stet.eu/assets/files/site/PSD2/stetpsd2api-1.6.3.2.final-oas3.json"),
            ("StetPsd2Api_1.6.3.2.final_OAS2.yaml", "https://www.stet.eu/assets/files/site/PSD2/StetPsd2Api_1.6.3.2.final_OAS2.yaml"),
        ],
    },
    {
        "id": "polonia-polishapi",
        "name": "PolishAPI",
        "rol": "standard",
        "version": "3.0, with the 3.0.1 change file",
        "pin": "The 3.0 YAML is the contract. Zmiany 3.0.1 is the diff, not a second standard.",
        "url": "https://polishapi.org/en/documentation/",
        "license_note": "CC BY 3.0 Polonia.",
        "files": [
            ("PolishAPI-ver3_0.yaml", "https://docs.polishapi.org/ver3.0/PolishAPI-ver3_0.yaml"),
            ("PolishAPI-CallBack-ver3_0.yaml", "https://docs.polishapi.org/ver3.0/PolishAPI-CallBack-ver3_0.yaml"),
            ("Zmiany_PolishAPI-ver3_0_1.yaml", "https://docs.polishapi.org/files/ver3.0.1/Zmiany_PolishAPI-ver3_0_1.yaml"),
        ],
    },
    {
        "id": "chequia-cobs",
        "name": "Czech Open Banking Standard",
        "rol": "standard",
        "version": "9.0.0",
        "pin": "swagger/COBS_RuleBook_AISP_PISP_V09.0.0.0.yaml en master. El repositorio no tiene tags.",
        "url": "https://github.com/Czech-BA/COBS",
        "license_note": "The repository does not declare a license.",
        "files": [
            ("COBS_RuleBook_AISP_PISP_V09.0.0.0.yaml", gh_raw("Czech-BA/COBS", "master", "swagger/COBS_RuleBook_AISP_PISP_V09.0.0.0.yaml")),
        ],
    },
    {
        "id": "australia-cdr",
        "name": "Consumer Data Right, banca",
        "rol": "standard",
        "version": "1.36.0",
        "pin": "tag v1.36.0, only cds_banking.json. The tag does not publish the YAML. Energy, telecommunications, admin and registry stay out.",
        "url": "https://github.com/ConsumerDataStandardsAustralia/standards",
        "license_note": "MIT.",
        "files": [
            ("cds_banking.json", gh_raw("ConsumerDataStandardsAustralia/standards", "v1.36.0", "swagger-gen/api/cds_banking.json")),
        ],
    },
    {
        "id": "nueva-zelanda",
        "name": "Payments NZ API Centre",
        "rol": "standard",
        "version": "3.0.3",
        "pin": "dist/v3.0.3 of accounts and of payment initiation. v2.3.5 stays in the repo and is not copied.",
        "url": "https://github.com/PaymentsNZ/API-Account-Information",
        "license_note": "The README says the license is not closed. It comes from the United Kingdom standard.",
        "files": [
            ("cuentas/account-info-nz-openapi.yaml", gh_raw("PaymentsNZ/API-Account-Information", "master", "dist/v3.0.3/account-info-nz-openapi.yaml")),
            ("pagos/payment-initiation-nz-openapi.yaml", gh_raw("PaymentsNZ/API-Payments-Initiation", "master", "dist/v3.0.3/payment-initiation-nz-openapi.yaml")),
        ],
    },
    {
        "id": "barein",
        "name": "CBB Open Banking Framework",
        "rol": "standard",
        "version": "1.0.0",
        "pin": "Resolved YAML of accounts, products, payments and events. The duplicate JSON and the unresolved YAML are not copied.",
        "url": "https://github.com/Central-Bank-of-Bahrain/Bahrain-OBF",
        "license_note": "El YAML pone license.name TBC-licence. No hay file LICENSE.",
        "files": [
            ("cuentas-transacciones.yaml", gh_raw("Central-Bank-of-Bahrain/Bahrain-OBF", "main", "Account Information Service Provider/Account and Transaction API Specification Swagger Code - YAML Resolved.yaml")),
            ("productos.yaml", gh_raw("Central-Bank-of-Bahrain/Bahrain-OBF", "main", "Account Information Service Provider/BahrainOBFramework-SharingProductDetails-1.0-resolved.yaml")),
            ("pagos.yaml", gh_raw("Central-Bank-of-Bahrain/Bahrain-OBF", "main", "Payment Initiation Service Provider/Payment Initiation API Specification Swagger Code - YAML Resolved.yaml")),
            ("pagos-parte-ii.yaml", gh_raw("Central-Bank-of-Bahrain/Bahrain-OBF", "main", "Payment Initiation Service Provider/BahrainOBFramework-PaymentInitiationAPI_Part-II-1.0-resolved.yaml")),
            ("eventos-tpp.yaml", gh_raw("Central-Bank-of-Bahrain/Bahrain-OBF", "main", "Essential Services/Event Notification API Specification - TPP Endpoints Swagger Code - YAML Resolved.yaml")),
            ("eventos-aspsp.yaml", gh_raw("Central-Bank-of-Bahrain/Bahrain-OBF", "main", "Essential Services/Events API Specification - ASPSP Endpoints Swagger Code - YAML Resolved.yaml")),
        ],
    },
    {
        "id": "emiratos-nebras",
        "name": "Nebras Open Finance (comunitario, no el GitHub de CBUAE)",
        "rol": "standard",
        "version": "v2.1 line through errata3",
        "pin": "v2.1, errata1, errata2 and errata3, in separate folders. v2.2-rc1 stays out. The payments file cited in the note is v2.1-errata3; accounts are in errata2.",
        "url": "https://github.com/Nebras-Open-Finance/api-specs",
        "license_note": "MIT en GitHub, copyright 2026 Nebras. El sitio se declara comunitario.",
        "files": [
            (f"{ver}/{name}", gh_raw("Nebras-Open-Finance/api-specs", "main", f"dist/standards/{ver}/{name}"))
            for ver, names in [
                ("v2.1", [
                    "uae-account-information-openapi.yaml",
                    "uae-account-opening-service-initiation-openapi.yaml",
                    "uae-atm-openapi.yaml",
                    "uae-authorization-endpoints-openapi.yaml",
                    "uae-bank-initiation-openapi.yaml",
                    "uae-confirmation-of-payee-openapi.yaml",
                    "uae-fx-service-initiation-openapi.yaml",
                    "uae-insurance-openapi.yaml",
                    "uae-product-openapi.yaml",
                    "uae-webhook-template-openapi.yaml",
                ]),
                ("v2.1-errata1", [
                    "uae-fx-service-initiation-openapi.yaml",
                    "uae-insurance-openapi.yaml",
                ]),
                ("v2.1-errata2", [
                    "uae-account-information-openapi.yaml",
                    "uae-authorization-endpoints-openapi.yaml",
                    "uae-bank-initiation-openapi.yaml",
                    "uae-confirmation-of-payee-openapi.yaml",
                    "uae-webhook-template-openapi.yaml",
                ]),
                ("v2.1-errata3", [
                    "uae-authorization-endpoints-openapi.yaml",
                    "uae-bank-initiation-openapi.yaml",
                    "uae-insurance-openapi.yaml",
                ]),
            ]
            for name in names
        ],
    },
    {
        "id": "india-rebit",
        "name": "ReBIT Account Aggregator",
        "rol": "inventory",
        "version": "2.1.0",
        "pin": "AA_2_1_0.yaml. No es el contract de cuentas de un banco.",
        "url": "https://specifications.rebit.org.in/api_specifications/account_aggregator/AA_2_1_0.yaml",
        "license_note": "No figura en la cabecera.",
        "files": [
            ("AA_2_1_0.yaml", "https://specifications.rebit.org.in/api_specifications/account_aggregator/AA_2_1_0.yaml"),
        ],
    },
    {
        "id": "eslovaquia-vub",
        "name": "VUB, Berlin Group implementation",
        "rol": "inventory",
        "version": "1.3.12 (2024-08-23)",
        "pin": "One bank, not the national standard.",
        "url": "https://www.vub.sk/document/documents/VUB/psd2/vub-psd2-api_1.3.12_2024-08-23.yaml",
        "license_note": "Archivo suelto del banco.",
        "files": [
            ("vub-psd2-api_1.3.12_2024-08-23.yaml", "https://www.vub.sk/document/documents/VUB/psd2/vub-psd2-api_1.3.12_2024-08-23.yaml"),
        ],
    },
    {
        "id": "hungria-kh",
        "name": "K&H",
        "rol": "inventory",
        "version": "the public YAML from the portal",
        "pin": "One bank, not the national standard.",
        "url": "https://webelectra.sso.kh.hu/eibpublic_portal/yaml/khb_eleapi.yaml",
        "license_note": "Archivo suelto del banco.",
        "files": [
            ("khb_eleapi.yaml", "https://webelectra.sso.kh.hu/eibpublic_portal/yaml/khb_eleapi.yaml"),
        ],
    },
    {
        "id": "mexico-cnbv",
        "name": "CNBV, cajeros",
        "rol": "inventory",
        "version": "1.0.0",
        "pin": "Solo GET /atms. No es un contract de cuentas.",
        "url": "https://api.swaggerhub.com/apis/CNBV9/atm_open_data_specification/1.0.0",
        "license_note": "Standalone ATM specification.",
        "files": [
            ("atm_open_data_specification-1.0.0.json", "https://api.swaggerhub.com/apis/CNBV9/atm_open_data_specification/1.0.0"),
        ],
    },
]


def save_file(dest: Path, data: bytes, url: str) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return {
        "path": str(dest.relative_to(ROOT)),
        "bytes": len(data),
        "sha256": sha256(data),
        "url": url,
        "licencia_cabecera": detected_license(data),
    }


def copy_brazil_files() -> tuple[list[dict], list[str]]:
    ok, fallos = [], []
    if not PILOTO_OFB.is_dir():
        return ok, [f"previous checkout not found at {PILOTO_OFB}"]
    files = sorted(p for p in PILOTO_OFB.iterdir() if p.suffix.lower() in {".yml", ".yaml", ".json"})
    for src in files:
        data = src.read_bytes()
        dest = ROOT / "open-finance-brasil" / src.name
        ok.append(save_file(dest, data, "copia-local:" + str(src)))
    return ok, fallos


def download_source(source: dict) -> tuple[list[dict], list[str]]:
    if source.get("copia_ofb"):
        return copy_brazil_files()
    ok, fallos = [], []
    folder = ROOT / source["id"]
    for rel, url in source["files"]:
        dest = folder / rel
        try:
            data = fetch(url)
        except Exception as exc:
            fallos.append(f"{rel}: {exc}")
            print(f"  FAILED {source['id']}/{rel}: {exc}")
            continue
        ok.append(save_file(dest, data, url))
        print(f"  {source['id']}/{rel} ({len(data)} bytes)")
    return ok, fallos


def main() -> None:
    write_report = {
        "recorded_at": FECHA,
        "note": "Corpus de la tesis. Sin score. OFB es la copia del piloto.",
        "fuera": [
            "FDX: pide registro.",
            "CBI Globe: the OpenAPI file is behind the portal.",
            "PDF and wiki pages without YAML.",
            "Australia: energy, telecommunications, admin and registry.",
            "Historial de versiones y el alias recent de Berlin Group.",
            "Nebras v2.2-rc1.",
        ],
        "sources": [],
    }
    for source in FUENTES:
        print(source["id"])
        files, fallos = download_source(source)
        write_report["sources"].append({
            "id": source["id"],
            "name": source["name"],
            "rol": source["rol"],
            "version": source["version"],
            "pin": source["pin"],
            "url": source["url"],
            "license_note": source["license_note"],
            "files": len(files),
            "bytes": sum(a["bytes"] for a in files),
            "fallos": fallos,
            "details": files,
        })
    (ROOT / "manifiesto.json").write_text(
        json.dumps(write_report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print("---")
    for f in write_report["sources"]:
        estado = "ok" if not f["fallos"] else f"FALLOS {len(f['fallos'])}"
        print(f"{f['id']:28} {f['files']:3} files  {estado}")


if __name__ == "__main__":
    main()
