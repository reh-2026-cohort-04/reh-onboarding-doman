from collections.abc import Callable


def notify_user(to: str, send_email: Callable[[str, str], None]) -> None:
    """Send a welcome notification to the given address."""
    send_email(to, "Welcome")
