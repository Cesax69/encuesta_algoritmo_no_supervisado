"""
database_sqlite.py — Versión de desarrollo local con SQLite.
Úsala para probar la app SIN necesitar PostgreSQL instalado.
En producción (Railway) se usa database.py con PostgreSQL.
"""
import sqlite3
import os
from pathlib import Path
from typing import Any, Dict, List

_DB_PATH = Path(__file__).parent / "survey_dev.db"

# ── Conexión ───────────────────────────────────────────────────────

def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(_DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


# ── Operaciones de base de datos ───────────────────────────────────

def init_db() -> None:
    """Crea la tabla responses si no existe."""
    with _get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS responses (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT    DEFAULT (datetime('now')),
                q1  INTEGER NOT NULL CHECK (q1  BETWEEN 1 AND 5),
                q2  INTEGER NOT NULL CHECK (q2  BETWEEN 1 AND 5),
                q3  INTEGER NOT NULL CHECK (q3  BETWEEN 1 AND 5),
                q4  INTEGER NOT NULL CHECK (q4  BETWEEN 1 AND 5),
                q5  INTEGER NOT NULL CHECK (q5  BETWEEN 1 AND 5),
                q6  INTEGER NOT NULL CHECK (q6  BETWEEN 1 AND 5),
                q7  INTEGER NOT NULL CHECK (q7  BETWEEN 1 AND 5),
                q8  INTEGER NOT NULL CHECK (q8  BETWEEN 1 AND 5),
                q9  INTEGER NOT NULL CHECK (q9  BETWEEN 1 AND 5),
                q10 INTEGER NOT NULL CHECK (q10 BETWEEN 1 AND 5),
                q11 INTEGER NOT NULL CHECK (q11 BETWEEN 1 AND 5),
                q12 INTEGER NOT NULL CHECK (q12 BETWEEN 1 AND 5),
                q13 INTEGER NOT NULL CHECK (q13 BETWEEN 1 AND 5),
                q14 INTEGER NOT NULL CHECK (q14 BETWEEN 1 AND 5),
                q15 INTEGER NOT NULL CHECK (q15 BETWEEN 1 AND 5),
                q16 INTEGER NOT NULL CHECK (q16 BETWEEN 1 AND 5)
            );
        """)
        conn.commit()
    print(f"[OK] SQLite inicializado en: {_DB_PATH}")


def save_response(data) -> int:
    with _get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO responses
                (q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12,q13,q14,q15,q16)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                data.q1,  data.q2,  data.q3,  data.q4,
                data.q5,  data.q6,  data.q7,  data.q8,
                data.q9,  data.q10, data.q11, data.q12,
                data.q13, data.q14, data.q15, data.q16,
            ),
        )
        conn.commit()
        return cur.lastrowid


def get_all_responses() -> List[Dict[str, Any]]:
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM responses ORDER BY created_at DESC;"
        ).fetchall()
        return [dict(row) for row in rows]
