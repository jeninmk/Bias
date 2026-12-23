"""Database setup: engine, session factory, declarative base.

SQLite for local dev; Postgres via the ``DATABASE_URL`` env var.
``create_all`` is acceptable for v1; Alembic migrations are the
follow-up before any production deploy (see README.md).
"""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import DATABASE_URL

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency: yields a session, closes it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables (imports models so they register on Base)."""
    from . import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _add_column_if_missing(
        "trend_snapshots", "forecast_json", "TEXT", models.TrendSnapshot.forecast_json
    )


def _add_column_if_missing(table: str, column: str, ddl_type: str, column_obj) -> None:
    """Idempotent lightweight migration.

    ``create_all`` only creates missing TABLES, not missing COLUMNS on
    existing ones. For the one column added after the initial deploy
    (``trend_snapshots.forecast_json``), add it with a plain ALTER when
    absent so both Postgres (production) and SQLite (local dev) pick it
    up on startup without Alembic.
    """
    from sqlalchemy import text

    with engine.begin() as conn:
        if engine.dialect.name == "sqlite":
            rows = conn.execute(text(f"PRAGMA table_info({table})")).fetchall()
            has_column = any(row[1] == column for row in rows)
        else:
            rows = conn.execute(
                text(
                    "SELECT 1 FROM information_schema.columns "
                    "WHERE table_name = :t AND column_name = :c"
                ),
                {"t": table, "c": column},
            ).fetchall()
            has_column = bool(rows)
        if not has_column:
            conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {ddl_type}"))
