import os
from pathlib import Path
from typing import Iterable

import psycopg2


def _ensure_migration_table(cur) -> None:
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version TEXT PRIMARY KEY,
            applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )


def _applied_versions(cur) -> set[str]:
    cur.execute("SELECT version FROM schema_migrations")
    return {row[0] for row in cur.fetchall()}


def _migration_files(migrations_dir: Path) -> Iterable[Path]:
    return sorted(migrations_dir.glob("*.sql"))


def run_migrations(dsn: str, migrations_dir: str) -> None:
    migrations_path = Path(migrations_dir)
    if not migrations_path.exists():
        raise FileNotFoundError(f"Missing migrations directory: {migrations_path}")

    with psycopg2.connect(dsn) as conn:
        with conn.cursor() as cur:
            _ensure_migration_table(cur)
            applied = _applied_versions(cur)
            for path in _migration_files(migrations_path):
                version = path.name
                if version in applied:
                    continue
                with path.open("r", encoding="utf-8") as handle:
                    sql = handle.read()
                cur.execute(sql)
                cur.execute(
                    "INSERT INTO schema_migrations (version) VALUES (%s)", (version,)
                )


if __name__ == "__main__":
    dsn = os.environ.get("DATABASE_URL")
    if not dsn:
        raise SystemExit("DATABASE_URL is required")
    run_migrations(dsn, os.environ.get("MIGRATIONS_DIR", "migrations"))
