"""Skladište zadataka u memoriji. Nema baze: podaci nestaju kad se servis ugasi."""

from datetime import datetime, timezone

from app import sat
from app.kvarovi import kvar_aktivan
from app.models import Task, TaskCreate, TaskUpdate


class TaskStorage:
    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id = 1

    def create(self, data: TaskCreate) -> Task:
        task = Task(
            id=self._next_id,
            title=data.title,
            description=data.description,
            done=False,
            created_at=datetime.now(timezone.utc),
        )
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def list_all(self) -> list[Task]:
        if kvar_aktivan("usporenje"):
            # KVAR (tema II-7): simulira algoritam čije vreme raste sa kvadratom
            # broja zadataka. Sa 10 zadataka to je 0,2 s, sa 50 već 5 s.
            sat.spavaj(0.002 * len(self._tasks) ** 2)
        return list(self._tasks.values())

    def get(self, task_id: int) -> Task | None:
        return self._tasks.get(task_id)

    def update(self, task_id: int, data: TaskUpdate) -> Task | None:
        if kvar_aktivan("pad"):
            # KVAR (tema II-7): [] umesto .get() baca KeyError za nepostojeći id,
            # pa servis vraća 500 umesto 404.
            task = self._tasks[task_id]
        else:
            task = self._tasks.get(task_id)
        if task is None:
            return None
        # exclude_unset: uzimamo samo polja koja je klijent zaista poslao
        changes = data.model_dump(exclude_unset=True)
        updated = task.model_copy(update=changes)
        self._tasks[task_id] = updated
        return updated

    def delete(self, task_id: int) -> bool:
        return self._tasks.pop(task_id, None) is not None

    def clear(self) -> None:
        self._tasks.clear()
        self._next_id = 1
