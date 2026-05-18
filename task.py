from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Task:
    id: int = None
    title: str = ""
    description: str = ""
    status: str = "pending"   # pending | completed
    priority: str = "medium"  # low | medium | high
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%d.%m.%Y %H:%M"))

    def is_done(self) -> bool:
        return self.status == "completed"

    def __str__(self) -> str:
        mark = "✓" if self.is_done() else "○"
        return f"[{mark}] #{self.id} {self.title} [{self.priority}]"
