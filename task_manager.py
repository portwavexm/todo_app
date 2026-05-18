from db_manager import DBManager
from task import Task


class TaskManager:
    def __init__(self, db_path: str = "tasks.db"):
        self.db = DBManager(db_path)

    # ── CRUD ──────────────────────────────────────────────

    def add_task(self, title: str, description: str = "", priority: str = "medium"):
        title = title.strip()
        if not title:
            return False, "Название не может быть пустым"
        if len(title) > 200:
            return False, "Название слишком длинное (макс. 200 символов)"
        task_id = self.db.add_task(title, description.strip(), priority)
        return True, task_id

    def list_tasks(self, filter_status: str = "all") -> list[Task]:
        return self.db.get_all_tasks(filter_status)

    def complete_task(self, task_id: int):
        tasks = {t.id: t for t in self.db.get_all_tasks()}
        if task_id not in tasks:
            return False, "Задача не найдена"
        if tasks[task_id].is_done():
            return False, "Задача уже выполнена"
        self.db.update_status(task_id, "completed")
        return True, "Задача выполнена ✓"

    def reopen_task(self, task_id: int):
        self.db.update_status(task_id, "pending")
        return True, "Задача возвращена в работу"

    def edit_task(self, task_id: int, title: str, description: str, priority: str):
        title = title.strip()
        if not title:
            return False, "Название не может быть пустым"
        self.db.update_task(task_id, title, description.strip(), priority)
        return True, "Задача обновлена"

    def delete_task(self, task_id: int):
        tasks = {t.id: t for t in self.db.get_all_tasks()}
        if task_id not in tasks:
            return False, "Задача не найдена"
        self.db.delete_task(task_id)
        return True, "Задача удалена"

    # ── Статистика ────────────────────────────────────────

    def get_stats(self) -> dict:
        return self.db.get_stats()

    def get_completion_percent(self) -> float:
        stats = self.get_stats()
        if stats["total"] == 0:
            return 0.0
        return stats["completed"] / stats["total"] * 100

    def close(self):
        self.db.close()
