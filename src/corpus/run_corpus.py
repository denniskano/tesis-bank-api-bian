#!/usr/bin/env python3
"""Sign the thesis corpus and score the fixed-domain rows T1 to T14.

The parser and the score live in this repository. There are no labels, no F1
and no kappa. A contract that is not in that list is scored with
src/corpus/evaluate_contract.py.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

TESIS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TESIS / "src"))

from alignment.matching import (  # noqa: E402
    alignment,
    annotate_schemas,
    catalog_coverage,
    greedy_pairs,
    level,
    pair_text,
    semantic_scores,
)
from alignment.parser import load_openapi, process_file  # noqa: E402
from alignment.protocol import current, round_value  # noqa: E402
from alignment.semantic import cosines  # noqa: E402

from settings import bian_dir, start, output_dir  # noqa: E402

CORPUS = TESIS / "corpus"
CFG: dict = {}
OUT = TESIS / "resultados"
BIAN = CORPUS / "bian"
INSTANCES: list[tuple[str, str, str]] = []


def prepare() -> dict:
    global CFG, OUT, BIAN, INSTANCES
    CFG = start()
    OUT = output_dir(CFG)
    BIAN = bian_dir(CFG)
    INSTANCES = [
        (row["id"], row["contract"], row["domain"]) for row in CFG["sample"]
    ]
    return CFG


def expected_counts(path: Path) -> dict:
    obj = load_openapi(path) or {}
    components = obj.get("components") or {}
    schemas = components.get("schemas") or {}
    ops = props = props_allof = 0
    for _p, methods in (obj.get("paths") or {}).items():
        if not isinstance(methods, dict):
            continue
        for method, op in methods.items():
            if method.lower() in current().verbs and isinstance(op, dict):
                ops += 1
    for sdef in schemas.values():
        sdef = sdef or {}
        props += len(sdef.get("properties") or {})
        for item in sdef.get("allOf") or []:
            if isinstance(item, dict):
                props_allof += len(item.get("properties") or {})
    info = obj.get("info") or {}
    return {
        "openapi": obj.get("openapi") or obj.get("swagger") or "",
        "title": info.get("title") or "",
        "version": str(info.get("version") or ""),
        "ops": ops,
        "schemas": len(schemas),
        "direct_props": props,
        "allof_props": props_allof,
        "definitions": len(obj.get("definitions") or {}),
    }


def files_to_sign() -> list[Path]:
    extensions = {ext.lower() for ext in CFG["evaluation"]["extensions"]}
    found = []
    for folder in CFG["signature"]["folders"]:
        base = CORPUS / folder
        for path in sorted(base.rglob("*")):
            if path.suffix.lower() in extensions and path.is_file():
                found.append(path)
    seen = set()
    for _tid, _contrato, domain in INSTANCES:
        path = BIAN / domain
        if path not in seen:
            found.append(path)
            seen.add(path)
    return found


def file_id(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(CORPUS.resolve()))
    except ValueError:
        return str(path.resolve())


def load(path: Path) -> tuple[dict, dict | None]:
    """Sign one OpenAPI file. Return the signature row and the parse, when the file can be read."""
    key = file_id(path)
    try:
        exp = expected_counts(path)
        result = process_file(path, key.split("/")[0], "")
    except Exception as exc:
        return {"file": key, "error": str(exc), "signed": False}, None
    for group in ("operations", "corpus"):
        for row in result[group]:
            row["file"] = key
    stats = result["stats"]
    ops_x = stats["operation_count"]
    sch_x = stats["schema_count"]
    pr_x = stats["property_count"]
    refs = stats["undefined_schema_refs"]
    swagger2_models_unread = exp["definitions"] > 0 and exp["schemas"] == 0
    signed = (
        exp["ops"] > 0
        and not swagger2_models_unread
        and ops_x == exp["ops"]
        and sch_x == exp["schemas"]
        and pr_x == exp["direct_props"]
        and refs == 0
    )
    note = ""
    if swagger2_models_unread:
        note = "Swagger 2: models live in definitions and this parser does not read them."
    elif exp["ops"] == 0:
        note = "No operations: the file is not scored."
    row = {
        "file": key,
        "openapi": exp["openapi"],
        "title": exp["title"],
        "version": exp["version"],
        "expected_ops": exp["ops"],
        "extracted_ops": ops_x,
        "expected_schemas": exp["schemas"],
        "extracted_schemas": sch_x,
        "expected_direct_props": exp["direct_props"],
        "extracted_props": pr_x,
        "allof_props": exp["allof_props"],
        "definitions_swagger2": exp["definitions"],
        "undefined_refs": refs,
        "methods": stats["methods"],
        "signed": signed,
        "note": note,
    }
    return row, result


def sign() -> tuple[list[dict], dict[str, dict]]:
    details = []
    cache: dict[str, dict] = {}
    for path in files_to_sign():
        key = file_id(path)
        print("OE1", key)
        row, result = load(path)
        details.append(row)
        if result is not None:
            cache[key] = result
        if row.get("error"):
            print("  SKIP", row["error"])
            continue
        print(
            f"  ops {row['extracted_ops']}/{row['expected_ops']} "
            f"schemas {row['extracted_schemas']}/{row['expected_schemas']} signed {row['signed']}"
        )
    return details, cache


def text_index(result: dict) -> dict[tuple[str, str], list[str]]:
    by: dict[tuple[str, str], list[str]] = {}
    for row in result["corpus"]:
        if row.get("element_type") != "operation":
            continue
        text = row.get("normalized_text") or ""
        if not text:
            continue
        by.setdefault((row["file"], row["element_id"]), []).append(text)
    return by


def apply_minilm(pairs: list[dict], corpus: dict) -> None:
    if not current().use_v1:
        return
    idx = [i for i, row in enumerate(pairs) if row["bian"]]
    if not idx:
        return
    left = [pair_text(pairs[i]["contract"], corpus) for i in idx]
    right = [pair_text(pairs[i]["bian"], corpus) for i in idx]
    for i, cosine in zip(idx, cosines(left, right)):
        pairs[i]["s_minilm"] = cosine
        pairs[i]["s_pair"] = cosine


def score_against(cache: dict[str, dict], contract: str, domain_id: str, domain_name: str) -> dict:
    """AlignmentScore of one file against one Service Domain. No labels."""
    ops_c = cache[contract]["operations"]
    ops_b = cache[domain_id]["operations"]
    annotate_schemas(ops_c, cache[contract].get("bags") or {})
    annotate_schemas(ops_b, cache[domain_id].get("bags") or {})
    corpus = {}
    corpus.update(text_index(cache[contract]))
    corpus.update(text_index(cache[domain_id]))
    paired = semantic_scores(greedy_pairs(ops_c, ops_b), corpus)
    apply_minilm(paired, corpus)
    contract_count = len(ops_c)
    n_bian = len(ops_b)
    matched_pairs = [p for p in paired if p["bian"]]
    e = sum(p["e_pair"] for p in paired) / contract_count if contract_count else 0.0
    s_lex = sum(p["s_lexical"] for p in matched_pairs) / len(matched_pairs) if matched_pairs else 0.0
    has_minilm = bool(matched_pairs) and "s_minilm" in matched_pairs[0]
    s_mini = (
        sum(p["s_minilm"] for p in matched_pairs) / len(matched_pairs) if has_minilm else None
    )
    s = s_mini if s_mini is not None else s_lex
    c, catalog, covered = catalog_coverage(ops_b, paired)
    score_lex = alignment(s_lex, e, c)
    score = alignment(s, e, c)
    sens = []
    for w in current().sensitivity_weights:
        sc = alignment(s, e, c, w)
        sens.append({"weights": [round(x, 2) for x in w], "score": round_value(sc), "level": level(sc)})
    pairs = []
    for p in matched_pairs:
        pairs.append({
            "method": p["contract"]["method"],
            "path": p["contract"]["path"],
            "operation_id": p["contract"].get("operation_id", ""),
            "bian_method": p["bian"]["method"],
            "bian_path": p["bian"]["path"],
            "bian_operation_id": p["bian"].get("operation_id", ""),
            "e_pair": round_value(p["e_pair"]),
            "s_lexical": round_value(p.get("s_lexical", 0.0)),
            "s_minilm": round_value(p["s_minilm"]) if "s_minilm" in p else None,
            "s_pair": round_value(p.get("s_pair", 0.0)),
            "path_matches_head": bool(p.get("path_matches_head")),
            "sim_schema": round_value(p.get("sim_schema", 0.0)),
        })
    return {
        "contract": contract,
        "bian": domain_name,
        "scored": True,
        "protocol": current().version,
        "S_lexical": round_value(s_lex),
        "S_minilm": round_value(s_mini) if s_mini is not None else None,
        "E": round_value(e),
        "C": round_value(c),
        "AlignmentScore_lexical": round_value(score_lex),
        "AlignmentScore": round_value(score),
        "level_lexical": level(score_lex),
        "level": level(score),
        "contract_operations": contract_count,
        "domain_operations": n_bian,
        "n_pairs": len(matched_pairs),
        "tags_bian": len(catalog),
        "covered_tags": len(covered),
        "weight_sensitivity": sens,
        "pairs": pairs,
        "labeled": False,
        "F1": None,
        "kappa": None,
    }


def score_fixed(details: list[dict], cache: dict[str, dict]) -> list[dict]:
    signed_files = {r["file"] for r in details if r.get("signed")}
    scores = []
    for tid, contract, domain in INSTANCES:
        print("v2", tid, contract, "x", domain)
        domain_id = file_id(BIAN / domain)
        if contract not in signed_files or domain_id not in signed_files:
            scores.append({
                "id": tid,
                "contract": contract,
                "bian": domain,
                "scored": False,
                "reason": "the parser did not sign the file",
            })
            continue
        item = score_against(cache, contract, domain_id, domain)
        item["id"] = tid
        published = {k: v for k, v in item.items() if k != "pairs"}
        folder = OUT / "matching_v2" / tid
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "scores.json").write_text(
            json.dumps(published, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        scores.append(published)
        print(
            f"  lexical S {item['S_lexical']} MiniLM S {item['S_minilm']} E {item['E']} C {item['C']} "
            f"{item['level']} pairs {item['n_pairs']}/{item['contract_operations']}"
        )
    return scores


def write_report(details: list[dict], scores: list[dict]) -> str:
    signed_files = [r for r in details if r.get("signed")]
    lines = [
        "# Thesis corpus: parser and protocol 2",
        "",
        f"Date: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
        "",
        "The parser is the thesis parser. E separates resource, action and properties, and assigns pairs in one block. "
        "Lexical S is Jaccard and TF-IDF. MiniLM S scores those same pairs and does not open others. "
        "There are no labels, no F1 and no kappa. "
        + levels_text(),
        "",
        f"Signed: {len(signed_files)} of {len(details)} files. A signature requires operations, schemas under `components`, direct properties equal to the declared count, and zero property `$ref` values without a schema. `allOf` is not flattened.",
        "",
        "## Signature",
        "",
        "| File | OpenAPI | Ops | Schemas | Signed |",
        "|---|---|---|---|---|",
    ]
    for r in details:
        if r.get("error"):
            lines.append(f"| `{r['file']}` |  |  |  | no: {r['error']} |")
            continue
        note = f" ({r['note']})" if r.get("note") else ""
        lines.append(
            f"| `{r['file']}` | {r['openapi']} | {r['extracted_ops']}/{r['expected_ops']} | {r['extracted_schemas']}/{r['expected_schemas']} | {'yes' if r['signed'] else 'no'}{note} |"
        )
    lines += [
        "",
        "## Protocol 2 instances",
        "",
        "Each row is a whole file against one Service Domain. An operation with no pair enters E as 0. T1 and T2 share the United Kingdom accounts YAML. T4 and T5 share XS2A. T6 and T7 share AIS. T9 and T10 share STET. T11 and T12 share the Czech standard. T13 and T14 share Australia.",
        "",
        "| ID | Contract | BIAN | Ops | Pairs | Lexical S | MiniLM S | E | C | Score | Level |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for s in scores:
        if not s.get("scored"):
            lines.append(f"| {s['id']} | `{s['contract']}` | {s['bian']} |  |  |  |  |  |  |  | {s['reason']} |")
            continue
        mini = "—" if s["S_minilm"] is None else f"{s['S_minilm']:.2f}"
        lines.append(
            f"| {s['id']} | `{s['contract']}` | {s['bian']} | {s['contract_operations']} | {s['n_pairs']} | {s['S_lexical']:.2f} | {mini} | {s['E']:.2f} | {s['C']:.2f} | {s['AlignmentScore']:.2f} | {s['level']} |"
        )
    lines += [
        "",
        "PolishAPI 3.0 and the STET Swagger 2 file stay out of the score table when the parser does not sign them: their models are not under `components.schemas`. New Zealand, Bahrain, Nebras, India, VUB and the CNBV ATM file are signed in the table above and do not form a fixed-domain row.",
        "",
    ]
    return "\n".join(lines)


def levels_text() -> str:
    level_cuts = ", ".join(
        f"{name} {start:.2f}" for name, start in current().levels
    )
    return f"Levels ({level_cuts}; below that, {current().null_label}) are a design convention."


def main() -> None:
    prepare()
    OUT.mkdir(parents=True, exist_ok=True)
    details, cache = sign()
    scores = score_fixed(details, cache)
    payload = {
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "settings": {"process": CFG["_path"], "protocol": CFG["_protocol"]},
        "labeled": False,
        "F1": None,
        "kappa": None,
        "signature": details,
        "protocol": current().version,
        "instances": scores,
    }
    (OUT / "oe1_signature.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "INFORME.md").write_text(write_report(details, scores), encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
