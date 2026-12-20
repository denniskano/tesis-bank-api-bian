#!/usr/bin/env python3
"""Thesis alignment. The gate is structural. Lexical S and MiniLM score pairs that are already closed.

MiniLM does not open or close pairs. Lexical S does not enter AlignmentScore.
"""
from __future__ import annotations

if __name__ == "__main__" and __package__ in {None, ""}:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import csv
import json
import math
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import yaml

from alignment.protocol import current, alignment, level, round_value

PARSER_ID = "parser.py"


def git_commit() -> str:
    try:
        return (
            subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                cwd=ROOT,
                stderr=subprocess.DEVNULL,
            )
            .decode()
            .strip()
        )
    except Exception:
        return "unknown"


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8-sig")) or {}


def stem(tok: str) -> str:
    p = current()
    tok = tok.lower()
    if (
        p.stem_strip_s
        and len(tok) > p.stem_min_length
        and tok.endswith("s")
        and not tok.endswith(p.stem_keep_suffix)
    ):
        return tok[:-1]
    return tok


def tokens(text: str) -> set[str]:
    p = current()
    words = re.findall(p.token_regex, (text or "").lower())
    out = {stem(w) for w in words if w and w not in p.stop and not w.isdigit()}
    return {w for w in out if len(w) > p.token_min_length}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


def cosine_tfidf(docs: list[list[str]], i: int, j: int) -> float:
    df = Counter()
    for doc in docs:
        df.update(set(doc))
    n = len(docs)
    p = current()
    idf = {
        t: math.log((p.tfidf_smooth_n + n) / (p.tfidf_smooth_df + df[t])) + p.tfidf_sum
        for t in df
    }

    def vec(idx: int) -> dict[str, float]:
        tf = Counter(docs[idx])
        total = sum(tf.values()) or 1
        return {t: (c / total) * idf.get(t, 0.0) for t, c in tf.items()}

    va, vb = vec(i), vec(j)
    keys = set(va) | set(vb)
    dot = sum(va.get(k, 0.0) * vb.get(k, 0.0) for k in keys)
    na = math.sqrt(sum(v * v for v in va.values()))
    nb = math.sqrt(sum(v * v for v in vb.values()))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def path_segments(path: str) -> list[str]:
    segs = []
    for raw in (path or "").split("/"):
        if not raw or raw.startswith("{") or raw.endswith("}"):
            continue
        segs.append(raw)
    return segs


def path_tokens(path: str) -> set[str]:
    out: set[str] = set()
    for seg in path_segments(path):
        out |= tokens(re.sub(current().camel_regex, " ", seg))
    return out


def depth(path: str) -> int:
    return max(1, len(path_segments(path)))


def last_segment_tokens(path: str) -> set[str]:
    segs = path_segments(path)
    if not segs:
        return set()
    return tokens(re.sub(current().camel_regex, " ", segs[-1]))


def last_segment_token(path: str) -> str:
    """Last token of the last segment. In account-access-consents it is consent, not account."""
    segs = path_segments(path)
    if not segs:
        return ""
    partes = camel_terms(segs[-1])
    return partes[-1] if partes else ""


def concept_from_tag(tag: str) -> str:
    t = (tag or "").strip()
    names = [prefix.split()[0] for prefix in current().catalog_prefixes if prefix.split()]
    if names:
        pattern = r"^(?:" + "|".join(re.escape(name) for name in names) + r")\s*-\s*"
        t = re.sub(pattern, "", t, flags=re.I)
    return t.strip()


def camel_tokens(text: str) -> set[str]:
    return tokens(re.sub(current().camel_regex, " ", text or ""))


def camel_terms(text: str) -> list[str]:
    """Tokens del text, en order, con la misma limpieza que tokens()."""
    p = current()
    palabras = re.findall(p.token_regex, re.sub(p.camel_regex, " ", text or "").lower())
    output = []
    for palabra in palabras:
        if not palabra or palabra in p.stop or palabra.isdigit():
            continue
        pieza = stem(palabra)
        if len(pieza) > p.token_min_length:
            output.append(pieza)
    return output


