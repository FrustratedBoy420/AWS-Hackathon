"""One process owns each household. Reserve storage before startup recovery."""
from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path


@contextmanager
def household(data: Path) -> Iterator[None]:
    data.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Keep this lock off the cookbook database. A crash releases it automatically.
    with closing(sqlite3.connect(data / "owner.db", timeout=0)) as lock:
        try:
            lock.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as exc:
            raise RuntimeError("Cannot lock storage. Check for another Miraaz process.") from exc
        yield
