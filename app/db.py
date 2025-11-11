from __future__ import annotations
from contextlib import contextmanager
from typing import Any, Dict, Iterable, Optional, Tuple, List
import logging
import psycopg2
import psycopg2.extras
from psycopg2.pool import SimpleConnectionPool
from .config import settings

logger = logging.getLogger(__name__)

_pool: Optional[SimpleConnectionPool] = None

def _build_dsn() -> str:
    """
    Build a DSN either from DATABASE_URL or discrete env vars.
    """
    if settings.DATABASE_URL:
        # e.g. postgresql://user:pass@host:5432/dbname?sslmode=require
        return settings.DATABASE_URL
    # Compose DSN manually using username/password
    return (
        f"host={settings.DB_HOST} "
        f"port={settings.DB_PORT} "
        f"dbname={settings.DB_NAME} "
        f"user={settings.DB_USER} "
        f"password={settings.DB_PASSWORD} "
        f"sslmode={settings.DB_SSLMODE}"
    )

def init_pool(minconn: int = 1, maxconn: int = 10) -> None:
    """
    Initialize the global connection pool (idempotent).
    Call this once at app startup (e.g., in create_app()).
    """
    global _pool
    if _pool is not None:
        return
    dsn = _build_dsn()
    
    print(f"Initializing DB pool with DSN: {dsn}")

    _pool = SimpleConnectionPool(minconn=minconn, maxconn=maxconn, dsn=dsn)
    # Optional: basic health check
    with get_conn_cursor() as (_, cur):
        cur.execute("SELECT 1")

def close_pool() -> None:
    global _pool
    if _pool:
        _pool.closeall()
        _pool = None

@contextmanager
def get_conn_cursor():
    """
    Yields a (conn, cur) pair using RealDictCursor and automatic commit/rollback.
    """
    if _pool is None:
        init_pool()
    assert _pool is not None, "Connection pool not initialized"
    conn = _pool.getconn()
    try:
        with conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                yield conn, cur
    finally:
        _pool.putconn(conn)

# --- Safe execution helpers (parameterized) ---

def execute_query(sql: str, params: Optional[Iterable[Any]] = None) -> List[Dict[str, Any]]:
    """
    SELECT → returns list of dict rows.
    """
    with get_conn_cursor() as (_, cur):
        cur.execute(sql, tuple(params or ()))
        return [dict(r) for r in cur.fetchall()]

def execute_scalar(sql: str, params: Optional[Iterable[Any]] = None) -> Any:
    """
    SELECT one scalar (first column of first row). Returns None if no row.
    """
    with get_conn_cursor() as (_, cur):
        cur.execute(sql, tuple(params or ()))
        row = cur.fetchone()
        if row is None:
            return None
        # RealDictCursor returns dicts; get first value
        return next(iter(row.values()))

def execute_nonquery(sql: str, params: Optional[Iterable[Any]] = None) -> int:
    """
    INSERT/UPDATE/DELETE without RETURNING → returns affected rowcount.
    For INSERT with id, prefer `... RETURNING id` + execute_scalar().
    """
    with get_conn_cursor() as (_, cur):
        cur.execute(sql, tuple(params or ()))
        return cur.rowcount
