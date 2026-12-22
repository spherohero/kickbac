import importlib.util
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "pull_backup", Path(__file__).parents[1] / "pull_backup.py"
)
pull_backup = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pull_backup)


def name(day):
    return f"kickbac-backup-202612{day:02d}T031500000000Z-{'a' * 32}.sqlite3"


def server(tmp_path, version=8, days=(1, 2)):
    source = tmp_path / "source.sqlite3"
    with closing(sqlite3.connect(source)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS t(x)")
        db.execute(f"PRAGMA user_version={version}")
        db.commit()
    data = source.read_bytes()
    listing = "\n".join([*map(name, days), "unrelated.txt"]).encode()
    return lambda host, command: listing if " ls " in command else data


def test_pulls_newest_and_keeps_only_owned_recent_files(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "notes.txt").write_text("keep")
    for day in (1, 2, 3):
        pull_backup.pull("h", out, keep=2, run=server(tmp_path, days=(day,)))
    assert sorted(p.name for p in out.iterdir()) == [name(2), name(3), "notes.txt"]


@pytest.mark.parametrize("bad", ["corrupt", "old_schema", "empty"])
def test_bad_snapshot_is_never_published(tmp_path, bad):
    out = tmp_path / "out"
    if bad == "corrupt":
        run = lambda host, command: (  # noqa: E731
            name(1).encode() if " ls " in command else b"not a database"
        )
    elif bad == "old_schema":
        run = server(tmp_path, version=0)
    else:
        run = server(tmp_path, days=())
    with pytest.raises((ValueError, sqlite3.DatabaseError)):
        pull_backup.pull("h", out, run=run)
    assert list(out.iterdir()) == []
