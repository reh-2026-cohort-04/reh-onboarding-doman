from collections.abc import Iterable, Iterator
from itertools import islice


def count_up_to(n: int) -> Iterator[int]:
    """Yield integers from 1 through n."""
    for number in range(1, n + 1):  # noqa: UP028
        yield number


def fibonacci() -> Iterator[int]:
    """Yield Fibonacci numbers starting with 0 and 1."""
    current, following = 0, 1
    while True:
        yield current
        current, following = following, current + following


def read_lines(lines: Iterable[str]) -> Iterator[str]:
    """Yield one line of text at a time."""
    yield from lines


def double_valid_integers(lines: Iterable[str]) -> Iterator[int]:
    """Yield twice the value of each line that contains an integer."""
    for line in lines:
        try:
            number = int(line)
        except ValueError:
            continue
        yield number * 2


if __name__ == "__main__":
    for number in count_up_to(4):
        print(number)

    squared_evens = (number**2 for number in range(1, 10) if number % 2 == 0)
    print(next(squared_evens))
    print(next(squared_evens))
    print(next(squared_evens))

    for number in islice(fibonacci(), 6):
        print(number)

        lines = read_lines(["10", "-3", "7", "abc"])
    for number in double_valid_integers(lines):
        print(number)