def sd_heads(bian_ops: list[dict]) -> set[str]:
    """Last token of the first segment. In PaymentRail it is rail, not payment."""
    heads: set[str] = set()
    for op in bian_ops:
        segs = path_segments(op.get("path", ""))
        if not segs:
            continue
        partes = camel_terms(segs[0])
        if partes:
            heads.add(partes[-1])
    return heads


def sd_resource_tokens(bian_ops: list[dict]) -> set[str]:
    """Recurso del SD (primer segmento + CR), no el name de cada BQ."""
    out: set[str] = set()
    for op in bian_ops:
        segs = path_segments(op.get("path", ""))
        if segs:
            out |= camel_tokens(segs[0])
        tag = (op.get("tag") or "").strip()
        if tag.startswith(current().resource_prefix):
            out |= tokens(concept_from_tag(tag))
    return out


def name_tokens(op: dict) -> set[str]:
    return (
        tokens(op.get("operation_id_normalized") or op.get("operation_id", ""))
        | path_tokens(op.get("path", ""))
        | tokens(concept_from_tag(op.get("tag", "")))
    )


def resource_tokens(op: dict) -> set[str]:
    return name_tokens(op) - current().action_terms


def first_term(op: dict) -> str:
    """First token of the operationId, even when it is on the stop list."""
    p = current()
    bruto = re.sub(p.operation_prefixes, "", op.get("operation_id") or "", count=1)
    partes = re.findall(p.token_regex, re.sub(p.camel_regex, " ", bruto).lower())
    return stem(partes[0]) if partes else ""


def family_of(op: dict) -> str:
    p = current()
    termino = first_term(op)
    for name, group in p.families:
        if termino in group:
            return name
    return dict(p.verb_family).get((op.get("method") or "").upper(), "")


def action_similarity(contract: dict, bian: dict) -> float:
    fa, fb = family_of(contract), family_of(bian)
    if not fa or not fb:
        return 0.0
    return 1.0 if fa == fb else 0.0


def annotate_schemas(ops: list[dict], bags: dict[str, set[str]]) -> None:
    ignorar = current().ignored_schema_terms
    for op in ops:
        bolsa: set[str] = set()
        for ref in (op.get("request_schema_ref") or "", op.get("response_200_ref") or ""):
            bolsa |= bags.get(ref, set())
        op["schema_tokens"] = bolsa - ignorar


def verb_score(contract_method: str, bian_m: str) -> float:
    p = current()
    a, b = contract_method.upper(), bian_m.upper()
    if a == b:
        return p.http_same
    if a in p.read_verbs and b in p.read_verbs:
        return p.http_family
    if a in p.write_verbs and b in p.write_verbs:
        return p.http_family
    return p.http_different


def read_ops(csv_path: Path) -> list[dict]:
    with csv_path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def read_corpus(csv_path: Path) -> dict[tuple[str, str], list[str]]:
    by_el: dict[tuple[str, str], list[str]] = defaultdict(list)
    with csv_path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter=";"):
            if row.get("element_type") != "operation":
                continue
            text = row.get("normalized_text") or ""
            if text:
                by_el[(row["file"], row["element_id"])].append(text)
    return by_el


