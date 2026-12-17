from __future__ import annotations

import importlib.util
import re
import sqlite3
from pathlib import Path

from kworcs.domain.Util.utc_datetime import current_date_and_time_to_string

MIGRATIONS_DIR = Path(__file__).parent / "migrations"
MIGRATION_RE = re.compile(r"^(\d{3})_.*\.(sql|py)$")

class MigrationError(RuntimeError):
    pass

def migrate(db_path: Path) -> None:
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        _ensure_migrations_table(conn)

        applied_versions = _get_applied_versions(conn)
        available_migrations = _get_available_migrations()

        _validate_migration_set(available_migrations)

        current_version = max(applied_versions) if applied_versions else 0

        for version, path in available_migrations:
            if version <= current_version:
                continue

            _apply_migration(conn, version, path)

        final_version = _get_current_version(conn)
        expected_version = available_migrations[-1][0] if available_migrations else 0

        if final_version != expected_version:
            raise MigrationError(
                f"Schema version mismatch: db={final_version}, expected={expected_version}"
            )

    finally:
        conn.close()

# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def _ensure_migrations_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version INTEGER PRIMARY KEY,
            applied_at TEXT NOT NULL
        )
        """
    )
    conn.commit()

def _get_applied_versions(conn: sqlite3.Connection) -> set[int]:
    cur = conn.execute("SELECT version FROM schema_migrations")
    return {row[0] for row in cur.fetchall()}

def _get_current_version(conn: sqlite3.Connection) -> int:
    cur = conn.execute("SELECT MAX(version) FROM schema_migrations")
    row = cur.fetchone()

    return row[0] if row and row[0] is not None else 0

def _get_available_migrations() -> list[tuple[int, Path]]:
    migrations: list[tuple[int, Path]] = []

    if not MIGRATIONS_DIR.exists():
        return migrations

    for path in MIGRATIONS_DIR.iterdir():

        if not path.is_file():
            continue

        match = MIGRATION_RE.match(path.name)

        if not match:
            continue

        version = int(match.group(1))

        migrations.append((version, path))

    migrations.sort(key=lambda x: x[0])

    return migrations

def _validate_migration_set(
    migrations: list[tuple[int, Path]]
) -> None:

    if not migrations:
        return

    versions = [v for v, _ in migrations]

    if versions[0] != 1:
        raise MigrationError(
            "First migration must be version 001"
        )

    for prev, curr in zip(versions, versions[1:]):

        if curr != prev + 1:
            raise MigrationError(
                f"Non-contiguous migrations: "
                f"{prev:03d} -> {curr:03d}"
            )

    # Ensure only one migration exists per version
    seen: dict[int, Path] = {}

    for version, path in migrations:

        if version in seen:
            raise MigrationError(
                f"Duplicate migration version "
                f"{version:03d}: "
                f"{seen[version].name} and {path.name}"
            )

        seen[version] = path

def _apply_migration(
    conn: sqlite3.Connection,
    version: int,
    path: Path
) -> None:

    try:

        with conn:

            if path.suffix == ".sql":
                _apply_sql_migration(conn, path)

            elif path.suffix == ".py":
                _apply_python_migration(conn, path)

            else:
                raise MigrationError(
                    f"Unsupported migration type: {path}"
                )

            conn.execute(
                """
                INSERT INTO schema_migrations (
                    version,
                    applied_at
                )
                VALUES (?, ?)
                """,
                (
                    version,
                    current_date_and_time_to_string()
                )
            )

    except Exception as e:

        raise MigrationError(
            f"Failed migration "
            f"{version:03d} ({path.name})"
        ) from e

def _apply_sql_migration(
    conn: sqlite3.Connection,
    path: Path
) -> None:

    sql = path.read_text(encoding="utf-8")

    conn.executescript(sql)

def _apply_python_migration(
    conn: sqlite3.Connection,
    path: Path
) -> None:

    module_name = f"migration_{path.stem}"

    spec = importlib.util.spec_from_file_location(
        module_name,
        path
    )

    if spec is None or spec.loader is None:
        raise MigrationError(
            f"Unable to load migration module: {path}"
        )

    module = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(module)

    migrate_fn = getattr(module, "migrate", None)

    if migrate_fn is None:
        raise MigrationError(
            f"Python migration missing "
            f"migrate(conn) function: {path.name}"
        )

    migrate_fn(conn)