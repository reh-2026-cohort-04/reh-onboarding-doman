from exercises.day5.task import Task
from exercises.day5.task_repository import TaskRepository


class TaskAlreadyCompletedError(ValueError):
    """Raised when a task has already been completed."""


class TaskService:
    def __init__(self, repository: TaskRepository) -> None:
        self._repository = repository
        self._next_id = 1

    def create_task(self, title: str) -> Task:
        task = Task(self._next_id, title)
        self._repository.add(task)
        self._next_id += 1
        return task

    def update_task(self, task_id: int, title: str) -> None:
        task = self._repository.get(task_id)
        task.title = title
        self._repository.add(task)

    def complete_task(self, task_id: int) -> None:
        task = self._repository.get(task_id)
        if task.completed:
            raise TaskAlreadyCompletedError(f"Task {task_id} is already completed")

        task.completed = True
        self._repository.add(task)
