"""Database layer: one SQLite file. Every function here talks to the database; nothing else does.

Where is the file?
  - On your PC:        10-taskboard-devops/data/tasks.db
  - In Docker / AWS:   /data/tasks.db  (set by the APP_DB environment variable, kept in a Docker volume)
"""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    done       INTEGER NOT NULL DEFAULT 0,          -- 0 = open, 1 = done (SQLite has no true boolean)
    created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);
"""


def db_path() -> Path:
    default = Path(__file__).resolve().parent.parent / "data" / "tasks.db"
    return Path(os.environ.get("APP_DB", default))


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    """Open the database, give it to the caller, save (commit) and close it afterwards."""
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row          # rows behave like dicts: row["title"]
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)


def _row(r: sqlite3.Row) -> dict[str, Any]:
    return {"id": r["id"], "title": r["title"], "done": bool(r["done"]), "created_at": r["created_at"]}


def list_tasks() -> list[dict[str, Any]]:
    with connect() as conn:
        return [_row(r) for r in conn.execute("SELECT * FROM tasks ORDER BY done, id DESC")]


def get_task(task_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        r = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return _row(r) if r else None


def add_task(title: str) -> dict[str, Any]:
    with connect() as conn:
        # "?" placeholders: the database fills them in safely (this prevents SQL injection).
        cur = conn.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
        new_id = cur.lastrowid
    return get_task(new_id)


def update_task(task_id: int, title: str | None = None, done: bool | None = None) -> dict[str, Any] | None:
    if get_task(task_id) is None:
        return None
    with connect() as conn:
        if title is not None:
            conn.execute("UPDATE tasks SET title = ? WHERE id = ?", (title, task_id))
        if done is not None:
            conn.execute("UPDATE tasks SET done = ? WHERE id = ?", (int(done), task_id))
    return get_task(task_id)


def delete_task(task_id: int) -> bool:
    with connect() as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return cur.rowcount == 1
