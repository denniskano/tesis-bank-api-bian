CREATE TABLE IF NOT EXISTS model_versions (
    id TEXT PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    kind TEXT NOT NULL,
    weights JSONB,
    note TEXT NOT NULL,
    active BOOLEAN NOT NULL DEFAULT false
);

CREATE TABLE IF NOT EXISTS evaluations (
    id TEXT PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    status TEXT NOT NULL,
    progress TEXT NOT NULL DEFAULT '',
    model_version TEXT NOT NULL REFERENCES model_versions(id),
    error TEXT,
    result JSONB
);

CREATE TABLE IF NOT EXISTS evaluation_files (
    evaluation_id TEXT NOT NULL REFERENCES evaluations(id),
    filename TEXT NOT NULL,
    path TEXT NOT NULL,
    PRIMARY KEY (evaluation_id, filename)
);

CREATE TABLE IF NOT EXISTS corrections (
    id TEXT PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    evaluation_id TEXT NOT NULL REFERENCES evaluations(id),
    filename TEXT NOT NULL,
    method TEXT NOT NULL,
    path TEXT NOT NULL,
    decision TEXT NOT NULL,
    bian_operation_id TEXT,
    reviewer TEXT NOT NULL,
    comment TEXT NOT NULL DEFAULT '',
    model_version TEXT NOT NULL,
    features JSONB
);

CREATE TABLE IF NOT EXISTS training_runs (
    id TEXT PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    model_version TEXT,
    status TEXT NOT NULL,
    detail TEXT NOT NULL
);

INSERT INTO model_versions (id, kind, weights, note, active)
VALUES (
    'protocolo-2',
    'protocolo',
    NULL,
    'Protocolo 2 de la tesis. No hay ranker aprendido.',
    true
)
ON CONFLICT (id) DO NOTHING;
