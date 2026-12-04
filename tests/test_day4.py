from collections.abc import Iterator
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from exercises.day4.calculations import add, average, divide, is_prime
from exercises.day4.notifications import notify_user
from exercises.day4.settings import get_api_key
from exercises.day4.stack import Stack
from exercises.day4.validation import validate_age
from exercises.day4.weather import get_weather


def test_add() -> None:
    assert add(2, 3) == 5


def test_divide_by_zero() -> None:
    with pytest.raises(ZeroDivisionError):
        divide(10, 0)


def test_average() -> None:
    assert average([0.1, 0.2]) == pytest.approx(0.15)


@pytest.mark.parametrize(
    ("n", "expected"),
    [(2, True), (4, False), (17, True), (1, False)],
)
def test_is_prime(n: int, expected: bool) -> None:
    assert is_prime(n) is expected


def test_sample_user(sample_user: dict[str, str | int]) -> None:
    assert sample_user["name"] == "Alice"
    assert sample_user["age"] == 30


@pytest.fixture
def temporary_file(tmp_path: Path) -> Iterator[Path]:
    """Create a text file for the test and delete it afterward."""
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Hello, pytest!", encoding="utf-8")

    yield file_path

    file_path.unlink()


def test_temporary_file(temporary_file: Path) -> None:
    assert temporary_file.read_text(encoding="utf-8") == "Hello, pytest!"


@pytest.fixture(scope="module")
def db_connection() -> dict[str, str | bool]:
    """Provide a fake database connection for this test file."""
    print("Opening fake database connection")
    return {
        "name": "test_db",
        "connected": True,
        "read_only": True,
    }


def test_db_is_connected(db_connection: dict[str, str | bool]) -> None:
    assert db_connection["connected"] is True


def test_db_name(db_connection: dict[str, str | bool]) -> None:
    assert db_connection["name"] == "test_db"


def test_db_is_read_only(db_connection: dict[str, str | bool]) -> None:
    assert db_connection["read_only"] is True


@pytest.fixture
def empty_cart() -> list[str]:
    """Provide a fresh empty cart."""
    return []


@pytest.fixture
def cart_with_items(empty_cart: list[str]) -> list[str]:
    """Add two items to the empty cart."""
    empty_cart.extend(["apple", "banana"])
    return empty_cart


def test_empty_cart(empty_cart: list[str]) -> None:
    assert empty_cart == []


def test_cart_with_items(cart_with_items: list[str]) -> None:
    assert cart_with_items == ["apple", "banana"]


def test_notify_user_sends_welcome_email() -> None:
    mock_send = Mock()

    notify_user("a@test.com", mock_send)

    mock_send.assert_called_once_with("a@test.com", "Welcome")


def test_get_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("API_KEY", "test-key-123")

    assert get_api_key() == "test-key-123"


def test_get_weather_returns_temperature() -> None:
    with patch("exercises.day4.weather.requests.get") as mock_get:
        mock_get.return_value.json.return_value = {"temp": 25}

        assert get_weather("Hanoi") == 25
        mock_get.assert_called_once_with(
            "https://example.com/weather",
            params={"city": "Hanoi"},
            timeout=5,
        )


def test_mock_fails_once_then_succeeds() -> None:
    mock_service = Mock()
    mock_service.side_effect = [
        TimeoutError("Service timed out"),
        "success",
    ]

    with pytest.raises(TimeoutError, match="Service timed out"):
        mock_service()

    assert mock_service() == "success"


@pytest.mark.slow
def test_average_large_list() -> None:
    numbers = [2.0] * 10_000
    assert average(numbers) == pytest.approx(2.0)


@pytest.mark.skip(reason="Test case is still being written")
def test_pending_case() -> None:
    pass


@pytest.mark.xfail(
    reason="bug #123 (exercise): square adds instead of multiplying", strict=True
)
def test_square_known_bug() -> None:
    def square(number: int) -> int:
        return number + number

    assert square(3) == 9


class TestStack:
    @classmethod
    def setup_class(cls) -> None:
        cls.sample_items = (10, 20)

    def setup_method(self) -> None:
        self.stack = Stack()

    def test_push(self) -> None:
        self.stack.push(self.sample_items[0])

        assert self.stack.pop() == 10

    def test_pop(self) -> None:
        for item in self.sample_items:
            self.stack.push(item)

        assert self.stack.pop() == 20
        assert self.stack.pop() == 10

    def test_empty_pop_raises(self) -> None:
        with pytest.raises(IndexError):
            self.stack.pop()


@pytest.fixture(params=["sqlite", "postgres"])
def database_backend(request: pytest.FixtureRequest) -> str:
    """Provide one database backend name per test run."""
    return request.param


def test_database_backend(database_backend: str) -> None:
    assert database_backend in {"sqlite", "postgres"}


def test_validate_age_rejects_negative_age() -> None:
    with pytest.raises(ValueError, match="^Age cannot be negative$"):
        validate_age(-5)


@pytest.fixture
def mock_connection(request: pytest.FixtureRequest) -> Mock:
    """Provide a mock connection and register its cleanup."""
    connection = Mock()

    def close_connection() -> None:
        connection.close()
        print("Mock connection closed")

    request.addfinalizer(close_connection)
    return connection


def test_mock_connection_cleanup(mock_connection: Mock) -> None:
    mock_connection.close.assert_not_called()
