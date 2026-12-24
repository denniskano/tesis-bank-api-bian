"""HTTP API. Evaluation runs in the worker, not in the request."""
from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

import redis
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from psycopg.types.json import Json
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from comun.db import connect

DATA = Path(os.environ.get("DATA_DIR", "/data"))
QUEUE = "evaluaciones"
ALLOWED = {".yaml", ".yml", ".json"}

app = FastAPI(title="OpenAPI alignment with BIAN", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def broker():
    return redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)


def active_model(conn) -> dict:
    row = conn.execute(
        "SELECT id, kind, weights, note FROM model_versions WHERE active = true ORDER BY created_at DESC LIMIT 1"
    ).fetchone()
    if row is None:
        raise HTTPException(503, "There is no active model version.")
    return row


class CorrectionIn(BaseModel):
    filename: str
    method: str
    path: str
    decision: str
    reviewer: str = Field(min_length=1)
    bian_operation_id: str | None = None
    comment: str = ""


@app.get("/health")
def health():
    with connect() as conn:
        conn.execute("SELECT 1")
    client = broker()
    client.ping()
    return {"ok": True, "worker_listo": client.get("worker:listo") == "1"}


@app.get("/models")
def models():
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, created_at, kind, note, active FROM model_versions ORDER BY created_at"
        ).fetchall()
    return {"models": rows}


@app.get("/evaluations")
def list_evaluations():
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, created_at, status, progress, model_version, error FROM evaluations ORDER BY created_at DESC LIMIT 30"
        ).fetchall()
    return {"evaluations": rows}


@app.get("/evaluations/{evaluation_id}")
def get_evaluation(evaluation_id: str):
    with connect() as conn:
        row = conn.execute("SELECT * FROM evaluations WHERE id = %s", (evaluation_id,)).fetchone()
        corrections = conn.execute(
            "SELECT * FROM corrections WHERE evaluation_id = %s ORDER BY created_at",
            (evaluation_id,),
        ).fetchall()
    if row is None:
        raise HTTPException(404, "Evaluation not found.")
    row["corrections"] = corrections
    return row


@app.post("/evaluations")
async def create_evaluation(
    files: list[UploadFile] | None = File(default=None),
    pasted: str = Form(default=""),
    pasted_name: str = Form(default="contrato-pegado.yaml"),
):
    evaluation_id = uuid.uuid4().hex
    folder = DATA / "uploads" / evaluation_id
    folder.mkdir(parents=True, exist_ok=True)
    saved = []
    for upload in files or []:
        name = Path(upload.filename or "contrato.yaml").name
        if Path(name).suffix.lower() not in ALLOWED:
            raise HTTPException(400, f"Unsupported extension: {name}")
        target = folder / name
        target.write_bytes(await upload.read())
        saved.append((name, str(target)))
    if pasted.strip():
        name = Path(pasted_name).name
        if Path(name).suffix.lower() not in ALLOWED:
            name = "contrato-pegado.yaml"
        target = folder / name
        target.write_text(pasted, encoding="utf-8")
        saved.append((name, str(target)))
    if not saved:
        raise HTTPException(400, "Load a file or paste a contract.")

    with connect() as conn:
        model = active_model(conn)
        conn.execute(
            "INSERT INTO evaluations (id, status, progress, model_version) VALUES (%s, 'pendiente', 'queued', %s)",
            (evaluation_id, model["id"]),
        )
        for name, path in saved:
            conn.execute(
                "INSERT INTO evaluation_files (evaluation_id, filename, path) VALUES (%s, %s, %s)",
                (evaluation_id, name, path),
            )
        conn.commit()
    broker().rpush(QUEUE, evaluation_id)
    return {"id": evaluation_id, "status": "pendiente", "model_version": model["id"]}


@app.post("/evaluations/{evaluation_id}/corrections")
def add_correction(evaluation_id: str, body: CorrectionIn):
    if body.decision not in {"aceptar", "rechazar", "reemplazar", "no_puedo_decirlo"}:
        raise HTTPException(400, "Unsupported decision.")
    with connect() as conn:
        evaluation = conn.execute("SELECT * FROM evaluations WHERE id = %s", (evaluation_id,)).fetchone()
        if evaluation is None or evaluation["status"] != "lista":
            raise HTTPException(409, "The evaluation is not ready yet.")
        features = None
        for file in (evaluation["result"] or {}).get("files") or []:
            if file["filename"] != body.filename:
                continue
            for op in file.get("operations") or []:
                if op["method"] == body.method.upper() and op["path"] == body.path and op.get("sugerencia"):
                    features = {
                        "s_minilm": op["sugerencia"].get("s_minilm"),
                        "e_pair": op["sugerencia"].get("e_pair"),
                        "s_lexical": op["sugerencia"].get("s_lexical"),
                    }
        correction_id = uuid.uuid4().hex
        conn.execute(
            """
            INSERT INTO corrections (
                id, evaluation_id, filename, method, path, decision,
                bian_operation_id, reviewer, comment, model_version, features
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                correction_id,
                evaluation_id,
                body.filename,
                body.method.upper(),
                body.path,
                body.decision,
                body.bian_operation_id,
                body.reviewer,
                body.comment,
                evaluation["model_version"],
                Json(features) if features else None,
            ),
        )
        conn.commit()
    return {"id": correction_id}


@app.post("/training")
def train_model():
    from nucleo.aprender import train

    with connect() as conn:
        rows = conn.execute(
            "SELECT decision, features FROM corrections WHERE decision IN ('aceptar', 'rechazar')"
        ).fetchall()
        run_id = uuid.uuid4().hex
        try:
            weights = train(rows)
        except ValueError as exc:
            conn.execute(
                "INSERT INTO training_runs (id, status, detail) VALUES (%s, 'omitido', %s)",
                (run_id, str(exc)),
            )
            conn.commit()
            raise HTTPException(409, str(exc)) from exc
        version = "ranker-" + run_id[:8]
        conn.execute("UPDATE model_versions SET active = false")
        conn.execute(
            "INSERT INTO model_versions (id, kind, weights, note, active) VALUES (%s, 'ranker', %s, %s, true)",
            (version, Json(weights), "Ranker trained from corrections. Protocol 2 does not change."),
        )
        conn.execute(
            "INSERT INTO training_runs (id, model_version, status, detail) VALUES (%s, %s, 'lista', %s)",
            (run_id, version, f"{weights['n']} corrections"),
        )
        conn.commit()
    return {"model_version": version, "weights": weights}
