from unittest.mock import Mock

import pytest

from exercises.day4.bank_account import BankAccount


@pytest.fixture
def fraud_check() -> Mock:
    """Provide a fake fraud checker that approves by default."""
    return Mock(return_value=True)


@pytest.fixture
def account(fraud_check: Mock) -> BankAccount:
    """Give each test a fresh account with a balance of 2,000."""
    return BankAccount(balance=2_000, fraud_check=fraud_check)


@pytest.mark.parametrize("amount", [1, 100, 500])
def test_deposit_increases_balance(account: BankAccount, amount: int) -> None:
    account.deposit(amount)

    assert account.balance == 2_000 + amount


@pytest.mark.parametrize("amount", [1, 500, 1_000])
def test_withdraw_at_or_below_threshold(
    account: BankAccount, fraud_check: Mock, amount: int
) -> None:
    account.withdraw(amount)

    assert account.balance == 2_000 - amount
    fraud_check.assert_not_called()


def test_withdraw_above_threshold(account: BankAccount, fraud_check: Mock) -> None:
    account.withdraw(1_001)

    assert account.balance == 999
    fraud_check.assert_called_once_with(1_001)


def test_overdraft_preserves_balance(account: BankAccount, fraud_check: Mock) -> None:
    with pytest.raises(ValueError, match="Insufficient funds"):
        account.withdraw(2_001)

    assert account.balance == 2_000
    fraud_check.assert_not_called()


def test_rejected_withdrawal_preserves_balance(
    account: BankAccount, fraud_check: Mock
) -> None:
    fraud_check.return_value = False

    with pytest.raises(ValueError, match="Withdrawal rejected"):
        account.withdraw(1_001)

    assert account.balance == 2_000
    fraud_check.assert_called_once_with(1_001)
