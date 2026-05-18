import sqlite3
from task import Task


class DBManager:
    def __init__(self, db_name="tasks.db"):
        self.connection = sqlite3.connect(db_name, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self._create_table()
        self._migrate()

    def _create_table(self):
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT NOT NULL,
                description TEXT DEFAULT '',
                status      TEXT DEFAULT 'pending',
                priority    TEXT DEFAULT 'medium',
                created_at  TEXT DEFAULT (datetime('now','localtime'))
            )
        """)
        self.connection.commit()

    def _migrate(self):
        """Добавляет новые колонки в старую БД, если их нет."""
        cols = {row[1] for row in self.connection.execute("PRAGMA table_info(tasks)")}
        if "priority" not in cols:
            self.connection.execute("ALTER TABLE tasks ADD COLUMN priority TEXT DEFAULT 'medium'")
        if "created_at" not in cols:
            self.connection.execute(
                "ALTER TABLE tasks ADD COLUMN created_at TEXT DEFAULT (datetime('now','localtime'))"
            )
        self.connection.commit()

    def add_task(self, title: str, description: str, priority: str = "medium") -> int:
        cur = self.connection.execute(
            "INSERT INTO tasks (title, description, priority) VALUES (?, ?, ?)",
            (title, description, priority),
        )
        self.connection.commit()
        return cur.lastrowid

    def get_all_tasks(self, filter_status: str = "all") -> list[Task]:
        if filter_status == "all":
            rows = self.connection.execute(
                "SELECT * FROM tasks ORDER BY id DESC"
            ).fetchall()
        else:
            rows = self.connection.execute(
                "SELECT * FROM tasks WHERE status = ? ORDER BY id DESC", (filter_status,)
            ).fetchall()
        return [Task(**dict(r)) for r in rows]

    def update_status(self, task_id: int, new_status: str):
        self.connection.execute(
            "UPDATE tasks SET status = ? WHERE id = ?", (new_status, task_id)
        )
        self.connection.commit()

    def update_task(self, task_id: int, title: str, description: str, priority: str):
        self.connection.execute(
            "UPDATE tasks SET title=?, description=?, priority=? WHERE id=?",
            (title, description, priority, task_id),
        )
        self.connection.commit()

    def delete_task(self, task_id: int):
        self.connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.connection.commit()

    def get_stats(self) -> dict:
        total = self.connection.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        done = self.connection.execute(
            "SELECT COUNT(*) FROM tasks WHERE status='completed'"
        ).fetchone()[0]
        return {"total": total, "completed": done, "pending": total - done}

    def close(self):
        self.connection.close()
