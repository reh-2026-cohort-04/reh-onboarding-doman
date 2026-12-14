from exercises.day5.product import Product
from exercises.day5.repository import InMemoryProductRepository
from exercises.day5.service import ProductService

repository = InMemoryProductRepository()
repository.add(Product(1, "Mouse", 10.0, 5))
service = ProductService(repository)

service.restock(1, 5)
print(repository.get(1).stock)
print(service.is_low_stock(1, 6))
