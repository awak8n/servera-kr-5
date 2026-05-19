from itertools import count
from threading import Lock
from typing import Optional


class TaskStorage:
    def __init__(self):
        self._tasks: dict[int, dict] = {}
        self._seq = count(start=1)
        self._lock = Lock()

    def _next_id(self) -> int:
        with self._lock:
            return next(self._seq)

    def create(self, data: dict, owner_id: int) -> dict:
        task_id = self._next_id()
        task = {**data, "id": task_id, "owner_id": owner_id}
        self._tasks[task_id] = task
        return task

    def get_by_owner(
        self,
        owner_id: int,
        status: Optional[str] = None,
        min_priority: Optional[int] = None,
    ) -> list[dict]:
        result = [t for t in self._tasks.values() if t["owner_id"] == owner_id]
        if status:
            result = [t for t in result if t["status"] == status]
        if min_priority is not None:
            result = [t for t in result if t["priority"] >= min_priority]
        return result

    def get(self, task_id: int) -> Optional[dict]:
        return self._tasks.get(task_id)

    def update_status(self, task_id: int, status: str) -> Optional[dict]:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        task["status"] = status
        return task

    def delete(self, task_id: int) -> bool:
        return self._tasks.pop(task_id, None) is not None

    def all_tasks(self) -> list[dict]:
        return list(self._tasks.values())

    def clear(self):
        self._tasks.clear()
        self._seq = count(start=1)


_storage = TaskStorage()


def get_storage() -> TaskStorage:
    return _storage
