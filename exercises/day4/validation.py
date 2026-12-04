def validate_age(age: int) -> None:
    """Raise ValueError if age is negative."""
    if age < 0:
        raise ValueError("Age cannot be negative")
