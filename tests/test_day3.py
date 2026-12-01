from itertools import islice
from runpy import run_path
from unittest.mock import Mock

import pytest

from exercises.day3 import decorators, generators
from exercises.day3.closures import make_counter


def test_01_count_up_to_includes_the_last_number() -> None:
    assert list(generators.count_up_to(4)) == [1, 2, 3, 4]


def test_02_generator_expression_prints_three_even_squares(
    capsys: pytest.CaptureFixture[str],
) -> None:
    run_path(generators.__file__, run_name="__main__")

    lines = capsys.readouterr().out.splitlines()
    assert lines[4:7] == ["4", "16", "36"]


def test_03_fibonacci_yields_the_first_six_numbers() -> None:
    assert list(islice(generators.fibonacci(), 6)) == [0, 1, 1, 2, 3, 5]


def test_04_pipeline_doubles_numbers_and_skips_invalid_text() -> None:
    lines = generators.read_lines(["10", "-3", "7", "abc"])

    assert list(generators.double_valid_integers(lines)) == [20, -6, 14]


def test_05_counters_have_independent_state() -> None:
    first = make_counter()
    second = make_counter()

    assert [first(), first(), first()] == [1, 2, 3]
    assert second() == 1


def test_06_log_call_prints_the_name_and_returns_the_result(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert decorators.add(2, 3) == 5
    assert capsys.readouterr().out.strip() == "Calling add..."


def test_07_log_call_preserves_name_and_docstring() -> None:
    assert decorators.add.__name__ == "add"
    assert decorators.add.__doc__ == "Return the sum of two integers."


def test_08_repeat_calls_the_function_three_times() -> None:
    calls = Mock(side_effect=[1, 2, 3])
    repeated = decorators.repeat(3)(calls_with_name(calls))

    assert repeated() == [1, 2, 3]
    assert calls.call_count == 3


def calls_with_name(calls: Mock):
    def run() -> int:
        return calls()

    return run


def test_09_timer_prints_elapsed_time_and_preserves_result(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    clock = iter([10.0, 10.25])
    monkeypatch.setattr(decorators, "perf_counter", lambda: next(clock))

    assert decorators.slow() == 499_999_500_000
    assert "slow() executed in 0.2500s" in capsys.readouterr().out


def test_10_memoize_reuses_the_result_for_the_same_input() -> None:
    inputs_seen: list[int] = []

    @decorators.memoize
    def double(value: int) -> int:
        inputs_seen.append(value)
        return value * 2

    assert double(4) == 8
    assert double(4) == 8
    assert double(5) == 10
    assert inputs_seen == [4, 5]
    assert decorators.fib(30) == 832_040


def test_11_validation_rejects_negative_inputs() -> None:
    assert decorators.withdraw(100) == "Withdrawing 100"

    with pytest.raises(ValueError):
        decorators.withdraw(amount=-50)


def test_12_handle_errors_prints_the_error_and_returns_the_fallback(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert decorators.divide(10, 2) == 5.0
    assert decorators.divide(10, 0) == 0
    assert capsys.readouterr().out.strip() == "Error caught: division by zero"


def test_13_decorator_order_changes_whether_the_timer_starts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = Mock(return_value=0.0)
    monkeypatch.setattr(decorators, "perf_counter", clock)

    with pytest.raises(ValueError):
        decorators.process(-5)
    clock.assert_called_once_with()

    clock.reset_mock()
    with pytest.raises(ValueError):
        decorators.process_validation_first(-5)
    clock.assert_not_called()


def test_14_read_records_retries_without_yielding_partial_results(
    capsys: pytest.CaptureFixture[str],
) -> None:
    batches = iter([[" Alice ", " "], [" Alice ", " Bob "]])

    assert list(decorators.read_records(lambda: next(batches))) == ["Alice", "Bob"]
    assert capsys.readouterr().out.strip() == "Retrying (1/3)..."
