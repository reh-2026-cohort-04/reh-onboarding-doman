import pytest


@pytest.fixture
def sample_user() -> dict[str, str | int]:
    """Provide a sample user for tests."""
    return {"name": "Alice", "age": 30}
