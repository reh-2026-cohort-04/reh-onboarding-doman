from exercises.day5.task_repository import InMemoryTaskRepository
from exercises.day5.task_service import TaskAlreadyCompletedError, TaskService

repository = InMemoryTaskRepository()
service = TaskService(repository)

task = service.create_task("Write report")
service.update_task(task.id, "Write final report")
service.complete_task(task.id)

saved_task = repository.get(task.id)
print(f"{saved_task.title}, completed={saved_task.completed}")

try:
    service.complete_task(task.id)
except TaskAlreadyCompletedError as error:
    print(error)
