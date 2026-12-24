"""Wrap the thesis scorer. Protocol 2 stays the official score."""
from __future__ import annotations

import hashlib
import os
import pickle
import sys
from pathlib import Path

TESIS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TESIS / "src"))
sys.path.insert(0, str(TESIS / "src" / "corpus"))

def _core():
    import run_corpus as corpus
    from evaluate_contract import evaluate_file, reference_files
    from run_corpus import load

    return corpus, evaluate_file, reference_files, load


_REFERENCE: dict | None = None


def _cache_path() -> Path:
    return Path(os.environ.get("DATA_DIR", "/data")) / "cache" / "bian-referencia.pkl"


def _fingerprint(paths: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in paths:
        stat = path.stat()
        digest.update(f"{path.name}:{stat.st_size}:{stat.st_mtime_ns}\n".encode())
    for extra in (
        Path("/tesis/config/protocol.yml"),
        Path("/tesis/config/process.yml"),
        Path("/tesis/src/alignment/parser.py"),
        Path("/tesis/src/corpus/run_corpus.py"),
    ):
        if extra.is_file():
            digest.update(extra.read_bytes())
    return digest.hexdigest()


def reference(progress=None) -> dict:
    global _REFERENCE
    if _REFERENCE is not None:
        return _REFERENCE
    corpus, _evaluate_file, reference_files, load = _core()
    corpus.prepare()
    paths = reference_files()
    fingerprint = _fingerprint(paths)
    cached = _cache_path()
    if cached.is_file():
        try:
            payload = pickle.loads(cached.read_bytes())
        except Exception:
            payload = None
        if payload and payload.get("fingerprint") == fingerprint:
            if progress:
                progress("BIAN reference already signed")
            _REFERENCE = {"cache": payload["cache"], "signed": payload["signed"]}
            return _REFERENCE
    cache: dict[str, dict] = {}
    signed = []
    total = len(paths)
    for index, path in enumerate(paths, start=1):
        if progress and (index == 1 or index == total or index % 20 == 0):
            progress(f"signing BIAN {index}/{total}")
        row, result = load(path)
        if result is not None:
            cache[row["file"]] = result
        if row.get("signed"):
            signed.append(row)
    _REFERENCE = {"cache": cache, "signed": signed}
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_bytes(
        pickle.dumps(
            {"fingerprint": fingerprint, "cache": cache, "signed": signed},
            protocol=pickle.HIGHEST_PROTOCOL,
        )
    )
    return _REFERENCE


def mapa_de_operaciones(parsed: dict, reported: dict | None) -> list[dict]:
    paired = {}
    if reported:
        for pair in reported.get("pairs") or []:
            paired[(pair["method"], pair["path"])] = pair
    rows = []
    for op in parsed.get("operations") or []:
        key = (op["method"], op["path"])
        pair = paired.get(key)
        rows.append(
            {
                "method": op["method"],
                "path": op["path"],
                "operation_id": op.get("operation_id") or "",
                "summary": op.get("summary") or "",
                "estado": "alineada" if pair else "no_alineada",
                "sugerencia": None
                if pair is None
                else {
                    "bian_operation_id": pair["bian_operation_id"],
                    "bian_method": pair["bian_method"],
                    "bian_path": pair["bian_path"],
                    "e_pair": pair["e_pair"],
                    "s_lexical": pair["s_lexical"],
                    "s_minilm": pair["s_minilm"],
                },
                "razon": (
                    "The protocol 2 gate closed this pair."
                    if pair
                    else "No operation in the reported domain opened a pair with this operation."
                ),
            }
        )
    return rows


def evaluar(paths: list[Path], progress=None) -> dict:
    _corpus, evaluate_file, _reference_files, load = _core()
    ref = reference(progress)
    cache = dict(ref["cache"])
    files = []
    for index, path in enumerate(paths, start=1):
        if progress:
            progress(f"file {index}/{len(paths)}")
        row, parsed = load(path)
        if parsed is not None:
            cache[row["file"]] = parsed
        evaluated = evaluate_file(row, cache, ref["signed"], requested=False)
        reported = evaluated["reported"][0] if evaluated.get("reported") else None
        operations = []
        if parsed is not None and evaluated.get("signed"):
            operations = mapa_de_operaciones(parsed, reported)
            from nucleo.explicar import explicar_archivo

            explicar_archivo(parsed, reported, cache, ref["signed"], operations)
        files.append(
            {
                "filename": path.name,
                "file": row.get("file"),
                "signed": bool(evaluated.get("signed")),
                "note": evaluated.get("note") or "",
                "title": evaluated.get("title") or "",
                "operation_count": evaluated.get("operation_count") or 0,
                "domains_with_a_pair": evaluated.get("domains_with_a_pair") or 0,
                "reported": [
                    {k: v for k, v in item.items() if k != "pairs"}
                    for item in evaluated.get("reported") or []
                ],
                "runners_up": evaluated.get("runners_up") or [],
                "operations": operations,
                "pairs": (reported or {}).get("pairs") or [],
            }
        )
    return {
        "protocol": "2",
        "score_oficial": "AlignmentScore = (S+E+C)/3. The reported domain is the one with the highest E.",
        "aviso": "The score is not a business verdict. The map shows which operations opened a pair.",
        "files": files,
    }
