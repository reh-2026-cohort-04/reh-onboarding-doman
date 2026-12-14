from abc import ABC, abstractmethod

from exercises.day5.task import Task


class TaskRepository(ABC):
    @abstractmethod
    def add(self, task: Task) -> None:
        """Save a task by its ID."""

    @abstractmethod
    def get(self, task_id: int) -> Task:
        """Return the task with this ID."""


class InMemoryTaskRepository(TaskRepository):
    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}

    def add(self, task: Task) -> None:
        self._tasks[task.id] = task

    def get(self, task_id: int) -> Task:
        return self._tasks[task_id]
