import pytest

from exercises.day5.product import Product
from exercises.day5.repository import (
    FakeSlowRepository,
    InMemoryProductRepository,
    ProductNotFoundError,
    ProductRepository,
    total_stock,
)
from exercises.day5.service import ProductService
from exercises.day5.unit_of_work import UnitOfWork


@pytest.mark.parametrize(("qty", "expected_stock"), [(3, 7), (10, 0)])
def test_reduce_stock(qty: int, expected_stock: int) -> None:
    product = Product(1, "Keyboard", 25.0, 10)

    product.reduce_stock(qty)

    assert product.stock == expected_stock


def test_reduce_stock_rejects_more_than_available() -> None:
    product = Product(1, "Keyboard", 25.0, 10)

    with pytest.raises(ValueError, match="Insufficient stock"):
        product.reduce_stock(11)

    assert product.stock == 10


def test_product_repository_cannot_be_instantiated() -> None:
    with pytest.raises(TypeError, match="abstract class"):
        ProductRepository()


def test_repository_lists_all_added_products() -> None:
    repository = InMemoryProductRepository()
    mouse = Product(1, "Mouse", 10.0, 5)
    keyboard = Product(2, "Keyboard", 25.0, 10)
    monitor = Product(3, "Monitor", 150.0, 3)

    repository.add(mouse)
    repository.add(keyboard)
    repository.add(monitor)

    assert repository.list_all() == [mouse, keyboard, monitor]


def test_repository_lists_no_products_when_empty() -> None:
    repository = InMemoryProductRepository()

    assert repository.list_all() == []


def test_repository_get_returns_added_product() -> None:
    repository = InMemoryProductRepository()
    mouse = Product(1, "Mouse", 10.0, 5)

    repository.add(mouse)

    assert repository.get(1) is mouse


@pytest.mark.parametrize(
    "repository_class",
    [InMemoryProductRepository, FakeSlowRepository],
)
def test_repository_get_raises_for_missing_id(
    repository_class: type[ProductRepository],
) -> None:
    repository = repository_class()

    with pytest.raises(ProductNotFoundError, match="^Product 999 not found$"):
        repository.get(999)


def test_update_product_price() -> None:
    repository = InMemoryProductRepository()
    repository.add(Product(1, "Mouse", 10.0, 5))

    repository.update(Product(1, "Mouse", 12.0, 5))

    mouse = repository.get(1)
    assert mouse is not None
    assert mouse.price == 12.0


def test_remove_product() -> None:
    repository = InMemoryProductRepository()
    repository.add(Product(2, "Keyboard", 25.0, 10))

    repository.remove(2)

    with pytest.raises(ProductNotFoundError, match="^Product 2 not found$"):
        repository.get(2)


@pytest.mark.parametrize(
    "repository_class",
    [InMemoryProductRepository, FakeSlowRepository],
)
def test_total_stock_works_with_either_repository(
    repository_class: type[ProductRepository],
) -> None:
    repository = repository_class()
    repository.add(Product(1, "Mouse", 10.0, 5))
    repository.add(Product(2, "Keyboard", 25.0, 10))

    assert total_stock(repository) == 15


@pytest.mark.parametrize(("threshold", "expected"), [(6, True), (5, False)])
def test_service_checks_low_stock(threshold: int, expected: bool) -> None:
    repository = InMemoryProductRepository()
    repository.add(Product(1, "Mouse", 10.0, 5))
    service = ProductService(repository)

    assert service.is_low_stock(1, threshold) is expected


def test_repository_lists_products_by_category() -> None:
    repository = InMemoryProductRepository()
    mouse = Product(1, "Mouse", 10.0, 5, category="electronics")
    repository.add(mouse)
    chair = Product(2, "Chair", 30.0, 10, category="furniture")
    repository.add(chair)

    assert repository.list_by_category("electronics") == [mouse]
    assert repository.list_by_category("furniture") == [chair]


@pytest.mark.parametrize(
    "repository_class",
    [InMemoryProductRepository, FakeSlowRepository],
)
def test_unit_of_work_keeps_changes_on_success(
    repository_class: type[ProductRepository],
) -> None:
    repository = repository_class()
    mouse = Product(1, "Mouse", 10.0, 5)

    with UnitOfWork(repository) as uow:
        uow.repo.add(mouse)
        ProductService(uow.repo).restock(1, 5)

    assert repository.get(1).stock == 10


@pytest.mark.parametrize(
    "repository_class",
    [InMemoryProductRepository, FakeSlowRepository],
)
def test_unit_of_work_restores_products_on_error(
    repository_class: type[ProductRepository],
) -> None:
    repository = repository_class()
    repository.add(Product(1, "Mouse", 10.0, 5))

    with (
        pytest.raises(ValueError, match="^cancel changes$"),
        UnitOfWork(repository) as uow,
    ):
        ProductService(uow.repo).restock(1, 5)
        uow.repo.add(Product(2, "Chair", 30.0, 10))
        raise ValueError("cancel changes")

    assert [product.id for product in repository.list_all()] == [1]
    assert repository.get(1).stock == 5
