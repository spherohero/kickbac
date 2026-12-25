import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from kickbac.app import create_app
from kickbac.db import check_schema, connect, initialize
from kickbac.settings import Settings


@pytest.mark.parametrize("version", [0, 1, 2, 3])
def test_upgrade_every_supported_old_schema_preserves_all_bytes(tmp_path, version):
    path = tmp_path / "db"
    migrations = Path(__file__).parent.parent / "migrations"
    tables = []
    with connect(path) as db:
        for migration in sorted(migrations.glob("*.sql"))[:version]:
            db.executescript(migration.read_text())
        if version >= 1:
            db.execute(
                "INSERT INTO devices VALUES ('old','credential-bytes','old-seen')"
            )
            tables.append("devices")
        if version >= 2:
            db.execute(
                "INSERT INTO sessions VALUES ('old-session','old','sms|old','COMPLETE','created','expires','completed')"
            )
            db.execute(
                "INSERT INTO measurements VALUES ('old-reading','old-session','old','sms|old','{\"raw\":1}','received')"
            )
            tables += ["sessions", "measurements"]
        if version >= 3:
            db.execute(
                "INSERT INTO profiles VALUES ('sms|old','Kept 😀',?,'created','updated')",
                (b"\x00\xff\xfeavatar-bytes",),
            )
            tables.append("profiles")
        snapshot = {
            table: [tuple(row) for row in db.execute("SELECT * FROM " + table)]
            for table in tables
        }
    with pytest.raises(RuntimeError, match="schema"):
        check_schema(path)
    initialize(path)
    initialize(path)
    check_schema(path)
    with connect(path) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 8
        assert db.execute("SELECT COUNT(*) FROM game_results").fetchone()[0] == 0
        for table, rows in snapshot.items():
            assert [tuple(row) for row in db.execute("SELECT * FROM " + table)] == rows


@pytest.mark.parametrize("missing", ["table", "columns"])
def test_startup_refuses_missing_game_table_or_any_column(tmp_path, missing):
    path = tmp_path / "db"
    initialize(path)
    with connect(path) as db:
        db.execute("DROP TABLE game_results")
        if missing != "table":
            db.execute("CREATE TABLE game_results (result_id TEXT)")
    with (
        pytest.raises(sqlite3.OperationalError),
        TestClient(create_app(Settings(path), lambda token: "unused")),
    ):
        pass


def test_failed_game_migration_rolls_back_version_and_new_table(tmp_path):
    path = tmp_path / "db"
    migrations = Path(__file__).parent.parent / "migrations"
    with connect(path) as db:
        for migration in sorted(migrations.glob("*.sql"))[:3]:
            db.executescript(migration.read_text())
        # An incompatible preexisting index name makes migration 004 fail mid-script.
        db.execute("CREATE INDEX game_results_owner_order ON profiles(user_id)")
        before = list(db.iterdump())
    with pytest.raises(sqlite3.OperationalError):
        initialize(path)
    with connect(path) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 3
        assert list(db.iterdump()) == before
