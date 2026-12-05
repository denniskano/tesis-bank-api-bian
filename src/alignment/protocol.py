"""Load config/protocol.yml. The score numbers do not live in the code."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
_CURRENT: Protocol | None = None


def _number(value) -> float:
    if isinstance(value, str) and "/" in value:
        numerator, denominator = value.split("/", 1)
        return float(numerator) / float(denominator)
    return float(value)


def _stem_of(tok: str, tokens: dict) -> str:
    tok = tok.lower()
    rule = tokens["stem"]
    if (
        rule["strip_trailing_s"]
        and len(tok) > int(rule["min_length"])
        and tok.endswith("s")
        and not tok.endswith(str(rule["keep_if_ends_with"]))
    ):
        return tok[:-1]
    return tok


def _sum_to_one(values: list[float], name: str, origin: Path) -> None:
    total = sum(values)
    if abs(total - 1.0) > 1e-9:
        raise SystemExit(f"{origin}: {name} sums to {total}, and it must sum to 1.")


@dataclass(frozen=True)
class Protocol:
    path: Path
    version: str
    decimals: int
    official_weights: tuple[float, float, float]
    sensitivity_weights: tuple[tuple[float, float, float], ...]
    levels: tuple[tuple[str, float], ...]
    null_label: str
    weight_resource: float
    weight_action: float
    weight_path: float
    weight_verb: float
    weight_depth: float
    weight_schema: float
    gate_jaccard: float
    gate_jaccard_verb: float
    same_verb_requires_head: bool
    path_floor: float
    action_terms: frozenset[str]
    families: tuple[tuple[str, frozenset[str]], ...]
    verb_family: tuple[tuple[str, str], ...]
    ignored_schema_terms: frozenset[str]
    use_v1: bool
    http_same: float
    http_family: float
    http_different: float
    read_verbs: frozenset[str]
    write_verbs: frozenset[str]
    stop: frozenset[str]
    token_min_length: int
    token_regex: str
    camel_regex: str
    stem_min_length: int
    stem_strip_s: bool
    stem_keep_suffix: str
    catalog_prefixes: tuple[str, ...]
    resource_prefix: str
    v0_id: str
    v0_weight_jaccard: float
    v0_weight_tfidf: float
    v1_model: str
    normalize_embeddings: bool
    cosine_cuts: tuple[float, ...]
    report_cosine_cut: float
    tfidf_smooth_n: float
    tfidf_smooth_df: float
    tfidf_sum: float
    verbs: frozenset[str]
    operation_prefixes: str
    preferred_response: str
    fallback_response: str
    separator_regex: str
    bian_raw: str
    bian_api: str
    map_stopwords: frozenset[str]
    map_min_length: int
    map_minimum_jaccard: float

    @property
    def null_threshold(self) -> float:
        return min(start for _nombre, start in self.levels)


def default_path() -> Path:
    return ROOT / "config" / "protocol.yml"


def sample_path() -> Path:
    return ROOT / "config" / "sample.yml"


def load(path: Path | None = None) -> Protocol:
    global _CURRENT
    origin = Path(path) if path else default_path()
    if not origin.is_file():
        raise SystemExit(f"Protocol file not found: {origin}")
    data = yaml.safe_load(origin.read_text(encoding="utf-8")) or {}
    alignment = data["alignment"]
    official = tuple(_number(alignment["official_weights"][k]) for k in ("S", "E", "C"))
    _sum_to_one(list(official), "official weights", origin)
    v0_weights = data["semantic"]["v0_weights"]
    _sum_to_one(
        [_number(v0_weights["jaccard"]), _number(v0_weights["tfidf"])],
        "lexical S weights",
        origin,
    )
    sensitivity = []
    for row in alignment["sensitivity_weights"]:
        weights = tuple(_number(row[k]) for k in ("S", "E", "C"))
        _sum_to_one(list(weights), "sensitivity weights", origin)
        sensitivity.append(weights)
    structural = data["structural"]
    weights_e = structural["weights"]
    resource, action, path_weight, verb, depth, schema = (
        _number(weights_e["resource"]),
        _number(weights_e["action"]),
        _number(weights_e["path"]),
        _number(weights_e["verb"]),
        _number(weights_e["depth"]),
        _number(weights_e["schema"]),
    )
    _sum_to_one([resource, action, path_weight, verb, depth, schema], "E weights", origin)
    levels = tuple(
        (row["name"], _number(row["start"]))
        for row in sorted(alignment["levels"], key=lambda row: -_number(row["start"]))
    )
    tokens = data["tokens"]
    families = tuple(
        (name, frozenset(_stem_of(t, tokens) for t in group))
        for name, group in structural["families"].items()
    )
    terms = frozenset(_stem_of(t, tokens) for t in structural["action_terms"])
    covered: set[str] = set()
    for _nombre, group in families:
        covered |= group
    if covered != terms:
        raise SystemExit(f"{origin}: action terms and families do not match.")
    family_names = {name for name, _grupo in families}
    for method, family in structural["verb_to_family"].items():
        if family not in family_names:
            raise SystemExit(f"{origin}: {method} points at family {family}, which does not exist.")
    semantic = data["semantic"]
    parser = data["parser"]
    bian = data["bian"]
    map = data["map"]
    http = structural["http"]
    _CURRENT = Protocol(
        path=origin.resolve(),
        version=str(data["version"]),
        decimals=int(data["decimals"]),
        official_weights=official,  # type: ignore[arg-type]
        sensitivity_weights=tuple(sensitivity),  # type: ignore[arg-type]
        levels=levels,
        null_label=str(alignment["below_last"]),
        weight_resource=resource,
        weight_action=action,
        weight_path=path_weight,
        weight_verb=verb,
        weight_depth=depth,
        weight_schema=schema,
        gate_jaccard=_number(structural["gate"]["resource_jaccard"]),
        gate_jaccard_verb=_number(structural["gate"]["same_verb_jaccard"]),
        same_verb_requires_head=bool(structural["gate"]["same_verb_requires_head"]),
        path_floor=_number(structural["path_floor_if_resource"]),
        action_terms=terms,
        families=families,
        verb_family=tuple(
            (method.upper(), family) for method, family in structural["verb_to_family"].items()
        ),
        ignored_schema_terms=frozenset(_stem_of(t, tokens) for t in structural["ignored_schema_terms"]),
        use_v1=bool(semantic["use_v1"]),
        http_same=_number(http["same_verb"]),
        http_family=_number(http["same_family"]),
        http_different=_number(http["different"]),
        read_verbs=frozenset(structural["read_verbs"]),
        write_verbs=frozenset(structural["write_verbs"]),
        stop=frozenset(tokens["stop"]),
        token_min_length=int(tokens["min_length"]),
        token_regex=str(tokens["pattern"]),
        camel_regex=str(tokens["camel"]),
        stem_min_length=int(tokens["stem"]["min_length"]),
        stem_strip_s=bool(tokens["stem"]["strip_trailing_s"]),
        stem_keep_suffix=str(tokens["stem"]["keep_if_ends_with"]),
        catalog_prefixes=tuple(data["catalog"]["prefixes"]),
        resource_prefix=str(data["catalog"]["resource_from"]),
        v0_id=str(semantic["v0"]),
        v0_weight_jaccard=_number(semantic["v0_weights"]["jaccard"]),
        v0_weight_tfidf=_number(semantic["v0_weights"]["tfidf"]),
        v1_model=str(semantic["v1_model"]),
        normalize_embeddings=bool(semantic["normalize_embeddings"]),
        cosine_cuts=tuple(_number(v) for v in semantic["cosine_cuts"]),
        report_cosine_cut=_number(semantic["report_cut"]),
        tfidf_smooth_n=float(semantic["tfidf"]["smooth_n"]),
        tfidf_smooth_df=float(semantic["tfidf"]["smooth_df"]),
        tfidf_sum=_number(semantic["tfidf"]["sum"]),
        verbs=frozenset(parser["verbs"]),
        operation_prefixes=str(parser["operation_prefixes"]),
        preferred_response=str(parser["preferred_response"]),
        fallback_response=str(parser["fallback_response"]),
        separator_regex=str(parser["separators"]),
        bian_raw=str(bian["raw_url"]),
        bian_api=str(bian["api_url"]),
        map_stopwords=frozenset(map["stop"]),
        map_min_length=int(map["min_length"]),
        map_minimum_jaccard=_number(map["minimum_jaccard"]),
    )
    return _CURRENT


def current() -> Protocol:
    if _CURRENT is None:
        load()
    return _CURRENT  # type: ignore[return-value]


def load_sample(path: Path | None = None) -> dict:
    origin = Path(path) if path else sample_path()
    if not origin.is_file():
        raise SystemExit(f"Sample file not found: {origin}")
    data = yaml.safe_load(origin.read_text(encoding="utf-8")) or {}
    if not data.get("instances"):
        raise SystemExit(f"{origin}: the instance list is missing.")
    return data


def level(score: float, proto: Protocol | None = None) -> str:
    p = proto or current()
    for name, start in p.levels:
        if score >= start:
            return name
    return p.null_label


def alignment(s: float, e: float, c: float, weights=None, proto: Protocol | None = None) -> float:
    p = proto or current()
    alpha, beta, gamma = p.official_weights if weights is None else weights
    return alpha * s + beta * e + gamma * c


def round_value(value: float, proto: Protocol | None = None) -> float:
    p = proto or current()
    return round(value, p.decimals)