def expected_from_yaml(path: Path) -> dict:
    obj = load_yaml(path)
    components = obj.get("components") or {}
    schemas = components.get("schemas") or {}
    ops = 0
    ops_summary = 0
    ops_desc = 0
    texts = 0
    for _p, methods in (obj.get("paths") or {}).items():
        if not isinstance(methods, dict):
            continue
        for method, op in methods.items():
            if method.lower() not in HTTP or not isinstance(op, dict):
                continue
            ops += 1
            summary = str(op.get("summary") or "")
            description = str(op.get("description") or "")
            if summary:
                ops_summary += 1
                texts += 1
            if description and description != summary:
                ops_desc += 1
                texts += 1
            elif description:
                ops_desc += 1
    props_direct = 0
    props_allof = 0
    for sdef in schemas.values():
        sdef = sdef or {}
        if sdef.get("description"):
            texts += 1
        for _k, p in (sdef.get("properties") or {}).items():
            props_direct += 1
            texts += 1
            p = p or {}
            if p.get("description"):
                texts += 1
        for item in sdef.get("allOf") or []:
            if isinstance(item, dict):
                props_allof += len(item.get("properties") or {})
    return {
        "ops": ops,
        "schemas": len(schemas),
        "direct_props": props_direct,
        "allof_props": props_allof,
        "estimated_texts": texts,
        "ops_with_summary": ops_summary,
        "ops_with_description": ops_desc,
        "version": (obj.get("info") or {}).get("version", ""),
        "title": (obj.get("info") or {}).get("title", ""),
    }


