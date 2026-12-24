"""Claim evaluations from Redis and score them with the thesis core."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import redis
from psycopg.types.json import Json

from comun.db import connect
from nucleo.aprender import aplicar
from nucleo.evaluar import evaluar

QUEUE = "evaluaciones"


def broker():
    return redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)


def set_status(evaluation_id: str, status: str, progress: str, error: str | None = None, result: dict | None = None):
    with connect() as conn:
        conn.execute(
            "UPDATE evaluations SET status = %s, progress = %s, error = %s, result = COALESCE(%s::jsonb, result) WHERE id = %s",
            (status, progress, error, Json(result) if result is not None else None, evaluation_id),
        )
        conn.commit()


def process(evaluation_id: str) -> None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM evaluations WHERE id = %s", (evaluation_id,)).fetchone()
        files = conn.execute(
            "SELECT filename, path FROM evaluation_files WHERE evaluation_id = %s ORDER BY filename",
            (evaluation_id,),
        ).fetchall()
        model = conn.execute(
            "SELECT id, kind, weights FROM model_versions WHERE id = %s",
            (row["model_version"],),
        ).fetchone()
    if row is None:
        return
    set_status(evaluation_id, "corriendo", "loading the BIAN reference")

    def progress(text: str) -> None:
        set_status(evaluation_id, "corriendo", text)

    try:
        result = evaluar([Path(item["path"]) for item in files], progress=progress)
        weights = model["weights"] if model and model["kind"] == "ranker" else None
        if isinstance(weights, str):
            weights = json.loads(weights)
        result = aplicar(result, weights)
        result["model_version"] = row["model_version"]
        set_status(evaluation_id, "lista", "ready", result=result)
    except Exception as exc:
        set_status(evaluation_id, "error", "error", error=str(exc))


def warm() -> None:
    from alignment.semantic import load_model
    from nucleo.evaluar import reference

    client = broker()
    client.delete("worker:listo")
    print("preparando la referencia BIAN", flush=True)
    reference(progress=lambda text: print(text, flush=True))
    print("cargando MiniLM", flush=True)
    load_model()
    client.set("worker:listo", "1")
    print("worker listo", flush=True)


def main() -> None:
    warm()
    client = broker()
    while True:
        item = client.blpop(QUEUE, timeout=5)
        if not item:
            continue
        process(item[1])
        time.sleep(0.05)


if __name__ == "__main__":
    main()
