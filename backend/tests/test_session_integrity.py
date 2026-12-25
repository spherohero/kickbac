import sqlite3
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from kickbac.db import connect, initialize


def test_concurrent_armers_one_winner(world):
    c, u, _, _, path = world
    gate = Barrier(2)

    def arm(user):
        gate.wait(timeout=5)
        return c.post("/v1/devices/one/sessions", headers=u[user], json={}).status_code

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(arm, ["alice", "bob"])) == [201, 409]
    with connect(path) as db:
        assert (
            db.execute("SELECT count(*) FROM sessions WHERE status='ARMED'").fetchone()[
                0
            ]
            == 1
        )


def test_database_allows_one_active_session_per_device(tmp_path):
    path = tmp_path / "db"
    initialize(path)
    with connect(path) as db:
        db.execute("INSERT INTO devices(id,credential_hash) VALUES ('existing','hash')")
        for sid in ["first", "second"]:
            if sid == "first":
                db.execute(
                    "INSERT INTO sessions VALUES (?,'existing','alice','ARMED','created','expires',NULL)",
                    (sid,),
                )
            else:
                with pytest.raises(sqlite3.IntegrityError):
                    db.execute(
                        "INSERT INTO sessions VALUES (?,'existing','bob','SAMPLING','created','expires',NULL)",
                        (sid,),
                    )
