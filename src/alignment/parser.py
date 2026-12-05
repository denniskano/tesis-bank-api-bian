#!/usr/bin/env python3
"""Extract operations, schemas and text from an OpenAPI 3.x document."""
from __future__ import annotations

if __name__ == "__main__" and __package__ in {None, ""}:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

from alignment.protocol import current


def norm(s: str) -> str:
    p = current()
    s = re.sub(
        rf"^(?:{p.operation_prefixes})\s+",
        "",
        str(s or ""),
        flags=re.I,
    )
    s = re.sub(p.camel_regex, " ", s)
    s = re.sub(p.separator_regex, " ", s)
    return " ".join(s.lower().split())


def refname(obj) -> str:
    if isinstance(obj, dict) and "$ref" in obj:
        return str(obj["$ref"]).rsplit("/", 1)[-1]
    return ""


def schema_from_media(obj) -> str:
    """Schema name on a request body or response, including one nested under content."""
    if not isinstance(obj, dict):
        return ""
    direct = refname(obj)
    if direct:
        return direct
    content = obj.get("content") or {}
    if not isinstance(content, dict):
        return ""
    for body in content.values():
        if not isinstance(body, dict):
            continue
        sch = body.get("schema") or {}
        name = refname(sch)
        if name:
            return name
        if isinstance(sch, dict):
            for key in ("allOf", "oneOf", "anyOf"):
                seq = sch.get(key) or []
                if isinstance(seq, list):
                    for item in seq:
                        name = refname(item)
                        if name:
                            return name
    return ""


def resolve_request_body(op: dict, components: dict) -> str:
    rb = op.get("requestBody")
    name = schema_from_media(rb) if isinstance(rb, dict) else ""
    if name and name in (components.get("requestBodies") or {}):
        nested = schema_from_media(components["requestBodies"][name])
        return nested or name
    return name


def resolve_response(op: dict, components: dict, code: str | None = None) -> str:
    p = current()
    code = p.preferred_response if code is None else code
    responses = op.get("responses") or {}
    resp = responses.get(code) or responses.get(p.fallback_response) or {}
    name = schema_from_media(resp) if isinstance(resp, dict) else ""
    if not name:
        name = refname(resp) if isinstance(resp, dict) else ""
    if name and name in (components.get("responses") or {}):
        nested = schema_from_media(components["responses"][name])
        return nested or name
    return name


def schema_bags(schemas: dict) -> dict[str, set[str]]:
    """Property tokens, following $ref, allOf and nested objects. Not part of the signature."""
    from alignment.matching import tokens

    memo: dict[str, set[str]] = {}

    def walk(node: object, stack: set[str]) -> set[str]:
        if not isinstance(node, dict):
            return set()
        ref = refname(node)
        if ref:
            return collect(ref, stack)
        output: set[str] = set()
        for field_name in ("allOf", "oneOf", "anyOf"):
            for item in node.get(field_name) or []:
                output |= walk(item, stack)
        for field_name, definition in (node.get("properties") or {}).items():
            output |= tokens(re.sub(current().camel_regex, " ", str(field_name)))
            output |= walk(definition or {}, stack)
        items = node.get("items")
        if isinstance(items, dict):
            output |= walk(items, stack)
        return output

    def collect(name: str, stack: set[str]) -> set[str]:
        if name in memo:
            return memo[name]
        if name in stack or name not in schemas:
            return set()
        stack.add(name)
        memo[name] = walk(schemas[name] or {}, stack)
        stack.remove(name)
        return memo[name]

    return {name: set(collect(name, set())) for name in schemas}


def load_openapi(path: Path) -> dict:
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    return yaml.safe_load(text)


