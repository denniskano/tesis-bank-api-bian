"""Read config/process.yml and load the protocol that file names."""
from __future__ import annotations

from pathlib import Path

import yaml

TESIS = Path(__file__).resolve().parents[1]


def start(path: Path | None = None) -> dict:
    from alignment.protocol import load

    origin = path or (TESIS / "config" / "process.yml")
    if not origin.is_file():
        raise SystemExit(f"Process configuration not found: {origin}")
    data = yaml.safe_load(origin.read_text(encoding="utf-8")) or {}
    protocol = Path(data["protocol"])
    if not protocol.is_absolute():
        protocol = (TESIS / protocol).resolve()
    load(protocol)
    data["_path"] = str(origin.resolve())
    data["_protocol"] = str(protocol)
    return data


def bian_dir(cfg: dict) -> Path:
    return TESIS / "corpus" / cfg["bian"]["folder"]


def output_dir(cfg: dict) -> Path:
    return TESIS / cfg["output"]
