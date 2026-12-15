"""SQLite storage for notes. Every query is parameterised."""

import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
)
"""


class NoteStore:
    def __init__(self, path: str):
        self.path = path
        # Keep one connection open for in-memory databases, or they vanish.
        self._shared = sqlite3.connect(path, check_same_thread=False) if path == ":memory:" else None
        with self._connect() as conn:
            conn.execute(SCHEMA)

    def _connect(self):
        if self._shared is not None:
            return self._shared
        return sqlite3.connect(self.path)

    @staticmethod
    def _row(row):
        return {"id": row[0], "title": row[1], "body": row[2], "created_at": row[3]}

    def create(self, title: str, body: str) -> dict:
        with self._connect() as conn:
            cur = conn.execute("INSERT INTO notes (title, body) VALUES (?, ?)", (title, body))
            note_id = cur.lastrowid
        return self.get(note_id)

    def get(self, note_id: int):
        with self._connect() as conn, closing(conn.cursor()) as cur:
            cur.execute("SELECT id, title, body, created_at FROM notes WHERE id = ?", (note_id,))
            row = cur.fetchone()
        return self._row(row) if row else None

    def list(self, query: str = "") -> list:
        with self._connect() as conn, closing(conn.cursor()) as cur:
            if query:
                cur.execute(
                    "SELECT id, title, body, created_at FROM notes WHERE title LIKE ? ORDER BY id",
                    (f"%{query}%",),
                )
            else:
                cur.execute("SELECT id, title, body, created_at FROM notes ORDER BY id")
            return [self._row(r) for r in cur.fetchall()]

    def delete(self, note_id: int) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            return cur.rowcount > 0
