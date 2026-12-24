"""PostgreSQL access shared by the API and the worker."""
from __future__ import annotations

import os

import psycopg
from psycopg.rows import dict_row


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)
