"""Explain a protocol 2 map. Does not change AlignmentScore."""
from __future__ import annotations

from pathlib import Path

COMPONENTS = (
    ("resource", "resource_jaccard", "Resource tokens", "weight_resource"),
    ("action", "action_similarity", "Action family", "weight_action"),
    ("path", "sim_path", "Path", "weight_path"),
    ("verb", "verb_score", "HTTP verb", "weight_verb"),
    ("depth", "depth", "Depth", "weight_depth"),
    ("schema", "sim_schema", "Schema tokens", "weight_schema"),
)

SEMANTICS_UNPAIRED = "Not computed. MiniLM runs only on pairs that passed the gate and won the assignment."


def _core():
    from alignment.matching import (
        annotate_schemas,
        first_term,
        is_candidate,
        jaccard,
        last_segment_token,
        pair_text,
        path_tokens,
        resource_tokens,
        sd_heads,
    )
    from alignment.protocol import current, round_value
    from run_corpus import text_index

    return (
        annotate_schemas,
        first_term,
        is_candidate,
        jaccard,
        last_segment_token,
        pair_text,
        path_tokens,
        resource_tokens,
        sd_heads,
        current,
        round_value,
        text_index,
    )


def _domain_id(reported_name: str, signed: list[dict]) -> str | None:
    for row in signed:
        if Path(row["file"]).name == reported_name:
            return row["file"]
    return None


def _truncated(text: str):
    try:
        from alignment import semantic

        model = semantic._MODEL
        if model is None:
            return None
        if not text:
            return False
        ids = model.tokenizer(text, truncation=False, add_special_tokens=True)["input_ids"]
        return len(ids) > int(model.max_seq_length)
    except Exception:
        return None


def _text_source(op: dict, corpus: dict) -> str:
    parts = corpus.get((op.get("file"), op.get("operation_id")), [])
    if not parts:
        return "operationId, because summary and description were empty"
    has_summary = bool((op.get("summary") or "").strip())
    has_description = bool((op.get("description") or "").strip())
    if has_summary and has_description and (op.get("description") or "") != (op.get("summary") or ""):
        return "summary and description, normalized"
    if has_summary:
        return "summary, normalized"
    if has_description:
        return "description, normalized"
    return "normalized operation text"


def _components(metrics: dict, round_value, current, path_meta: dict) -> list[dict]:
    rows = []
    for key, field, label, weight_name in COMPONENTS:
        value = float(metrics.get(field) or 0.0)
        weight = float(getattr(current, weight_name))
        row = {
            "key": key,
            "label": label,
            "value": round_value(value),
            "weight": weight,
            "contribution": round_value(value * weight),
        }
        if key == "path":
            row.update(path_meta)
        rows.append(row)
    return rows


def _path_meta(contract: dict, bian: dict, metrics: dict, current, round_value, jaccard, path_tokens) -> dict:
    raw = jaccard(path_tokens(contract["path"]), path_tokens(bian["path"]))
    used = float(metrics.get("sim_path") or 0.0)
    floor_applied = bool(metrics.get("path_matches_head")) and used > raw + 1e-12
    return {
        "raw_value": round_value(raw),
        "floor": current.path_floor,
        "floor_applied": floor_applied,
    }


def _gate(contract: dict, bian: dict, heads: set[str], metrics: dict, current, round_value, last_segment_token) -> dict:
    resource = float(metrics.get("resource_jaccard") or 0.0)
    verb = float(metrics.get("verb_score") or 0.0)
    head_pass = bool(metrics.get("path_matches_head"))
    resource_pass = resource >= current.gate_jaccard
    same_verb = verb == current.http_same
    verb_jaccard_pass = resource >= current.gate_jaccard_verb
    verb_pass = same_verb and verb_jaccard_pass
    if current.same_verb_requires_head:
        verb_pass = verb_pass and head_pass
    return {
        "resource_jaccard": round_value(resource),
        "resource_threshold": current.gate_jaccard,
        "resource_pass": resource_pass,
        "head": sorted(heads),
        "last_token": last_segment_token(contract.get("path") or ""),
        "head_pass": head_pass,
        "verb_score": round_value(verb),
        "same_verb": same_verb,
        "verb_jaccard_threshold": current.gate_jaccard_verb,
        "verb_jaccard_pass": verb_jaccard_pass,
        "same_verb_requires_head": bool(current.same_verb_requires_head),
        "verb_pass": verb_pass,
        "opened": resource_pass or head_pass or verb_pass,
        "compared_with": {
            "operation_id": bian.get("operation_id") or "",
            "method": bian.get("method") or "",
            "path": bian.get("path") or "",
        },
    }


def _op_ref(op: dict) -> dict:
    return {
        "operation_id": op.get("operation_id") or "",
        "method": op.get("method") or "",
        "path": op.get("path") or "",
    }


