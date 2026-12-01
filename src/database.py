import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Generator, Optional


def get_db_path() -> str:
    """Return the configured SQLite database file path."""
    return os.getenv("DB_PATH", "data/taskflow.db")


@contextmanager
def get_connection() -> Generator[sqlite3.Connection, None, None]:
    """Yield a SQLite connection with WAL mode and row dict access enabled."""
    db_path = get_db_path()
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path, timeout=10.0)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Initialize SQLite schema and indexes if they do not exist."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'medium',
                category TEXT NOT NULL DEFAULT 'General',
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_tasks_completed_created
                ON tasks (completed, id DESC);
            """
        )


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a SQLite row into an API-ready task dictionary."""
    data = dict(row)
    data["completed"] = bool(data["completed"])
    return data


def list_tasks(
    status_filter: str = "all",
    priority: Optional[str] = None,
    category: Optional[str] = None,
) -> list[dict[str, Any]]:
    """Return tasks filtered by completion status, priority, and/or category."""
    clauses: list[str] = []
    params: list[Any] = []

    if status_filter == "active":
        clauses.append("completed = 0")
    elif status_filter == "completed":
        clauses.append("completed = 1")

    if priority:
        clauses.append("priority = ?")
        params.append(priority)

    if category:
        clauses.append("LOWER(category) = LOWER(?)")
        params.append(category.strip())

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"SELECT * FROM tasks {where_sql} ORDER BY completed ASC, id DESC"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [_row_to_dict(r) for r in rows]


def get_task(task_id: int) -> Optional[dict[str, Any]]:
    """Fetch a single task by ID or return None."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_dict(row) if row else None


def create_task(title: str, priority: str = "medium", category: str = "General") -> dict[str, Any]:
    """Insert a new task and return the persisted record."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO tasks (title, priority, category, completed, created_at, updated_at)
            VALUES (?, ?, ?, 0, ?, ?)
            """,
            (title, priority, category, now, now),
        )
        task_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_dict(row)


def update_task(
    task_id: int,
    *,
    title: Optional[str] = None,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    completed: Optional[bool] = None,
) -> Optional[dict[str, Any]]:
    """Update provided fields on an existing task."""
    with get_connection() as conn:
        existing = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if not existing:
            return None

        new_title = title if title is not None else existing["title"]
        new_priority = priority if priority is not None else existing["priority"]
        new_category = category if category is not None else existing["category"]
        new_completed = int(completed) if completed is not None else existing["completed"]
        now = datetime.now(timezone.utc).isoformat()

        conn.execute(
            """
            UPDATE tasks
            SET title = ?, priority = ?, category = ?, completed = ?, updated_at = ?
            WHERE id = ?
            """,
            (new_title, new_priority, new_category, new_completed, now, task_id),
        )
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_dict(row)


def toggle_task(task_id: int) -> Optional[dict[str, Any]]:
    """Flip the completed state of a task and return the updated record."""
    with get_connection() as conn:
        existing = conn.execute("SELECT completed FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if not existing:
            return None

        toggled = 0 if existing["completed"] else 1
        now = datetime.now(timezone.utc).isoformat()
        conn.execute(
            "UPDATE tasks SET completed = ?, updated_at = ? WHERE id = ?",
            (toggled, now, task_id),
        )
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_dict(row)


def delete_task(task_id: int) -> bool:
    """Delete a task by ID. Returns True if a row was removed."""
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return cursor.rowcount > 0
