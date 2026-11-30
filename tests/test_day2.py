from unittest.mock import patch

import requests

from exercises.day2.http_basics import (
    fetch_response,
    get_with_timeout,
    is_ok,
    update_resource,
)


def test_fetch_response_sends_get_request() -> None:
    url = "https://example.com"
    response = requests.Response()

    with patch("exercises.day2.http_basics.requests.get", return_value=response) as get:
        assert fetch_response(url) is response

    get.assert_called_once_with(url, timeout=5.0)


def test_is_ok_checks_for_exactly_200() -> None:
    response = requests.Response()
    response.status_code = 200
    assert is_ok(response) is True

    response.status_code = 201
    assert is_ok(response) is False


def test_get_with_timeout_handles_timeout() -> None:
    url = "https://example.com"

    with patch(
        "exercises.day2.http_basics.requests.get",
        side_effect=requests.exceptions.Timeout,
    ) as get:
        assert get_with_timeout(url) == "Request timed out"

    get.assert_called_once_with(url, timeout=3.0)


def test_update_resource_sends_json_with_put() -> None:
    url = "https://example.com/posts/1"
    payload = {"id": 1, "title": "Updated title"}
    response = requests.Response()
    response.status_code = 200

    with patch("exercises.day2.http_basics.requests.put", return_value=response) as put:
        assert update_resource(url, payload) == 200

    put.assert_called_once_with(url, json=payload, timeout=5.0)