def _unavailable(operations: list[dict], reason: str, outcome: str) -> None:
    for row in operations:
        row["razon"] = reason
        row["explicacion"] = {
            "outcome": outcome,
            "structure": None,
            "semantics": {"computed": False, "note": reason},
        }


def _owner(assigned: dict, bian: dict):
    owner = assigned.get((bian.get("method"), bian.get("path")))
    if owner is None:
        return None
    return {"method": owner[0], "path": owner[1]}


def explicar_archivo(parsed: dict, reported: dict | None, cache: dict, signed: list[dict], operations: list[dict]) -> None:
    """Attach structure and semantics to each operation row. Official pairs stay unchanged."""
    if not operations:
        return
    if not reported:
        _unavailable(
            operations,
            "No domain opened a pair for this contract, so no evidence is available.",
            "no_domain",
        )
        return
    (
        annotate_schemas,
        first_term,
        is_candidate,
        jaccard,
        last_segment_token,
        pair_text,
        path_tokens,
        resource_tokens,
        sd_heads,
        load_protocol,
        round_value,
        text_index,
    ) = _core()
    current = load_protocol()
    domain_id = _domain_id(reported.get("bian") or "", signed)
    contract_id = parsed.get("file") or (parsed.get("operations") or [{}])[0].get("file")
    if not domain_id or domain_id not in cache or not contract_id or contract_id not in cache:
        contract_id = next((op.get("file") for op in parsed.get("operations") or [] if op.get("file")), None)
    if not domain_id or domain_id not in cache or not contract_id or contract_id not in cache:
        _unavailable(
            operations,
            "The reported domain could not be reopened for explanation. The official score is unchanged.",
            "unavailable",
        )
        return

    contract_ops = cache[contract_id]["operations"]
    bian_ops = cache[domain_id]["operations"]
    annotate_schemas(contract_ops, cache[contract_id].get("bags") or {})
    annotate_schemas(bian_ops, cache[domain_id].get("bags") or {})
    corpus = {}
    corpus.update(text_index(cache[contract_id]))
    corpus.update(text_index(cache[domain_id]))
    heads = sd_heads(bian_ops)
    by_contract = {(op["method"], op["path"]): op for op in contract_ops}
    by_bian = {(op["method"], op["path"]): op for op in bian_ops}
    assigned = {}
    for pair in reported.get("pairs") or []:
        assigned[(pair["bian_method"], pair["bian_path"])] = (pair["method"], pair["path"])

    weights = {
        "resource": current.weight_resource,
        "action": current.weight_action,
        "path": current.weight_path,
        "verb": current.weight_verb,
        "depth": current.weight_depth,
        "schema": current.weight_schema,
    }

    for row in operations:
        contract = by_contract.get((row["method"], row["path"]))
        if contract is None:
            row["razon"] = "This operation was not found in the signed contract, so no evidence is available."
            row["explicacion"] = {
                "outcome": "unavailable",
                "structure": None,
                "semantics": {"computed": False, "note": row["razon"]},
            }
            continue
        pair = None
        if row.get("sugerencia"):
            pair = next(
                (
                    item
                    for item in reported.get("pairs") or []
                    if item["method"] == row["method"] and item["path"] == row["path"]
                ),
                None,
            )
        scored = []
        for bian in bian_ops:
            ok, metrics = is_candidate(contract, bian, heads)
            scored.append((bian, ok, metrics))

        contract_tokens = sorted(resource_tokens(contract))
        last_token = last_segment_token(contract.get("path") or "")

        if pair:
            bian = by_bian.get((pair["bian_method"], pair["bian_path"]))
            metrics = next((item[2] for item in scored if item[0] is bian), None)
            if bian is None or metrics is None:
                row["razon"] = "The official pair could not be reopened for explanation. The official score is unchanged."
                row["explicacion"] = {
                    "outcome": "unavailable",
                    "structure": None,
                    "semantics": {"computed": False, "note": row["razon"]},
                }
                continue
            gate = _gate(contract, bian, heads, metrics, current, round_value, last_segment_token)
            path_meta = _path_meta(contract, bian, metrics, current, round_value, jaccard, path_tokens)
            runners = []
            for other, ok, other_metrics in scored:
                if not ok or other is bian or float(other_metrics["e_pair"]) <= 0:
                    continue
                runners.append(
                    {
                        **_op_ref(other),
                        "e_pair": round_value(other_metrics["e_pair"]),
                        "assigned_to": _owner(assigned, other),
                    }
                )
            runners.sort(key=lambda item: item["e_pair"], reverse=True)
            gate_passers = 1 + len(runners)
            chosen_e = float(pair.get("e_pair") or metrics["e_pair"])
            margin = round_value(chosen_e - float(runners[0]["e_pair"])) if runners else None
            contract_text = pair_text(contract, corpus)
            bian_text = pair_text(bian, corpus)
            bian_tokens = sorted(resource_tokens(bian))
            row["razon"] = (
                "Paired by structure. The gate opened in this domain, and this BIAN operation "
                "won the assignment on E. MiniLM scored the pair afterwards and did not choose it."
            )
            row["explicacion"] = {
                "outcome": "paired",
                "weights": weights,
                "structure": {
                    "e_pair": pair.get("e_pair"),
                    "components": _components(metrics, round_value, current, path_meta),
                    "contract_tokens": contract_tokens,
                    "bian_tokens": bian_tokens,
                    "shared_tokens": sorted(set(contract_tokens) & set(bian_tokens)),
                    "bian_tag": bian.get("tag") or "",
                    "action_term": first_term(bian),
                    "opened_by": [
                        name
                        for name, flag in (
                            ("resource", gate["resource_pass"]),
                            ("head", gate["head_pass"]),
                            ("same_verb", gate["verb_pass"]),
                        )
                        if flag
                    ],
                    "gate": gate,
                    "runners_up": runners[:3],
                    "runner_margin": margin,
                    "gate_passers": gate_passers,
                    "domain_operations": len(bian_ops),
                },
                "semantics": {
                    "computed": True,
                    "s_minilm": pair.get("s_minilm"),
                    "s_lexical": pair.get("s_lexical"),
                    "contract_text": contract_text,
                    "bian_text": bian_text,
                    "contract_source": _text_source(contract, corpus),
                    "bian_source": _text_source(bian, corpus),
                    "contract_truncated": _truncated(contract_text),
                    "bian_truncated": _truncated(bian_text),
                },
            }
            continue

        passing = [
            (bian, metrics)
            for bian, ok, metrics in scored
            if ok and float(metrics["e_pair"]) > 0
        ]
        zero = [bian for bian, ok, metrics in scored if ok and float(metrics["e_pair"]) <= 0]
        contract_text = pair_text(contract, corpus)
        unpaired_semantics = {
            "computed": False,
            "note": SEMANTICS_UNPAIRED,
            "contract_text": contract_text,
            "contract_source": _text_source(contract, corpus),
        }
        if passing:
            taken = []
            for bian, metrics in sorted(passing, key=lambda item: item[1]["e_pair"], reverse=True):
                taken.append(
                    {
                        **_op_ref(bian),
                        "e_pair": round_value(metrics["e_pair"]),
                        "assigned_to": _owner(assigned, bian),
                    }
                )
            row["razon"] = (
                "No structural pair. "
                + str(len(passing))
                + " BIAN operation(s) passed the gate, but each was assigned to another contract operation. "
                "MiniLM was not run."
            )
            row["explicacion"] = {
                "outcome": "assignment_lost",
                "weights": weights,
                "structure": None,
                "semantics": unpaired_semantics,
                "candidates": taken[:5],
            }
            continue

        ranked = sorted(scored, key=lambda item: float(item[2]["resource_jaccard"]), reverse=True)
        top = float(ranked[0][2]["resource_jaccard"]) if ranked else 0.0
        tied = [item for item in ranked if abs(float(item[2]["resource_jaccard"]) - top) < 1e-12]
        same_verb_tied = [item for item in tied if float(item[2].get("verb_score") or 0.0) == current.http_same]
        other_tied = [item for item in tied if item not in same_verb_tied]
        examples = []
        for bian, ok, metrics in (same_verb_tied + other_tied)[:5]:
            bian_tokens = sorted(resource_tokens(bian))
            examples.append(
                {
                    **_op_ref(bian),
                    "resource_jaccard": round_value(metrics["resource_jaccard"]),
                    "shared_tokens": sorted(set(contract_tokens) & set(bian_tokens)),
                    "bian_tokens": bian_tokens,
                    "same_verb": float(metrics.get("verb_score") or 0.0) == current.http_same,
                    "gate_opened": bool(ok),
                    "gate": _gate(contract, bian, heads, metrics, current, round_value, last_segment_token),
                }
            )
        diagnostic = {
            "last_token": last_token,
            "heads": sorted(heads),
            "head_pass": last_token in heads,
            "contract_tokens": contract_tokens,
            "resource_threshold": current.gate_jaccard,
            "verb_jaccard_threshold": current.gate_jaccard_verb,
            "top_resource_jaccard": round_value(top),
            "tie_count": len(tied),
            "same_verb_tie_count": len(same_verb_tied),
            "same_verb_requires_head": bool(current.same_verb_requires_head),
            "examples": examples,
        }
        if zero and not passing:
            outcome = "zero_e"
            reason = (
                "No structural pair. A candidate passed the gate, but E was 0, so the assignment excluded it. "
                "MiniLM was not run."
            )
        else:
            outcome = "no_gate"
            reason = (
                "No structural pair. No operation in "
                + str(reported.get("bian") or "the reported domain")
                + " passed the gate for this contract operation. MiniLM was not run."
            )
        row["razon"] = reason
        row["explicacion"] = {
            "outcome": outcome,
            "weights": weights,
            "structure": None,
            "semantics": unpaired_semantics,
            "diagnostic": diagnostic,
            "candidates": examples,
        }