def process_file(inp: Path, source_kind: str, source_url: str) -> dict:
    obj = load_openapi(inp)
    components = obj.get("components") or {}
    struct, semantic, props = [], [], []
    unresolved_refs = []

    for path, methods in (obj.get("paths") or {}).items():
        if not isinstance(methods, dict):
            continue
        for method, op in methods.items():
            if method.lower() not in current().verbs or not isinstance(op, dict):
                continue
            rid = str(op.get("operationId") or f"{method}_{path}")
            description = str(op.get("description") or "")
            summary = str(op.get("summary") or "")
            params = [
                refname(p) or str(p.get("name", ""))
                for p in (op.get("parameters") or [])
                if isinstance(p, dict)
            ]
            req = resolve_request_body(op, components)
            resp = resolve_response(op, components)
            row = {
                "source": source_kind,
                "version": obj.get("info", {}).get("version", ""),
                "api": obj.get("info", {}).get("title", ""),
                "file": inp.name,
                "path": path,
                "method": method.upper(),
                "operation_id": rid,
                "tag": " | ".join(op.get("tags") or []),
                "parameters": " | ".join(params),
                "request_schema_ref": req,
                "response_200_ref": resp,
                "summary": summary,
                "description": description,
                "summary_normalized": norm(summary),
                "operation_id_normalized": norm(rid),
                "source_url": source_url,
            }
            struct.append(row)
            if summary:
                semantic.append(
                    {
                        "source": source_kind,
                        "file": inp.name,
                        "element_type": "operation",
                        "element_id": rid,
                        "field": "summary",
                        "raw_text": summary,
                        "normalized_text": norm(summary),
                        "path": path,
                        "source_url": source_url,
                    }
                )
            if description and description != summary:
                semantic.append(
                    {
                        "source": source_kind,
                        "file": inp.name,
                        "element_type": "operation",
                        "element_id": rid,
                        "field": "description",
                        "raw_text": description,
                        "normalized_text": norm(description),
                        "path": path,
                        "source_url": source_url,
                    }
                )

    for schema, sdef in (components.get("schemas") or {}).items():
        sdef = sdef or {}
        d = str(sdef.get("description") or "")
        if d:
            semantic.append(
                {
                    "source": source_kind,
                    "file": inp.name,
                    "element_type": "schema",
                    "element_id": schema,
                    "field": "description",
                    "raw_text": d,
                    "normalized_text": norm(d),
                    "path": f"#/components/schemas/{schema}",
                    "source_url": source_url,
                }
            )
        for key, p in (sdef.get("properties") or {}).items():
            p = p or {}
            pdesc = str(p.get("description") or "")
            pref = refname(p)
            props.append(
                {
                    "source": source_kind,
                    "file": inp.name,
                    "schema": schema,
                    "property": key,
                    "type": p.get("type", "") or "",
                    "format": p.get("format", "") or "",
                    "ref": pref,
                    "description": pdesc,
                    "property_normalized": norm(key),
                    "description_normalized": norm(pdesc),
                    "source_url": source_url,
                }
            )
            semantic.append(
                {
                    "source": source_kind,
                    "file": inp.name,
                    "element_type": "property",
                    "element_id": f"{schema}.{key}",
                    "field": "name",
                    "raw_text": key,
                    "normalized_text": norm(key),
                    "path": f"#/components/schemas/{schema}/properties/{key}",
                    "source_url": source_url,
                }
            )
            if pdesc:
                semantic.append(
                    {
                        "source": source_kind,
                        "file": inp.name,
                        "element_type": "property",
                        "element_id": f"{schema}.{key}",
                        "field": "description",
                        "raw_text": pdesc,
                        "normalized_text": norm(pdesc),
                        "path": f"#/components/schemas/{schema}/properties/{key}",
                        "source_url": source_url,
                    }
                )
            if pref and pref not in (components.get("schemas") or {}):
                unresolved_refs.append(f"schema:{schema}.{key}->{pref}")

    tags = Counter(r["tag"] or "(no tag)" for r in struct)
    methods = Counter(r["method"] for r in struct)
    stats = {
        "input_file": inp.name,
        "source": source_kind,
        "contract": obj.get("info", {}).get("title"),
        "version": obj.get("info", {}).get("version"),
        "openapi": obj.get("openapi"),
        "operation_count": len(struct),
        "schema_count": len(components.get("schemas") or {}),
        "property_count": len(props),
        "corpus_fragments": len(semantic),
        "operations_with_summary": sum(bool(x["summary"]) for x in struct),
        "operations_with_description": sum(bool(x["description"]) for x in struct),
        "operations_summary_equals_description": sum(
            1 for x in struct if x["summary"] and x["summary"] == x["description"]
        ),
        "methods": dict(methods),
        "tags": dict(tags),
        "undefined_schema_refs": len(unresolved_refs),
        "source_url": source_url,
    }
    return {
        "stats": stats,
        "operations": struct,
        "properties": props,
        "bags": schema_bags(components.get("schemas") or {}),
        "corpus": semantic,
    }


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(rows)


