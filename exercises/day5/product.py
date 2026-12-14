class Product:
    """Represent a product and its available stock."""

    def __init__(
        self,
        id: int,
        name: str,
        price: float,
        stock: int,
        category: str = "uncategorized",
    ) -> None:
        self.id = id
        self.name = name
        self.price = price
        self.stock = stock
        self.category = category

    def reduce_stock(self, qty: int) -> None:
        """Remove a positive quantity without taking stock below zero."""
        if qty <= 0:
            raise ValueError("Quantity must be positive")
        if qty > self.stock:
            raise ValueError("Insufficient stock")

        self.stock -= qty
