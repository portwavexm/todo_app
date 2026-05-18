"""
Todo App — графический интерфейс на tkinter.
Запускается двойным кликом по main.py (если установлен Python)
или по собранному .exe файлу.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sys
import os

# Чтобы PyInstaller нашёл модули рядом с exe
if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
    DB_PATH = os.path.join(os.path.dirname(sys.executable), "tasks.db")
else:
    BASE_DIR = os.path.dirname(__file__)
    DB_PATH = os.path.join(BASE_DIR, "tasks.db")

sys.path.insert(0, BASE_DIR)

from task_manager import TaskManager  # noqa: E402

# ── Цветовая схема ─────────────────────────────────────────────────────────
DARK = {
    "bg":           "#0d0d0f",
    "surface":      "#141416",
    "surface2":     "#1c1c20",
    "border":       "#2a2a30",
    "text":         "#f0efe8",
    "muted":        "#6b6a70",
    "accent":       "#c8f542",
    "accent_dark":  "#0d0d0f",
    "red":          "#ff5f52",
    "blue":         "#5b9cf6",
    "amber":        "#f5a623",
    "green":        "#4ade80",
}

PRIORITY_COLOR = {
    "low":    DARK["blue"],
    "medium": DARK["amber"],
    "high":   DARK["red"],
}

PRIORITY_RU = {"low": "Низкий", "medium": "Средний", "high": "Высокий"}


# ── Диалог добавления/редактирования задачи ───────────────────────────────
class TaskDialog(tk.Toplevel):
    def __init__(self, parent, title_text="Новая задача", task=None):
        super().__init__(parent)
        self.result = None
        self.title(title_text)
        self.resizable(False, False)
        self.configure(bg=DARK["surface"])
        self.transient(parent)
        self.grab_set()

        # центрируем
        self.geometry("460x320")
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - 460) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - 320) // 2
        self.geometry(f"+{x}+{y}")

        pad = {"padx": 20, "pady": 8}

        tk.Label(self, text="Название", bg=DARK["surface"], fg=DARK["muted"],
                 font=("Helvetica", 10)).pack(anchor="w", **pad)

        self.title_var = tk.StringVar(value=task.title if task else "")
        title_entry = tk.Entry(self, textvariable=self.title_var, bg=DARK["surface2"],
                               fg=DARK["text"], insertbackground=DARK["accent"],
                               relief="flat", font=("Helvetica", 13), bd=0)
        title_entry.pack(fill="x", padx=20, ipady=6)
        title_entry.focus_set()

        tk.Label(self, text="Описание", bg=DARK["surface"], fg=DARK["muted"],
                 font=("Helvetica", 10)).pack(anchor="w", **pad)

        self.desc_text = tk.Text(self, height=4, bg=DARK["surface2"], fg=DARK["text"],
                                 insertbackground=DARK["accent"], relief="flat",
                                 font=("Helvetica", 12), bd=0, wrap="word")
        self.desc_text.pack(fill="x", padx=20)
        if task and task.description:
            self.desc_text.insert("1.0", task.description)

        tk.Label(self, text="Приоритет", bg=DARK["surface"], fg=DARK["muted"],
                 font=("Helvetica", 10)).pack(anchor="w", **pad)

        self.prio_var = tk.StringVar(value=task.priority if task else "medium")
        prio_frame = tk.Frame(self, bg=DARK["surface"])
        prio_frame.pack(anchor="w", padx=20)
        for val, label in [("low", "🔵 Низкий"), ("medium", "🟡 Средний"), ("high", "🔴 Высокий")]:
            rb = tk.Radiobutton(prio_frame, text=label, variable=self.prio_var, value=val,
                                bg=DARK["surface"], fg=DARK["text"], selectcolor=DARK["surface2"],
                                activebackground=DARK["surface"], activeforeground=DARK["accent"],
                                font=("Helvetica", 11))
            rb.pack(side="left", padx=6)

        btn_frame = tk.Frame(self, bg=DARK["surface"])
        btn_frame.pack(fill="x", padx=20, pady=16)

        tk.Button(btn_frame, text="Отмена", command=self.destroy,
                  bg=DARK["surface2"], fg=DARK["muted"], relief="flat",
                  font=("Helvetica", 11), padx=14, pady=6,
                  cursor="hand2").pack(side="right", padx=(8, 0))

        tk.Button(btn_frame, text="  Сохранить  ", command=self._save,
                  bg=DARK["accent"], fg=DARK["accent_dark"], relief="flat",
                  font=("Helvetica", 11, "bold"), padx=14, pady=6,
                  cursor="hand2").pack(side="right")

        self.bind("<Return>", lambda e: self._save())
        self.bind("<Escape>", lambda e: self.destroy())

    def _save(self):
        self.result = {
            "title":       self.title_var.get(),
            "description": self.desc_text.get("1.0", "end-1c"),
            "priority":    self.prio_var.get(),
        }
        self.destroy()


# ── Карточка задачи ────────────────────────────────────────────────────────
class TaskCard(tk.Frame):
    def __init__(self, parent, task, on_toggle, on_edit, on_delete):
        super().__init__(parent, bg=DARK["surface"], bd=0, relief="flat",
                         highlightthickness=1, highlightbackground=DARK["border"])
        self.task = task

        # Левая полоска приоритета
        bar = tk.Frame(self, width=4, bg=PRIORITY_COLOR[task.priority])
        bar.pack(side="left", fill="y")

        body = tk.Frame(self, bg=DARK["surface"])
        body.pack(side="left", fill="both", expand=True, padx=12, pady=10)

        # Верхняя строка: чекбокс + заголовок
        top = tk.Frame(body, bg=DARK["surface"])
        top.pack(fill="x")

        done_text = "☑" if task.is_done() else "☐"
        done_color = DARK["accent"] if task.is_done() else DARK["muted"]
        chk = tk.Label(top, text=done_text, bg=DARK["surface"], fg=done_color,
                       font=("Helvetica", 18), cursor="hand2")
        chk.pack(side="left")
        chk.bind("<Button-1>", lambda e: on_toggle(task))

        title_color = DARK["muted"] if task.is_done() else DARK["text"]
        title_font = ("Helvetica", 13, "overstrike" if task.is_done() else "normal")
        tk.Label(top, text=task.title, bg=DARK["surface"], fg=title_color,
                 font=title_font, anchor="w").pack(side="left", padx=10)

        # Описание
        if task.description:
            tk.Label(body, text=task.description, bg=DARK["surface"], fg=DARK["muted"],
                     font=("Helvetica", 11), anchor="w", wraplength=420,
                     justify="left").pack(fill="x", pady=(2, 0))

        # Нижняя строка: дата + приоритет
        meta = tk.Frame(body, bg=DARK["surface"])
        meta.pack(fill="x", pady=(4, 0))
        tk.Label(meta, text=f"#{task.id}  ·  {task.created_at}",
                 bg=DARK["surface"], fg=DARK["muted"],
                 font=("Helvetica", 9)).pack(side="left")
        tk.Label(meta, text=PRIORITY_RU[task.priority],
                 bg=DARK["surface"], fg=PRIORITY_COLOR[task.priority],
                 font=("Helvetica", 9, "bold")).pack(side="left", padx=10)

        # Кнопки справа
        btns = tk.Frame(self, bg=DARK["surface"])
        btns.pack(side="right", padx=10)

        tk.Button(btns, text="✏", command=lambda: on_edit(task),
                  bg=DARK["surface2"], fg=DARK["blue"], relief="flat",
                  font=("Helvetica", 13), width=2, cursor="hand2").pack(pady=2)
        tk.Button(btns, text="✕", command=lambda: on_delete(task),
                  bg=DARK["surface2"], fg=DARK["red"], relief="flat",
                  font=("Helvetica", 13), width=2, cursor="hand2").pack(pady=2)


# ── Главное окно ───────────────────────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Todo App")
        self.geometry("720x640")
        self.minsize(600, 460)
        self.configure(bg=DARK["bg"])

        self.manager = TaskManager(DB_PATH)
        self.filter_var = tk.StringVar(value="all")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh())

        self._build_ui()
        self.refresh()

    # ── Построение интерфейса ──────────────────────────────────────────────
    def _build_ui(self):
        # Заголовок
        header = tk.Frame(self, bg=DARK["bg"], pady=16)
        header.pack(fill="x", padx=24)

        logo = tk.Frame(header, bg=DARK["bg"])
        logo.pack(side="left")
        tk.Label(logo, text="Todo", bg=DARK["bg"], fg=DARK["text"],
                 font=("Helvetica", 28, "bold")).pack(side="left")
        tk.Label(logo, text="App", bg=DARK["bg"], fg=DARK["accent"],
                 font=("Helvetica", 28, "bold")).pack(side="left")

        tk.Button(header, text="+ Новая задача", command=self.add_task,
                  bg=DARK["accent"], fg=DARK["accent_dark"], relief="flat",
                  font=("Helvetica", 12, "bold"), padx=16, pady=6,
                  cursor="hand2").pack(side="right")

        # Статистика
        self.stats_frame = tk.Frame(self, bg=DARK["bg"])
        self.stats_frame.pack(fill="x", padx=24, pady=(0, 12))

        self.lbl_total    = self._stat_card(self.stats_frame, "Всего",    DARK["text"])
        self.lbl_pending  = self._stat_card(self.stats_frame, "В работе", DARK["amber"])
        self.lbl_done     = self._stat_card(self.stats_frame, "Готово",   DARK["accent"])
        self.lbl_percent  = self._stat_card(self.stats_frame, "Процент",  DARK["blue"])

        # Прогресс-бар
        prog_frame = tk.Frame(self, bg=DARK["surface"], pady=10, padx=16,
                              highlightthickness=1, highlightbackground=DARK["border"])
        prog_frame.pack(fill="x", padx=24, pady=(0, 14))

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("Green.Horizontal.TProgressbar",
                             troughcolor=DARK["surface2"], background=DARK["accent"],
                             thickness=8, borderwidth=0, relief="flat")
        self.progressbar = ttk.Progressbar(prog_frame, style="Green.Horizontal.TProgressbar",
                                           orient="horizontal", length=200, mode="determinate")
        self.progressbar.pack(fill="x")

        # Поиск + фильтр
        ctrl = tk.Frame(self, bg=DARK["bg"])
        ctrl.pack(fill="x", padx=24, pady=(0, 10))

        search_frame = tk.Frame(ctrl, bg=DARK["surface2"],
                                highlightthickness=1, highlightbackground=DARK["border"])
        search_frame.pack(side="left")
        tk.Label(search_frame, text="🔍", bg=DARK["surface2"], fg=DARK["muted"],
                 font=("Helvetica", 11)).pack(side="left", padx=(8, 0))
        tk.Entry(search_frame, textvariable=self.search_var, bg=DARK["surface2"],
                 fg=DARK["text"], insertbackground=DARK["accent"], relief="flat",
                 font=("Helvetica", 12), width=22, bd=0).pack(side="left",
                                                               padx=6, ipady=5)

        filt = tk.Frame(ctrl, bg=DARK["bg"])
        filt.pack(side="right")
        for val, label in [("all", "Все"), ("pending", "В работе"), ("completed", "Готово")]:
            tk.Radiobutton(filt, text=label, variable=self.filter_var, value=val,
                           command=self.refresh,
                           bg=DARK["bg"], fg=DARK["muted"], selectcolor=DARK["surface2"],
                           activebackground=DARK["bg"], activeforeground=DARK["accent"],
                           font=("Helvetica", 11), indicatoron=False,
                           relief="flat", padx=10, pady=4, cursor="hand2").pack(side="left",
                                                                                padx=2)

        # Список задач — прокручиваемый Canvas
        list_wrap = tk.Frame(self, bg=DARK["bg"])
        list_wrap.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        self.canvas = tk.Canvas(list_wrap, bg=DARK["bg"], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_wrap, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.task_frame = tk.Frame(self.canvas, bg=DARK["bg"])
        self.canvas_window = self.canvas.create_window((0, 0), window=self.task_frame, anchor="nw")

        self.task_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _stat_card(self, parent, label, color):
        f = tk.Frame(parent, bg=DARK["surface"],
                     highlightthickness=1, highlightbackground=DARK["border"])
        f.pack(side="left", padx=(0, 8), pady=4, ipadx=12, ipady=6)
        num = tk.Label(f, text="0", bg=DARK["surface"], fg=color,
                       font=("Helvetica", 22, "bold"))
        num.pack()
        tk.Label(f, text=label, bg=DARK["surface"], fg=DARK["muted"],
                 font=("Helvetica", 9)).pack()
        return num

    # ── Скролл ────────────────────────────────────────────────────────────
    def _on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ── Обновление списка ─────────────────────────────────────────────────
    def refresh(self):
        for widget in self.task_frame.winfo_children():
            widget.destroy()

        stats = self.manager.get_stats()
        pct = self.manager.get_completion_percent()
        self.lbl_total.config(text=str(stats["total"]))
        self.lbl_pending.config(text=str(stats["pending"]))
        self.lbl_done.config(text=str(stats["completed"]))
        self.lbl_percent.config(text=f"{pct:.0f}%")
        self.progressbar["value"] = pct

        tasks = self.manager.list_tasks(self.filter_var.get())
        query = self.search_var.get().lower()
        if query:
            tasks = [t for t in tasks if query in t.title.lower() or query in t.description.lower()]

        if not tasks:
            tk.Label(self.task_frame, text="Задач нет ✦",
                     bg=DARK["bg"], fg=DARK["muted"],
                     font=("Helvetica", 14)).pack(pady=60)
            return

        for task in tasks:
            card = TaskCard(self.task_frame, task,
                            on_toggle=self.toggle_task,
                            on_edit=self.edit_task,
                            on_delete=self.delete_task)
            card.pack(fill="x", pady=(0, 8))

    # ── Действия ──────────────────────────────────────────────────────────
    def add_task(self):
        dlg = TaskDialog(self, "Новая задача")
        self.wait_window(dlg)
        if dlg.result:
            ok, msg = self.manager.add_task(
                dlg.result["title"],
                dlg.result["description"],
                dlg.result["priority"],
            )
            if not ok:
                messagebox.showerror("Ошибка", msg, parent=self)
            self.refresh()

    def toggle_task(self, task):
        if task.is_done():
            self.manager.reopen_task(task.id)
        else:
            self.manager.complete_task(task.id)
        self.refresh()

    def edit_task(self, task):
        dlg = TaskDialog(self, "Редактировать задачу", task=task)
        self.wait_window(dlg)
        if dlg.result:
            ok, msg = self.manager.edit_task(
                task.id,
                dlg.result["title"],
                dlg.result["description"],
                dlg.result["priority"],
            )
            if not ok:
                messagebox.showerror("Ошибка", msg, parent=self)
            self.refresh()

    def delete_task(self, task):
        if messagebox.askyesno("Удаление", f"Удалить задачу «{task.title}»?", parent=self):
            self.manager.delete_task(task.id)
            self.refresh()

    def on_close(self):
        self.manager.close()
        self.destroy()


# ── Точка входа ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = App()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
