from collections.abc import Callable, Iterable, Iterator
from functools import wraps
from time import perf_counter
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


def log_call(function: Callable[P, R]) -> Callable[P, R]:
    """Print the function's name before calling it."""

    @wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"Calling {function.__name__}...")
        return function(*args, **kwargs)

    return wrapper


@log_call
def add(a: int, b: int) -> int:
    """Return the sum of two integers."""
    return a + b


def repeat(n: int) -> Callable[[Callable[P, R]], Callable[P, list[R]]]:
    """Create a decorator that calls a function n times."""

    def decorator(function: Callable[P, R]) -> Callable[P, list[R]]:
        @wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> list[R]:
            return [function(*args, **kwargs) for _ in range(n)]

        return wrapper

    return decorator


@repeat(3)
def roll() -> int:
    """Return a fixed roll for the exercise."""
    return 4


def timer(function: Callable[P, R]) -> Callable[P, R]:
    """Print how long the function takes and return its result."""

    @wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = perf_counter()
        result = function(*args, **kwargs)
        elapsed = perf_counter() - start
        print(f"{function.__name__}() executed in {elapsed:.4f}s")
        return result

    return wrapper


def memoize(function: Callable[P, R]) -> Callable[P, R]:
    """Cache results for calls with hashable arguments."""
    cache: dict[tuple[object, ...], R] = {}

    @wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        key = (args, tuple(sorted(kwargs.items())))
        if key not in cache:
            cache[key] = function(*args, **kwargs)
        return cache[key]

    return wrapper


@timer
def slow() -> int:
    """Sum the integers from 0 through 999,999."""
    return sum(range(1_000_000))


@memoize
def fib(n: int) -> int:
    """Return the nth Fibonacci number, starting at zero."""
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


def validate_positive(function: Callable[P, R]) -> Callable[P, R]:
    """Reject negative integer and float arguments before calling the function."""

    @wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        for value in (*args, *kwargs.values()):
            if isinstance(value, (int, float)) and value < 0:
                raise ValueError("Numeric arguments must be non-negative.")

        return function(*args, **kwargs)

    return wrapper


@validate_positive
def withdraw(amount: float) -> str:
    """Return a message for the example withdrawal."""
    return f"Withdrawing {amount}"


def handle_errors(
    exception_type: type[Exception], fallback: R
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Catch the specified exception and return a fallback value."""

    def decorator(function: Callable[P, R]) -> Callable[P, R]:
        @wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            try:
                return function(*args, **kwargs)
            except exception_type as error:
                print(f"Error caught: {error}")
                return fallback

        return wrapper

    return decorator


@handle_errors(ZeroDivisionError, fallback=0)
def divide(a: float, b: float) -> float:
    """Divide a by b."""
    return a / b


@timer
@validate_positive
def process(n: int) -> int:
    """Double a non-negative number."""
    return n * 2


@validate_positive
@timer
def process_validation_first(n: int) -> int:
    """Double a non-negative number after validating it first."""
    return n * 2


def retry(times: int) -> Callable[[Callable[P, Iterator[R]]], Callable[P, Iterator[R]]]:
    """Retry reading a generator up to the given number of attempts."""
    if times < 1:
        raise ValueError("At least one attempt is required.")

    def decorator(function: Callable[P, Iterator[R]]) -> Callable[P, Iterator[R]]:
        @wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> Iterator[R]:
            for attempt in range(1, times + 1):
                try:
                    records = list(function(*args, **kwargs))
                except ValueError:
                    if attempt == times:
                        raise
                    print(f"Retrying ({attempt}/{times})...")
                else:
                    yield from records
                    return

        return wrapper

    return decorator


@retry(3)
def read_records(data: Callable[[], Iterable[str]]) -> Iterator[str]:
    """Strip whitespace from records and reject blank entries."""
    for raw_record in data():
        record = raw_record.strip()
        if not record:
            raise ValueError("Blank record.")
        yield record


if __name__ == "__main__":
    print(add(2, 3))
    print(add.__name__)
    print(add.__doc__)
    print(roll())
    print(slow())

    timed_fib = timer(fib)
    print(timed_fib(30))
    print(timed_fib(30))

    print(withdraw(100))

    try:
        print(withdraw(amount=-50))
    except ValueError as error:
        print(f"ValueError: {error}")

    print(divide(10, 2))
    print(divide(10, 0))

    print("Timer started")
    for demo in (process, process_validation_first):
        print(f"\n{demo.__name__}(-5)")
        try:
            demo(-5)
        except ValueError as error:
            print(f"ValueError: {error}")

    batches = iter([[" Alice ", " "], [" Alice ", " Bob "]])
    print(list(read_records(lambda: next(batches))))
