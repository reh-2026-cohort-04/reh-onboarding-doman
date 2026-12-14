from exercises.day5.product import Product
from exercises.day5.repository import ProductRepository


class ProductService:
    """Apply stock rules using a product repository."""

    def __init__(self, repository: ProductRepository) -> None:
        self._repository = repository

    def restock(self, product_id: int, qty: int) -> None:
        """Add a positive quantity to an existing product's stock."""
        if qty <= 0:
            raise ValueError("Quantity must be positive")

        product = self._repository.get(product_id)
        product.stock += qty
        self._repository.add(product)

    def is_low_stock(self, product_id: int, threshold: int) -> bool:
        """Return whether stock is strictly below the threshold."""
        product = self._repository.get(product_id)
        return product.stock < threshold

    def _get_product(self, product_id: int) -> Product:
        """Find a product or raise an error if its ID is missing."""
        product = self._repository.get(product_id)
        if product is None:
            raise KeyError(product_id)
        return product
