"""Copy the newest server snapshot off-host, verify it, and keep the latest 30."""

import argparse
import os
import re
import sqlite3
import subprocess
from contextlib import closing
from pathlib import Path

NAME = re.compile(r"kickbac-backup-\d{8}T\d{12}Z-[0-9a-f]{32}\.sqlite3")
REMOTE = "/opt/kickbac/backups"


def ssh(host, command):
    return subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", host, command],
        capture_output=True,
        timeout=180,
        check=True,
        stdin=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    ).stdout


def pull(host, destination, keep=30, run=ssh):
    destination.mkdir(parents=True, exist_ok=True)
    names = [
        n
        for n in run(host, f"sudo -n ls -1 {REMOTE}").decode().split()
        if NAME.fullmatch(n)
    ]
    if not names:
        raise ValueError("No server snapshot found")
    newest = max(names)
    target = destination / newest
    if not target.exists():
        partial = destination / (newest + ".partial")
        try:
            partial.write_bytes(run(host, f"sudo -n cat {REMOTE}/{newest}"))
            with closing(
                sqlite3.connect(partial.resolve().as_uri() + "?mode=ro", uri=True)
            ) as db:
                if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                    raise ValueError("Snapshot integrity check failed")
                if db.execute("PRAGMA user_version").fetchone()[0] < 8:
                    raise ValueError("Unexpected snapshot schema")
            os.replace(partial, target)
        finally:
            partial.unlink(missing_ok=True)
    owned = sorted(p for p in destination.iterdir() if NAME.fullmatch(p.name))
    for old in owned[:-keep]:
        old.unlink()
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="circlenineteen.me")
    parser.add_argument("--destination", type=Path, required=True)
    args = parser.parse_args()
    target = pull(args.host, args.destination)
    print(f"Verified off-host snapshot: {target.name}")


if __name__ == "__main__":
    main()
