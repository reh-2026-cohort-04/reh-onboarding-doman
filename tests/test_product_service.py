import pytest

from exercises.day5.product import Product
from exercises.day5.repository import (
    FakeSlowRepository,
    InMemoryProductRepository,
    ProductRepository,
)
from exercises.day5.service import ProductService


@pytest.mark.parametrize(
    "repository_class",
    [InMemoryProductRepository, FakeSlowRepository],
)
def test_service_restocks_product(
    repository_class: type[ProductRepository],
) -> None:
    repository = repository_class()
    repository.add(Product(1, "Mouse", 10.0, 5))
    service = ProductService(repository)

    service.restock(1, 5)

    mouse = repository.get(1)
    assert mouse is not None
    assert mouse.stock == 10