def discover(sources: Path) -> list[tuple[Path, str, str]]:
    items = []
    for p in sorted(sources.rglob("*")):
        if p.suffix.lower() not in {".yaml", ".yml"}:
            continue
        if "file" in p.parts:
            continue
        rel = p.relative_to(sources)
        kind = rel.parts[0].upper() if len(rel.parts) > 1 else "OTRO"
        url = ""
        if kind == "BIAN":
            url = f"{current().bian_raw}/{p.name}"
        elif p.name.startswith("OFB_"):
            kind = "BANCO"
            m = re.match(r"OFB_(.+)_(\d.+)$", p.stem)
            if m:
                api, ver = m.group(1), m.group(2)
                url = (
                    "https://raw.githubusercontent.com/OpenBanking-Brasil/openapi/"
                    f"main/swagger-apis/{api}/{ver}{p.suffix}"
                )
        items.append((p, kind, url))
    return items


def run_batch(sources: Path, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    all_ops, all_props, all_corpus, per_file = [], [], [], []
    errors = []
    for path, kind, url in discover(sources):
        print(f"Parsing {kind}: {path.name}")
        try:
            result = process_file(path, kind, url)
        except Exception as exc:
            print(f"  SKIP {path.name}: {exc}")
            errors.append({"file": path.name, "error": str(exc)})
            continue
        per = out / "per_contract" / path.stem
        write_csv(per / "structured_operations.csv", result["operations"])
        write_csv(per / "schema_properties.csv", result["properties"])
        write_csv(per / "semantic_corpus.csv", result["corpus"])
        (per / "statistics.json").write_text(
            json.dumps(result["stats"], ensure_ascii=False, indent=2), encoding="utf-8"
        )
        all_ops.extend(result["operations"])
        all_props.extend(result["properties"])
        all_corpus.extend(result["corpus"])
        per_file.append(result["stats"])

    combined = out / "combined"
    write_csv(combined / "structured_operations.csv", all_ops)
    write_csv(combined / "schema_properties.csv", all_props)
    write_csv(combined / "semantic_corpus.csv", all_corpus)

    inventory = {
        "scope": "Parse every OpenAPI file under the given directory. This step does not score alignment.",
        "warning": "Schema bags follow $ref and allOf. The signature count does not flatten allOf.",
        "parse_errors": errors,
        "preprocessing": (
            "YAML parse, extraction, nested $ref in requestBody and response, "
            "camelCase split, lower case, and BIAN prefix normalization. "
            "No embeddings and no AlignmentScore."
        ),
        "totals": {
            "contracts": len(per_file),
            "operations": len(all_ops),
            "schema_properties": len(all_props),
            "corpus_fragments": len(all_corpus),
            "bian_operations": sum(1 for r in all_ops if r["source"] == "BIAN"),
            "bank_operations": sum(1 for r in all_ops if r["source"] == "BANCO"),
        },
        "per_contract": per_file,
    }
    (out / "inventory.json").write_text(
        json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(inventory["totals"], indent=2, ensure_ascii=False))
    return inventory


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("entry", nargs="?")
    parser.add_argument("output", nargs="?")
    parser.add_argument("--sources", type=Path)
    args = parser.parse_args()
    if not args.entry and not args.output and not args.sources:
        raise SystemExit(
            "Usage: parser.py <file.yaml> <output_folder>\n"
            "       parser.py --sources <directory> <output_folder>"
        )
    if args.sources:
        if not args.output and not args.entry:
            raise SystemExit("Usage: parser.py --sources DIR OUTPUT")
        out = Path(args.output or args.entry)
        run_batch(args.sources, out)
        return
    if not args.entry or not args.output:
        raise SystemExit(
            "Usage: parser.py <file.yaml> <output_folder>\n"
            "       parser.py --sources <source_directory> <output_folder>"
        )
    inp, out = Path(args.entry), Path(args.output)
    kind = "BIAN" if "bian" in str(inp).lower() or "Savings" in inp.name else "OTHER"
    url = f"{current().bian_raw}/{inp.name}" if kind == "BIAN" else ""
    result = process_file(inp, kind, url)
    write_csv(out / "structured_operations.csv", result["operations"])
    write_csv(out / "schema_properties.csv", result["properties"])
    write_csv(out / "semantic_corpus.csv", result["corpus"])
    (out / "processing_statistics.json").write_text(
        json.dumps(result["stats"], ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(result["stats"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
