"""
database.py — Gestión de conexión PostgreSQL con pool de conexiones.
Lee DATABASE_URL del entorno. Compatible con Railway (postgres:// → postgresql://).
"""
import os
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from typing import Any, Dict, List

_pool: pool.SimpleConnectionPool | None = None


def _get_database_url() -> str:
    """Lee y normaliza la URL de conexión desde el entorno."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        # Carga .env si existe (útil para desarrollo local)
        try:
            from dotenv import load_dotenv
            load_dotenv()
            url = os.environ.get("DATABASE_URL")
        except ImportError:
            pass

    if not url:
        raise RuntimeError(
            "La variable de entorno DATABASE_URL no está definida. "
            "Cópiala desde el plugin de PostgreSQL en Railway."
        )

    # Railway puede devolver postgres:// — psycopg2 necesita postgresql://
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)

    return url


def get_pool() -> pool.SimpleConnectionPool:
    """Inicializa (si es necesario) y devuelve el pool de conexiones."""
    global _pool
    if _pool is None:
        _pool = pool.SimpleConnectionPool(
            minconn=1,
            maxconn=10,
            dsn=_get_database_url(),
        )
    return _pool


def _get_conn() -> psycopg2.extensions.connection:
    return get_pool().getconn()


def _put_conn(conn: psycopg2.extensions.connection) -> None:
    get_pool().putconn(conn)


# ── Operaciones de base de datos ───────────────────────────────────────────────

def init_db() -> None:
    """Crea la tabla responses si aún no existe. Se llama al inicio de la app."""
    conn = _get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS responses (
                    id         SERIAL PRIMARY KEY,
                    created_at TIMESTAMPTZ DEFAULT NOW(),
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
    finally:
        _put_conn(conn)


def save_response(data) -> int:
    """Inserta una nueva respuesta y devuelve el ID generado."""
    conn = _get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO responses
                    (q1, q2, q3, q4, q5, q6, q7, q8,
                     q9, q10, q11, q12, q13, q14, q15, q16)
                VALUES
                    (%s, %s, %s, %s, %s, %s, %s, %s,
                     %s, %s,  %s,  %s,  %s,  %s,  %s,  %s)
                RETURNING id;
                """,
                (
                    data.q1,  data.q2,  data.q3,  data.q4,
                    data.q5,  data.q6,  data.q7,  data.q8,
                    data.q9,  data.q10, data.q11, data.q12,
                    data.q13, data.q14, data.q15, data.q16,
                ),
            )
            response_id: int = cur.fetchone()[0]
            conn.commit()
            return response_id
    finally:
        _put_conn(conn)


def get_all_responses() -> List[Dict[str, Any]]:
    """Devuelve todas las respuestas ordenadas por fecha de creación (más recientes primero)."""
    conn = _get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM responses ORDER BY created_at DESC;")
            return [dict(row) for row in cur.fetchall()]
    finally:
        _put_conn(conn)
