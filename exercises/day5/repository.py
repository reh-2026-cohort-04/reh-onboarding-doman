from abc import ABC, abstractmethod

from exercises.day5.product import Product


class ProductNotFoundError(LookupError):
    """Raised when a product ID is missing from the repository."""


class ProductRepository(ABC):
    """Define the operations every product repository must provide."""

    @abstractmethod
    def add(self, product: Product) -> None:
        """Store a product."""

    @abstractmethod
    def get(self, product_id: int) -> Product:
        """Return the product with this ID or raise ProductNotFoundError."""

    @abstractmethod
    def list_all(self) -> list[Product]:
        """Return all stored products."""

    @abstractmethod
    def restore(self, products: list[Product]) -> None:
        """Replace the repository contents with a saved snapshot."""

    def list_by_category(self, category: str) -> list[Product]:
        """Return all stored products in the given category."""
        return [p for p in self.list_all() if p.category == category]


class InMemoryProductRepository(ProductRepository):
    """Store products in a dictionary keyed by product ID."""

    def __init__(self) -> None:
        self._products: dict[int, Product] = {}

    def add(self, product: Product) -> None:
        """Store a product under its ID."""
        self._products[product.id] = product

    def get(self, product_id: int) -> Product:
        """Look up a product by ID."""
        product = self._products.get(product_id)
        if product is None:
            raise ProductNotFoundError(f"Product {product_id} not found")
        return product

    def list_all(self) -> list[Product]:
        """Return all stored products."""
        return list(self._products.values())

    def restore(self, products: list[Product]) -> None:
        """Restore products in the ID-keyed dictionary."""
        self._products = {product.id: product for product in products}

    def update(self, product: Product) -> None:
        """Replace an existing product with the same ID."""
        if product.id not in self._products:
            raise KeyError(product.id)

        self._products[product.id] = product

    def remove(self, product_id: int) -> None:
        """Remove a product by ID if it exists."""
        self._products.pop(product_id, None)


class FakeSlowRepository(ProductRepository):
    """Store products in a list and search one product at a time."""

    def __init__(self) -> None:
        self._products: list[Product] = []

    def add(self, product: Product) -> None:
        """Store a product, replacing any entry with the same ID."""
        for index, existing in enumerate(self._products):
            if existing.id == product.id:
                self._products[index] = product
                return
        self._products.append(product)

    def get(self, product_id: int) -> Product:
        """Find a product by checking each stored product's ID."""
        for product in self._products:
            if product.id == product_id:
                return product
        raise ProductNotFoundError(f"Product {product_id} not found")

    def list_all(self) -> list[Product]:
        """Return a list of all stored products."""
        return self._products.copy()

    def restore(self, products: list[Product]) -> None:
        """Restore products in the ordered list."""
        self._products = products.copy()


def total_stock(repository: ProductRepository) -> int:
    """Add up the stock of every product in the repository."""
    total = 0
    for product in repository.list_all():
        total += product.stock
    return total
