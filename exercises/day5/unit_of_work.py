from copy import deepcopy
from types import TracebackType
from typing import Self

from exercises.day5.product import Product
from exercises.day5.repository import ProductRepository


class UnitOfWork:
    """Keep repository changes on success and restore them on failure."""

    def __init__(self, repository: ProductRepository) -> None:
        self.repo = repository
        self._snapshots: list[list[Product]] = []

    def __enter__(self) -> Self:
        self._snapshots.append(deepcopy(self.repo.list_all()))
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        snapshot = self._snapshots.pop()
        if exc_type is not None:
            self.repo.restore(snapshot)
