class Task:
    """Represent a task and its completion status."""

    def __init__(self, id: int, title: str) -> None:
        self.id = id
        self.title = title
        self.completed = False