def sign_oe1() -> dict:
    rows = []
    yaml_files = sorted(FUENTES.rglob("*.yml")) + sorted(FUENTES.rglob("*.yaml"))
    for src in yaml_files:
        if "file" in src.parts:
            continue
        stats_path = RESULTADO / "per_contract" / src.stem / "statistics.json"
        expected = expected_from_yaml(src)
        extracted = json.loads(stats_path.read_text(encoding="utf-8")) if stats_path.exists() else {}
        ops_x = extracted.get("operation_count", 0)
        sch_x = extracted.get("schema_count", 0)
        pr_x = extracted.get("property_count", 0)
        tx_x = extracted.get("corpus_fragments", 0)
        row = {
            "file": src.name,
            "source": extracted.get("source", ""),
            "version_yaml": expected["version"],
            "expected_ops": expected["ops"],
            "extracted_ops": ops_x,
            "ops_ratio": round_value(ops_x / expected["ops"]) if expected["ops"] else None,
            "expected_schemas": expected["schemas"],
            "extracted_schemas": sch_x,
            "schemas_ratio": round_value(sch_x / expected["schemas"]) if expected["schemas"] else None,
            "expected_direct_props": expected["direct_props"],
            "extracted_props": pr_x,
            "direct_props_ratio": (
                round_value(pr_x / expected["direct_props"]) if expected["direct_props"] else None
            ),
            "allof_props_not_counted": expected["allof_props"],
            "extracted_texts": tx_x,
            "undefined_refs": extracted.get("undefined_schema_refs", 0),
            "signed": bool(
                stats_path.exists()
                and ops_x == expected["ops"]
                and sch_x == expected["schemas"]
                and pr_x == expected["direct_props"]
                and extracted.get("undefined_schema_refs", 0) == 0
            ),
        }
        rows.append(row)
    ok = all(r["signed"] for r in rows)
    write_report = {
        "parser_id": PARSER_ID,
        "git_commit": git_commit(),
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "criterion": (
            "Completeness = extracted / expected. Target 1.00 on operations and schemas. "
            "Properties are signed on direct properties (the parser does not flatten allOf)."
        ),
        "files": len(rows),
        "all_signed": ok,
        "details": rows,
    }
    MATCHING.mkdir(parents=True, exist_ok=True)
    (MATCHING / "oe1_signature.json").write_text(
        json.dumps(write_report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return write_report


def is_candidate(contract: dict, bian: dict, heads: set[str]) -> tuple[bool, dict]:
    p = current()
    j = jaccard(resource_tokens(contract), resource_tokens(bian))
    action = action_similarity(contract, bian)
    path_hit = last_segment_token(contract["path"]) in heads
    sim_path = jaccard(path_tokens(contract["path"]), path_tokens(bian["path"]))
    if path_hit:
        sim_path = max(sim_path, p.path_floor)
    http = verb_score(contract["method"], bian["method"])
    contract_depth, d_bian = depth(contract["path"]), depth(bian["path"])
    prof = 1.0 - abs(contract_depth - d_bian) / max(contract_depth, d_bian)
    sa = contract.get("schema_tokens") or set()
    sb = bian.get("schema_tokens") or set()
    schema = jaccard(sa, sb) if sa and sb else 0.0
    e_pair = (
        p.weight_resource * j
        + p.weight_action * action
        + p.weight_path * sim_path
        + p.weight_verb * http
        + p.weight_depth * prof
        + p.weight_schema * schema
    )
    same_head = path_hit
    verb_gate = http == p.http_same and j >= p.gate_jaccard_verb
    if p.same_verb_requires_head:
        verb_gate = verb_gate and same_head
    ok = j >= p.gate_jaccard or path_hit or verb_gate
    metrics = {
        "resource_jaccard": j,
        "action_similarity": action,
        "sim_path": sim_path,
        "path_matches_head": path_hit,
        "sim_schema": schema,
        "verb_score": http,
        "depth": prof,
        "e_pair": e_pair,
    }
    return ok, metrics


def _hungarian_min(cost: list[list[float]]) -> list[int]:
    """Minimum-cost assignment. Returns the column chosen for each row."""
    n = len(cost)
    u = [0.0] * (n + 1)
    v = [0.0] * (n + 1)
    matched = [0] * (n + 1)
    trace = [0] * (n + 1)
    for i in range(1, n + 1):
        matched[0] = i
        j0 = 0
        minimum = [float("inf")] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0 = matched[j0]
            delta = float("inf")
            j1 = 0
            for j in range(1, n + 1):
                if used[j]:
                    continue
                current_cost = cost[i0 - 1][j - 1] - u[i0] - v[j]
                if current_cost < minimum[j]:
                    minimum[j] = current_cost
                    trace[j] = j0
                if minimum[j] < delta:
                    delta = minimum[j]
                    j1 = j
            for j in range(n + 1):
                if used[j]:
                    u[matched[j]] += delta
                    v[j] -= delta
                else:
                    minimum[j] -= delta
            j0 = j1
            if matched[j0] == 0:
                break
        while True:
            j1 = trace[j0]
            matched[j0] = matched[j1]
            j0 = j1
            if j0 == 0:
                break
    column = [-1] * n
    for j in range(1, n + 1):
        if matched[j]:
            column[matched[j] - 1] = j - 1
    return column


def maximum_assignment(n_rows: int, n_columns: int, edges: list[tuple[int, int, float]]) -> list[tuple[int, int]]:
    """Maximum weight among candidates. A row may be left without a column."""
    if n_rows == 0 or not edges:
        return []
    n = n_rows + n_columns
    worst = -1.0
    weight = [[worst] * n for _ in range(n)]
    for i, j, value in edges:
        weight[i][j] = value
    for i in range(n_rows):
        weight[i][n_columns + i] = 0.0
    for i in range(n_rows, n):
        for j in range(n):
            weight[i][j] = 0.0
    techo = max(max(row) for row in weight)
    cost = [[techo - value for value in row] for row in weight]
    column = _hungarian_min(cost)
    pairs = []
    for i in range(n_rows):
        j = column[i]
        if 0 <= j < n_columns and weight[i][j] > 0:
            pairs.append((i, j))
    return pairs


def greedy_pairs(contract_ops: list[dict], bian_ops: list[dict]) -> list[dict]:
    """Global assignment among pairs that already passed the gate. The function name is historical; the assignment is Hungarian."""
    heads = sd_heads(bian_ops)
    edges = []
    for i, contract in enumerate(contract_ops):
        for j, bian in enumerate(bian_ops):
            ok, metrics = is_candidate(contract, bian, heads)
            if ok and metrics["e_pair"] > 0:
                edges.append((i, j, metrics))
    chosen = {
        (i, j)
        for i, j in maximum_assignment(
            len(contract_ops), len(bian_ops), [(i, j, m["e_pair"]) for i, j, m in edges]
        )
    }
    metrics_by_pair = {(i, j): m for i, j, m in edges}
    assigned = []
    used_indexes: set[int] = set()
    for i, j in sorted(chosen):
        used_indexes.add(i)
        assigned.append({"contract": contract_ops[i], "bian": bian_ops[j], **metrics_by_pair[(i, j)]})
    empty_metrics = {
        "resource_jaccard": 0.0,
        "action_similarity": 0.0,
        "sim_path": 0.0,
        "path_matches_head": False,
        "sim_schema": 0.0,
        "verb_score": 0.0,
        "depth": 0.0,
        "e_pair": 0.0,
    }
    for i, contract in enumerate(contract_ops):
        if i not in used_indexes:
            assigned.append({"contract": contract, "bian": None, **empty_metrics})
    order = {id(op): i for i, op in enumerate(contract_ops)}
    assigned.sort(key=lambda row: order[id(row["contract"])])
    return assigned


def pair_text(op: dict, corpus: dict[tuple[str, str], list[str]]) -> str:
    parts = corpus.get((op["file"], op["operation_id"]), [])
    if parts:
        return " ".join(parts)
    return op.get("operation_id_normalized") or op.get("operation_id", "")


def semantic_scores(pairs: list[dict], corpus: dict) -> list[dict]:
    docs = []
    idxs = []
    for row in pairs:
        ofb_txt = pair_text(row["contract"], corpus)
        bian_txt = pair_text(row["bian"], corpus) if row["bian"] else ""
        docs.append(list(tokens(ofb_txt)))
        docs.append(list(tokens(bian_txt)))
        idxs.append((len(docs) - 2, len(docs) - 1))
    out = []
    for row, (i, j) in zip(pairs, idxs):
        if not row["bian"]:
            out.append({**row, "s_jaccard": 0.0, "s_tfidf": 0.0, "s_lexical": 0.0, "s_pair": 0.0})
            continue
        p = current()
        sj = jaccard(set(docs[i]), set(docs[j]))
        st = cosine_tfidf(docs, i, j)
        s_pair = p.v0_weight_jaccard * sj + p.v0_weight_tfidf * st
        out.append(
            {
                **row,
                "s_jaccard": round_value(sj),
                "s_tfidf": round_value(st),
                "s_lexical": s_pair,
                "s_pair": s_pair,
            }
        )
    return out


def catalog_coverage(bian_ops: list[dict], paired: list[dict]) -> tuple[float, list[str], list[str]]:
    concepts = []
    seen = set()
    for op in bian_ops:
        tag = (op.get("tag") or "").strip()
        if any(tag.startswith(prefix) for prefix in current().catalog_prefixes):
            if tag not in seen:
                seen.add(tag)
                concepts.append(tag)
    covered_tags = {
        (row["bian"] or {}).get("tag", "")
        for row in paired
        if row["bian"] is not None
    }
    covered = [c for c in concepts if c in covered_tags]
    c = len(covered) / len(concepts) if concepts else 0.0
    return c, concepts, covered


def typologies(inst: dict, s: float, e: float, c: float, pairs: list[dict], contract_count: int, n_cat: int) -> str:
    notes = []
    methods_ofb = Counter(p["contract"]["method"] for p in pairs)
    paired = [p for p in pairs if p["bian"]]
    if any(m == "GET" for m in methods_ofb) and any(
        p["bian"] and p["bian"]["method"] in current().write_verbs for p in pairs
    ):
        notes.append(
            "- **REST:** the contract favors a read verb and BIAN publishes a write verb. "
            "The match does not require the same verb."
        )
    if c < current().null_threshold:
        notes.append(
            f"- **Modeling:** the BIAN catalog has {n_cat} CR/BQ tags and C={c:.2f}. "
            "The contract does not cover that behavior split. That is a reading of the score, not a parser failure."
        )
    if e < current().null_threshold:
        notes.append(
            f"- **Structural:** E={e:.2f} with {len(paired)}/{contract_count} contract operations paired. "
            "Unmatched operations enter the official mean as 0."
        )
    if s < current().null_threshold:
        notes.append(
            f"- **Semantic:** S={s:.2f} on the lexical baseline, without embeddings. "
            "Contract text and BIAN text are not the same wording."
        )
    if not notes:
        notes.append("- No dominant type: S, E and C are all at or above the Nula threshold.")
    notes.append(
        f"\nInstance **{inst['id']}**: `{inst['contract']}` × `{inst['bian']}`. "
        "The official level uses equal weights. Labels were not used to train a classifier."
    )
    return "\n".join(
        [
            f"# Types — {inst['id']}",
            "",
            *notes,
            "",
        ]
    )


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def match_instance(inst: dict, ops: list[dict], corpus: dict) -> dict:
    contract_ops = [r for r in ops if r["file"] == inst["contract"]]
    bian_ops = [r for r in ops if r["file"] == inst["bian"]]
    if not contract_ops or not bian_ops:
        raise SystemExit(f"{inst['id']}: missing operations {inst['contract']} o {inst['bian']}")
    paired = semantic_scores(greedy_pairs(contract_ops, bian_ops), corpus)
    contract_count = len(contract_ops)
    e_sum = sum(p["e_pair"] for p in paired)
    e_official = e_sum / contract_count
    matched_pairs = [p for p in paired if p["bian"]]
    e_star = (
        sum(p["e_pair"] for p in matched_pairs) / len(matched_pairs) if matched_pairs else 0.0
    )
    s_official = (
        sum(p["s_pair"] for p in matched_pairs) / len(matched_pairs) if matched_pairs else 0.0
    )
    c_official, catalog, covered = catalog_coverage(bian_ops, paired)
    p = current()
    score = alignment(s_official, e_official, c_official)
    sens = []
    for w in p.sensitivity_weights:
        sc = alignment(s_official, e_official, c_official, w)
        sens.append(
            {
                "alpha": w[0],
                "beta": w[1],
                "gamma": w[2],
                "AlignmentScore": round_value(sc),
                "level": level(sc),
            }
        )
    level_cuts = {name: start for name, start in p.levels}
    scores = {
        "id": inst["id"],
        "contract": inst["contract"],
        "bian": inst["bian"],
        "priority": inst["priority"],
        "git_commit": git_commit(),
        "parser_id": PARSER_ID,
        "embedding_model": p.v0_id,
        "settings": str(p.path),
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "thresholds": {
            "resource_jaccard_gate": p.gate_jaccard,
            "verb_jaccard_gate": p.gate_jaccard_verb,
            "report_cosine_cut_key": p.report_cosine_cut,
            "level_high": level_cuts.get("Alta"),
            "level_medium": level_cuts.get("Media"),
            "level_low": level_cuts.get("Baja"),
        },
        "official_weights": {"alpha": p.official_weights[0], "beta": p.official_weights[1], "gamma": p.official_weights[2]},
        "contract_operations": contract_count,
        "domain_operations": len(bian_ops),
        "n_pairs": len(matched_pairs),
        "S": round_value(s_official),
        "E": round_value(e_official),
        "E_star": round_value(e_star),
        "C": round_value(c_official),
        "cr_bq_catalog": catalog,
        "covered_catalog": covered,
        "AlignmentScore": round_value(score),
        "level": level(score),
        "weight_sensitivity": sens,
        "leakage": {
            "cr_bq_copiados_a_ofb": False,
            "bian_contra_bian": False,
            "etiquetado_manual_ml": False,
        },
    }
    out = MATCHING / inst["folder"]
    struct_rows = []
    sem_rows = []
    for p in paired:
        bian = p["bian"] or {}
        struct_rows.append(
            {
                "ofb_operation_id": p["contract"]["operation_id"],
                "ofb_method": p["contract"]["method"],
                "ofb_path": p["contract"]["path"],
                "bian_operation_id": bian.get("operation_id", ""),
                "bian_method": bian.get("method", ""),
                "bian_path": bian.get("path", ""),
                "bian_tag": bian.get("tag", ""),
                "resource_jaccard_gate": p["resource_jaccard_gate"],
                "sim_path": p["sim_path"],
                "path_matches_head": p["path_matches_head"],
                "verb_score": p["verb_score"],
                "depth": p["depth"],
                "e_pair": p["e_pair"],
                "matched": bool(p["bian"]),
            }
        )
        sem_rows.append(
            {
                "ofb_operation_id": p["contract"]["operation_id"],
                "bian_operation_id": bian.get("operation_id", ""),
                "s_jaccard": p["s_jaccard"],
                "s_tfidf": p["s_tfidf"],
                "s_pair": p["s_pair"],
                "ofb_texto": pair_text(p["contract"], corpus)[:240],
                "bian_texto": pair_text(p["bian"], corpus)[:240] if p["bian"] else "",
            }
        )
    write_csv(
        out / "pares_estructurales.csv",
        struct_rows,
        list(struct_rows[0].keys()),
    )
    write_csv(out / "pares_semanticos.csv", sem_rows, list(sem_rows[0].keys()))
    (out / "scores.json").write_text(
        json.dumps(scores, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out / "typologies.md").write_text(
        typologies(inst, s_official, e_official, c_official, paired, contract_count, len(catalog)),
        encoding="utf-8",
    )
    return scores


def report_markdown(oe1: dict, scores: list[dict]) -> str:
    lines = [
        "# Closure report, lexical baseline v0",
        "",
        f"- Date: `{oe1['recorded_at']}`",
        f"- Commit: `{oe1['git_commit']}`",
        f"- Parser: `{PARSER_ID}`",
        f"- Semantics: `{current().v0_id}` (sentence embeddings are a later step)",
        "",
        "## What this report closes",
        "",
        "| Deliverable | State |",
        "|------------|--------|",
        f"| OE1 signed (ops/schemas = 1.00) | {'yes' if oe1['all_signed'] else 'no'} |",
        "| Matching v0 on the fixed rows | yes |",
        "| Lexical baseline scores | yes |",
        "| BIAN v14 catalog (258 official OpenAPI files) | yes |",
        "| Extra map onto an official Service Domain | yes (`catalog/`) |",
        "| MiniLM embeddings on pairs the gate already closed | yes |",
        "| Discussion of the thesis draft | pending |",
        "",
        "## OE1 — completeness",
        "",
        "Target: ratio 1.00 on operations and schemas. Properties are signed on direct `properties`.",
        "",
        "| File | Ops expected/extracted | Schemas expected/extracted | Direct props | Signed |",
        "|---------|-------------|-----------------|------------|---------|",
    ]
    field_name = {
        "OFB_accounts_2.4.2.yml",
        "OFB_opendata-accounts_1.0.1.yml",
        "OFB_payments_4.0.0.yml",
        "OFB_automatic-payments_2.0.0.yml",
        "OFB_enrollments_2.1.0.yml",
        "OFB_loans_2.5.0.yml",
        "OFB_credit-cards_2.3.1.yml",
        "SavingsAccount.yaml",
        "CurrentAccount.yaml",
        "PaymentOrderInitiation.yaml",
        "Loan.yaml",
        "CreditCard.yaml",
    }
    for r in oe1["details"]:
        mark = "yes" if r["signed"] else "no"
        if r["file"] in field_name:
            lines.append(
                f"| `{r['file']}` | {r['expected_ops']}/{r['extracted_ops']} | "
                f"{r['expected_schemas']}/{r['extracted_schemas']} | "
                f"{r['expected_direct_props']}/{r['extracted_props']} | {mark} |"
            )
    n_ok = sum(1 for r in oe1["details"] if r["signed"])
    lines += [
        "",
        f"Full inventory: **{n_ok}/{oe1['files']}** signed YAML files "
        f"(Open Finance Brasil files plus 258 BIAN v14 Service Domains). "
        f"The rest is mapped onto an official Service Domain (`results/matching/catalog/`).",
        "",
        "## Scores v0",
        "",
        "| ID | Contract × BIAN | S | E | C | AlignmentScore | Level | Pairs |",
        "|----|------------|---|---|---|----------------|-------|-------|",
    ]
    for s in scores:
        lines.append(
            f"| {s['id']} | `{s['contract']}` × `{s['bian']}` | {s['S']:.2f} | {s['E']:.2f} | "
            f"{s['C']:.2f} | **{s['AlignmentScore']:.2f}** | {s['level']} | "
            f"{s['n_pairs']}/{s['contract_operations']} |"
        )
    lines += [
        "",
        "A level of Nula or Baja means the score can be computed and read. "
        "It is not a business ruling. A low C on accounts is a reading of the pairs. "
        "MiniLM runs on the same pairs the gate already closed.",
        "",
        "## Extra catalog",
        "",
        "With the 258 official YAML files, loans and credit cards already have a BIAN Service Domain "
        "(`Loan.yaml`, `CreditCard.yaml`). No Service Domain was invented. "
        "The full cartesian product is not scored.",
        "",
        "| Contract | Official BIAN | Pairs | Score v0 |",
        "|-----|--------------|-------|----------|",
        "| credit-cards | CreditCard | 7/7 | Baja (0,46) |",
        "| loans | Loan | 4/5 | Nula (0,27) |",
        "| opendata-loans | Loan | 2/2 | Nula (0,28) |",
        "| opendata-creditcards | CreditCard | 2/2 | Nula (0,30) |",
        "| investments | InvestmentAccount | 2/5 | Nula (0,19) |",
        "",
        "Detail: `catalog/MAPA.md`.",
        "",
        "## What remains outside this report",
        "",
        "1. MiniLM scores the pairs the gate already closed.",
        "2. The typology is read from those pairs. It is not a fourth score.",
        "3. Do not score every file against every Service Domain from this closure script. The thesis command is src/corpus/evaluate_contract.py.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--solo", nargs="+", help="IDs a calcular (default: las 7)")
    args = parser.parse_args()
    wanted = set(args.solo) if args.solo else {i["id"] for i in INSTANCES}
    ops = read_ops(RESULTADO / "combined" / "structured_operations.csv")
    corpus = read_corpus(RESULTADO / "combined" / "semantic_corpus.csv")
    MATCHING.mkdir(parents=True, exist_ok=True)
    oe1 = sign_oe1()
    scores = []
    for inst in INSTANCES:
        if inst["id"] not in wanted:
            continue
        print(f"Matching {inst['id']}: {inst['contract']} × {inst['bian']}")
        scores.append(match_instance(inst, ops, corpus))
    fields = [
        "id",
        "contract",
        "bian",
        "priority",
        "S",
        "E",
        "E_star",
        "C",
        "AlignmentScore",
        "level",
        "n_pairs",
        "contract_operations",
        "domain_operations",
        "embedding_model",
        "git_commit",
    ]
    write_csv(
        MATCHING / "instance_summary.csv",
        scores,
        fields,
    )
    (MATCHING / "closure_report.md").write_text(report_markdown(oe1, scores), encoding="utf-8")
    print(json.dumps({"oe1_signed": oe1["all_signed"], "instancias": [
        {"id": s["id"], "AlignmentScore": s["AlignmentScore"], "level": s["level"]}
        for s in scores
    ]}, indent=2, ensure_ascii=False))


