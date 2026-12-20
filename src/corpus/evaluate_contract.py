#!/usr/bin/env python3
"""Score one or more OpenAPI documents against BIAN v14.

Each file is signed with the thesis parser. If it signs, the procedure scores
S, E, C and AlignmentScore against every signed Service Domain that has
operations, and reports the domain with the highest E. Several files are not
averaged. There are no labels, no F1 and no kappa.

From the thesis root:

  python src/corpus/evaluate_contract.py contract.yaml
  python src/corpus/evaluate_contract.py accounts.yaml payments.yaml
  python src/corpus/evaluate_contract.py contract.yaml --domain SavingsAccount.yaml
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import run_corpus as corpus
from alignment.protocol import current

from run_corpus import load, score_against, levels_text


def extensions() -> set[str]:
    return {ext.lower() for ext in corpus.CFG["evaluation"]["extensions"]}


def reference_files() -> list[Path]:
    found = []
    for ext in extensions():
        found.extend(corpus.BIAN.glob(f"*{ext}"))
    return sorted(set(found))


def rule_text(requested: bool) -> str:
    levels = levels_text()
    if requested:
        return (
            "Each file is signed with the thesis parser and scored only against "
            "the requested Service Domain. AlignmentScore = (S+E+C)/3. "
            + levels
            + " There are no labels, no F1 and no kappa. Several files are not averaged."
        )
    order = corpus.CFG["evaluation"]["order"][0]["field"]
    tie = " and ".join(corpus.CFG["evaluation"]["tie"])
    return (
        "Each file is signed with the thesis parser. If it signs, S, E, C and "
        "AlignmentScore = (S+E+C)/3 are computed against every Service Domain in "
        f"the pinned reference that has operations and that the parser signed. "
        f"The report keeps the domain with the highest {order}. "
        f"If {tie} tie, both are reported. "
        + levels
        + " There are no labels, no F1 and no kappa. Several files are not averaged."
    )


def weights_text() -> str:
    p = current()
    weights = ", ".join(
        [
            f"{p.weight_resource:.2f} resource",
            f"{p.weight_action:.2f} action",
            f"{p.weight_path:.2f} path",
            f"{p.weight_verb:.2f} verb",
            f"{p.weight_depth:.2f} depth",
            f"{p.weight_schema:.2f} schema",
        ]
    )
    return (
        f"E uses the weights of protocol {p.version}: {weights}. "
        "Those weights do not come from labels. The path gate looks at the domain "
        "head, not at every token of the compound name. Lexical S is Jaccard and "
        "TF-IDF. MiniLM S scores the same pairs and does not open others. C is the "
        "fraction of "
        + " and ".join(p.catalog_prefixes)
        + " tags on the domain that received at least one pair."
    )


def expand(entries: list[Path]) -> list[Path]:
    bian = corpus.BIAN.resolve()
    output = []
    for entry in entries:
        if entry.is_dir():
            found = [
                p for p in sorted(entry.rglob("*"))
                if p.is_file() and p.suffix.lower() in extensions()
            ]
        elif entry.is_file():
            found = [entry]
        else:
            raise SystemExit(f"Not found: {entry}")
        for path in found:
            try:
                path.resolve().relative_to(bian)
            except ValueError:
                output.append(path)
    if not output:
        raise SystemExit("No contract left. The BIAN folder is not scored against itself.")
    return output


def bian_index() -> dict[str, Path]:
    index = {}
    for path in reference_files():
        index[path.name] = path
        index[path.stem] = path
    return index


def resolve_domains(names: list[str]) -> list[Path]:
    index = bian_index()
    paths = []
    for name in names:
        path = index.get(name) or index.get(Path(name).stem)
        if path is None:
            raise SystemExit(f"Not in the BIAN v14 reference: {name}")
        if path not in paths:
            paths.append(path)
    return paths


def _sort_key(row: dict) -> tuple:
    parts = []
    for step in corpus.CFG["evaluation"]["order"]:
        value = row[step["field"]]
        if step["direction"] == "desc":
            if isinstance(value, str):
                raise SystemExit(f"Field {step['field']} is text and cannot be sorted descending.")
            parts.append(-value)
        else:
            parts.append(value)
    return tuple(parts)


def rank_domains(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    rows = sorted(rows, key=_sort_key)
    if not rows:
        return [], []
    first = rows[0]
    fields = corpus.CFG["evaluation"]["tie"]
    group = [r for r in rows if all(r[field] == first[field] for field in fields)]
    return group, rows[: int(corpus.CFG["evaluation"]["top"])]


def without_pairs(row: dict) -> dict:
    return {k: v for k, v in row.items() if k != "pairs"}


def evaluate_file(row: dict, cache: dict, domains: list[dict], requested: bool) -> dict:
    base = {
        "file": row["file"],
        "signed": bool(row.get("signed")),
        "title": row.get("title", ""),
        "version": row.get("version", ""),
        "openapi": row.get("openapi", ""),
        "operation_count": row.get("extracted_ops", 0),
        "note": row.get("note") or row.get("error") or "",
        "labeled": False,
        "F1": None,
        "kappa": None,
    }
    if not row.get("signed"):
        base["reported"] = []
        base["runners_up"] = []
        base["domains_with_a_pair"] = 0
        return base
    rows = []
    for domain in domains:
        item = score_against(cache, row["file"], domain["file"], Path(domain["file"]).name)
        if requested or item["n_pairs"] > 0:
            rows.append(item)
    group, top = rank_domains(rows)
    reported_names = {r["bian"] for r in group}
    base["domains_with_a_pair"] = sum(1 for r in rows if r["n_pairs"] > 0)
    base["reported"] = group
    base["runners_up"] = [without_pairs(r) for r in top if r["bian"] not in reported_names]
    return base


def markdown_table(rows: list[dict]) -> list[str]:
    lines = [
        "| Domain | Pairs | Lexical S | MiniLM S | E | C | Score | Level |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        mini = "—" if r["S_minilm"] is None else f"{r['S_minilm']:.2f}"
        lines.append(
            f"| {r['bian']} | {r['n_pairs']}/{r['contract_operations']} | "
            f"{r['S_lexical']:.2f} | {mini} | {r['E']:.2f} | {r['C']:.2f} | "
            f"{r['AlignmentScore']:.2f} | {r['level']} |"
        )
    return lines


def write_report(payload: dict) -> str:
    lines = [
        "# Alignment with BIAN v14",
        "",
        f"Date: {payload['recorded_at']}",
        "",
        (
            f"Reference: commit `{payload['bian']['commit']}`, "
            f"{payload['bian']['signed_yaml']} Service Domains with signed operations, "
            f"{payload['bian']['yaml_without_operations']} YAML files with no operations left out of the score."
        ),
    ]
    unsigned = payload["bian"]["yaml_with_operations_unsigned"]
    if unsigned:
        lines.append("")
        lines.append(
            "Left out, with operations but not signed: "
            + ", ".join(f"`{name}`" for name in unsigned)
            + "."
        )
    lines += ["", payload["rule"], "", weights_text(), ""]
    for file in payload["files"]:
        lines.append(f"## `{file['file']}`")
        lines.append("")
        if not file["signed"]:
            lines.append(f"Not scored. {file['note'] or 'The parser did not sign the file.'}")
            lines.append("")
            continue
        lines.append(
            f"{file['title']} {file['version']}. OpenAPI {file['openapi']}. "
            f"{file['operation_count']} operations. "
            f"Domains with at least one pair: {file['domains_with_a_pair']}."
        )
        lines.append("")
        if not file["reported"]:
            lines.append("No Service Domain opened a pair. AlignmentScore 0, level Nula.")
            lines.append("")
            continue
        names = ", ".join(r["bian"] for r in file["reported"])
        first = file["reported"][0]
        if len(file["reported"]) == 1:
            lines.append(
                f"Reported domain {names}: AlignmentScore {first['AlignmentScore']:.2f}, level {first['level']}."
            )
        else:
            lines.append(
                f"Tie between {names}: AlignmentScore {first['AlignmentScore']:.2f}, level {first['level']}."
            )
        lines.append("")
        shown = file["reported"] + file["runners_up"]
        lines.extend(markdown_table(shown))
        lines.append("")
        if shown:
            best = max(shown, key=lambda r: r["AlignmentScore"])
            if best["bian"] not in {r["bian"] for r in file["reported"]}:
                lines.append(
                    f"The highest score in the table is {best['bian']} "
                    f"({best['AlignmentScore']:.2f}). It is not reported: its E is lower."
                )
                lines.append("")
        for r in file["reported"]:
            changed = [s for s in r["weight_sensitivity"] if s["level"] != r["level"]]
            if changed:
                details = ", ".join(f"{s['score']:.2f} {s['level']}" for s in r["weight_sensitivity"])
                lines.append(f"With the other weights, {r['bian']} lands at {details}.")
                lines.append("")
            if r.get("pairs"):
                lines.append(f"Pairs for {r['bian']}:")
                lines.append("")
                for p in r["pairs"]:
                    mini = "—" if p["s_minilm"] is None else f"{p['s_minilm']:.2f}"
                    lines.append(
                        f"- `{p['method']} {p['path']}` → `{p['bian_operation_id']}` "
                        f"(E {p['e_pair']:.2f}, lexical S {p['s_lexical']:.2f}, MiniLM S {mini})"
                    )
                lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def output_directory(paths: list[Path], output: Path | None) -> Path:
    if output is not None:
        return output
    slug = "__".join(p.stem for p in paths)
    if len(slug) > 80:
        slug = slug[:80].rstrip("_")
    return corpus.OUT / "evaluation" / slug


def main() -> None:
    parser = argparse.ArgumentParser(description="Score one or more OpenAPI documents against BIAN v14.")
    parser.add_argument("files", nargs="+", type=Path, help="YAML or JSON files, or a folder that contains them.")
    parser.add_argument(
        "--domain",
        action="append",
        default=[],
        help="Service Domain, for example SavingsAccount.yaml. If omitted, the pinned reference is scanned.",
    )
    parser.add_argument("--output", type=Path, default=None, help="Result folder. Default: resultados/evaluation/<contracts>.")
    args = parser.parse_args()
    corpus.prepare()

    contracts = expand(args.files)
    requested = bool(args.domain)
    bian_paths = resolve_domains(args.domain) if requested else reference_files()
    pin = json.loads((corpus.TESIS / corpus.CFG["bian"]["pin"]).read_text(encoding="utf-8"))

    print(f"reference {len(bian_paths)} YAML")
    cache: dict[str, dict] = {}
    ref_rows = []
    for path in bian_paths:
        row, result = load(path)
        ref_rows.append(row)
        if result is not None:
            cache[row["file"]] = result
    signed_files = [r for r in ref_rows if r.get("signed")]
    without_operations = [r for r in ref_rows if r.get("expected_ops") == 0]
    unsigned = [r for r in ref_rows if not r.get("signed") and r.get("expected_ops", 0) > 0]
    print(f"signed {len(signed_files)}, no operations {len(without_operations)}, unsigned {len(unsigned)}")

    files = []
    for path in contracts:
        print("contract", path)
        row, result = load(path)
        if result is not None:
            cache[row["file"]] = result
        evaluated = evaluate_file(row, cache, signed_files, requested)
        files.append(evaluated)
        if not evaluated["signed"]:
            print("  unsigned:", evaluated["note"])
            continue
        if not evaluated["reported"]:
            print("  no pairs")
            continue
        for r in evaluated["reported"]:
            print(
                f"  {r['bian']} lexical S {r['S_lexical']} MiniLM S {r['S_minilm']} E {r['E']} C {r['C']} "
                f"{r['level']} pairs {r['n_pairs']}/{r['contract_operations']}"
            )

    payload = {
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "protocol": f"version {current().version}; AlignmentScore = (S+E+C)/3; official S is MiniLM when the protocol asks for it",
        "settings": {"process": corpus.CFG["_path"], "protocol": corpus.CFG["_protocol"]},
        "rule": rule_text(requested),
        "bian": {
            "commit": pin["commit"],
            "license": pin.get("license", pin.get("licencia", "")),
            "yaml_read": len(ref_rows),
            "signed_yaml": len(signed_files),
            "yaml_without_operations": len(without_operations),
            "yaml_with_operations_unsigned": [r["file"] for r in unsigned],
        },
        "labeled": False,
        "F1": None,
        "kappa": None,
        "level_thresholds": {name: start for name, start in current().levels},
        "files": files,
    }
    destination = output_directory(contracts, args.output)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "resultado.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (destination / "INFORME.md").write_text(write_report(payload), encoding="utf-8")
    print("wrote", destination)


if __name__ == "__main__":
    sys.exit(main())
