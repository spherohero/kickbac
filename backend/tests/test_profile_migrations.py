import sqlite3

import pytest
from fastapi.testclient import TestClient

from kickbac.app import create_app
from kickbac.db import connect, initialize
from kickbac.settings import Settings


@pytest.mark.parametrize("version", [0, 7, 9])
def test_startup_refuses_wrong_version_without_upgrade(tmp_path, version):
    path = tmp_path / "db"
    initialize(path)
    with connect(path) as db:
        db.execute(f"PRAGMA user_version={version}")
    with (
        pytest.raises(RuntimeError, match="schema"),
        TestClient(create_app(Settings(path), lambda token: "fixture")),
    ):
        pass
    with connect(path) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == version


@pytest.mark.parametrize(
    "column",
    ["user_id", "display_name", "profile_picture", "created_at", "updated_at", "table"],
)
def test_startup_refuses_missing_profile_table_or_column(tmp_path, column):
    path = tmp_path / "db"
    initialize(path)
    with connect(path) as db:
        # Corrupt only this isolated test database, never a user database.
        db.execute("DROP TABLE profiles")
        if column != "table":
            cols = [
                c
                for c in [
                    "user_id",
                    "display_name",
                    "profile_picture",
                    "created_at",
                    "updated_at",
                ]
                if c != column
            ]
            db.execute(
                "CREATE TABLE profiles (" + ",".join(c + " TEXT" for c in cols) + ")"
            )
    with (
        pytest.raises(sqlite3.OperationalError),
        TestClient(create_app(Settings(path), lambda token: "fixture")),
    ):
        pass
