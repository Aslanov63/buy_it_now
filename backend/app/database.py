import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()
url = os.getenv("DATABASE_URL")
storage_key = (
    os.getenv("SUPABASE_SECRET_KEY")
    or os.getenv("SUPABASE_KEY")
    or os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
)
if (storage_key or os.getenv("SUPABASE_URL")) and not (url or "").startswith(
    ("postgresql://", "postgresql+psycopg://")
):
    raise RuntimeError(
        "Supabase requires a PostgreSQL DATABASE_URL. SQLite fallback disabled."
    )
demo = os.getenv("SEED_DEMO") == "1"
url = url or ("sqlite:///./market.db" if demo else "sqlite:///./market-empty.db")
local = url.startswith("sqlite:///")
demo = local and demo


class Database:
    def __init__(self, connection):
        self.connection = connection

    def execute(self, sql, params=()):
        # SQL templates use ? only for bound parameters.
        if not local:
            sql = sql.replace("?", "%s")
        else:
            params = tuple(
                value.isoformat(" ") if isinstance(value, datetime) else value
                for value in params
            )
        return self.connection.execute(sql, params)

    def one(self, sql, params=()):
        return self.execute(sql, params).fetchone()

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()


@contextmanager
def connect():
    if local:
        conn = sqlite3.connect(url.removeprefix("sqlite:///"), check_same_thread=False)
        conn.row_factory = lambda cur, row: dict(
            zip((x[0] for x in cur.description), row)
        )
        conn.execute("PRAGMA foreign_keys=ON")
    else:
        conn = psycopg.connect(
            url.replace("postgresql+psycopg://", "postgresql://"),
            row_factory=dict_row,
            connect_timeout=8,
            prepare_threshold=None,
        )
    try:
        yield Database(conn)
    finally:
        conn.close()


def init_local():
    if local:
        with connect() as s:
            s.connection.executescript(
                Path(__file__).with_name("sqlite.sql").read_text()
            )


def db():
    with connect() as s:
        yield s
