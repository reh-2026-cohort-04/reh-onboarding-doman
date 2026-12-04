from collections.abc import Callable


class BankAccount:
    """Track a balance and check large withdrawals for fraud."""

    def __init__(self, balance: int, fraud_check: Callable[[int], bool]) -> None:
        self.balance = balance
        self._fraud_check = fraud_check

    def deposit(self, amount: int) -> None:
        """Add a positive amount to the balance."""
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self.balance += amount

    def withdraw(self, amount: int) -> None:
        """Deduct an amount after checking funds and fraud approval."""
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > self.balance:
            raise ValueError("Insufficient funds")
        if amount > 1_000 and not self._fraud_check(amount):
            raise ValueError("Withdrawal rejected")
        self.balance -= amount
