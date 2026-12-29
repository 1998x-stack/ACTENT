"""Consistent SQLite backup or restore to a new path only."""
import sqlite3
from contextlib import closing
from pathlib import Path


def snapshot(source, destination):
    source, destination = Path(source), Path(destination)
    if not source.is_file():
        raise FileNotFoundError(source)
    destination.touch(mode=0o600, exist_ok=False)
    with closing(sqlite3.connect(source.resolve().as_uri() + '?mode=ro', uri=True)) as src, \
         closing(sqlite3.connect(destination)) as dst:
        src.backup(dst)
        if dst.execute('PRAGMA integrity_check').fetchone()[0] != 'ok' or dst.execute('PRAGMA foreign_key_check').fetchone():
            raise ValueError("Snapshot failed validation")


if __name__ == '__main__':
    import sys
    snapshot(*map(lambda p: Path(p).resolve(), sys.argv[1:]))
