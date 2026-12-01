from collections.abc import Callable


def make_counter() -> Callable[[], int]:
    """Create a counter that increments each time it is called."""
    count = 0

    def counter() -> int:
        nonlocal count
        count += 1
        return count

    return counter


if __name__ == "__main__":
    counter = make_counter()
    print(counter())
    print(counter())
    print(counter())
