from pathlib import Path

import requests


def fetch_response(url: str) -> requests.Response:
    """Send a GET request and return the server's response."""
    return requests.get(url, timeout=5.0)


def is_ok(response: requests.Response) -> bool:
    """Return True if the response status is exactly 200."""
    return response.status_code == 200


def read_id(response: requests.Response) -> int:
    """Return the ID from the JSON response."""
    data = response.json()
    return int(data["id"])


def post_json(url: str, payload: dict[str, str]) -> int:
    """Send a JSON payload and return the HTTP status code."""
    response = requests.post(url, json=payload, timeout=5.0)
    return response.status_code


def get_with_timeout(url: str) -> str:
    """Return the response text or a message if the request times out."""
    try:
        response = requests.get(url, timeout=3.0)
        return response.text
    except requests.exceptions.Timeout:
        return "Request timed out"


def get_with_user_agent(url: str) -> requests.Response:
    """Send a GET request with a custom User-Agent header."""
    headers = {"User-Agent": "MyPythonApp"}
    return requests.get(url, headers=headers, timeout=5.0)


def get_with_query(url: str, query: str) -> requests.Response:
    """Send a GET request with a search query."""
    return requests.get(url, params={"q": query}, timeout=5.0)


def get_with_connection_handling(url: str) -> str:
    """Return the response text or a message if the connection fails."""
    try:
        response = requests.get(url, timeout=5.0)
        return response.text
    except requests.exceptions.ConnectionError:
        return "Connection Error occurred"


def get_content_type(response: requests.Response) -> str | None:
    """Return the Content-Type header if the server supplied one."""
    return response.headers.get("Content-Type")


def get_with_bearer_token(url: str, token: str) -> requests.Response:
    """Send a GET request with a Bearer token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(url, headers=headers, timeout=5.0)


def format_weather(data: dict) -> str:
    """Return the city and temperature from a weather response."""
    city = data["name"]
    temperature = data["main"]["temp"]
    return f"City: {city}, Temp: {temperature}"


def download_image(url: str, destination: Path) -> None:
    """Download an image and write its bytes to the destination."""
    with requests.get(url, stream=True, timeout=5.0) as response:
        response.raise_for_status()
        with destination.open("wb") as image_file:
            for chunk in response.iter_content(chunk_size=8192):
                image_file.write(chunk)


def check_http_status(response: requests.Response) -> str:
    """Check whether the response has an HTTP error status."""
    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError:
        return "HTTPError caught"
    return "No HTTP error"


def get_redirect_history(response: requests.Response) -> list[requests.Response]:
    """Return the redirect responses that led to the final response."""
    return response.history


def is_json_response(response: requests.Response) -> bool:
    """Return whether the response declares an application/json media type."""
    content_type = get_content_type(response) or ""
    media_type = content_type.split(";", 1)[0].strip().lower()
    return media_type == "application/json"


def post_form(url: str, fields: dict[str, str]) -> requests.Response:
    """Send form-encoded fields and return the server's response."""
    return requests.post(url, data=fields, timeout=5.0)


def delete_resource(url: str) -> int:
    """Send a DELETE request and return the HTTP status code."""
    response = requests.delete(url, timeout=5.0)
    return response.status_code


def get_with_session(base_url: str) -> requests.Response:
    """Set a cookie, then send another request using the same session."""
    with requests.Session() as session:
        session.headers.update({"User-Agent": "MyPythonApp"})

        cookie_response = session.get(
            f"{base_url}/cookies/set",
            params={"practice": "day2"},
            timeout=5.0,
        )
        cookie_response.raise_for_status()

        response = session.get(f"{base_url}/cookies", timeout=5.0)
        response.raise_for_status()
        return response


def get_cookie_value(response: requests.Response, name: str) -> str | None:
    """Return the named response cookie, if present."""
    return response.cookies.get(name)


def update_resource(url: str, payload: dict[str, str | int]) -> int:
    """Send a PUT request with JSON and return the HTTP status code."""
    response = requests.put(url, json=payload, timeout=5.0)
    return response.status_code


if __name__ == "__main__":
    response = fetch_response("https://api.github.com")
    print(response.text)
    print(is_ok(response))
    print(get_with_connection_handling("https://example.invalid"))
    print("Content-Type:", get_content_type(response))

    auth_response = get_with_bearer_token("https://httpbin.org/bearer", "mytoken")
    auth_response.raise_for_status()
    print("Authenticated:", auth_response.json()["authenticated"])

    repository = fetch_response("https://api.github.com/repos/psf/requests")
    repository.raise_for_status()
    print(read_id(repository))
    status = post_json(
        "https://jsonplaceholder.typicode.com/posts",
        {"name": "Bob"},
    )
    print(f"Status code: {status}")
    print(get_with_timeout("https://httpbin.org/delay/5"))

    custom_response = get_with_user_agent("https://httpbin.org/get")
    print("User-Agent sent:", custom_response.request.headers["User-Agent"])

    query_response = get_with_query("https://httpbin.org/get", "python")
    query_response.raise_for_status()
    print("Request URL:", query_response.url)
    print("Query received:", query_response.json()["args"])

    weather_data = {"main": {"temp": 25}, "name": "Hanoi"}
    print(format_weather(weather_data))

    download_image("https://httpbin.org/image/png", Path("sample_image.png"))
    print("Image saved to disk")

    error_response = fetch_response("https://httpbin.org/status/404")
    print(check_http_status(error_response))

    redirect_response = fetch_response("https://httpbin.org/redirect/1")
    print("Redirect history:", get_redirect_history(redirect_response))
    print("Final URL:", redirect_response.url)

    print("Is JSON:", is_json_response(response))

    form_response = post_form("https://httpbin.org/post", {"key": "value"})
    form_response.raise_for_status()
    print("Form data received:", form_response.json()["form"])

    delete_status = delete_resource("https://jsonplaceholder.typicode.com/posts/1")
    print(f"DELETE status code: {delete_status}")

    session_response = get_with_session("https://httpbin.org")
    print("Session cookies received:", session_response.json()["cookies"])
    print("Session User-Agent:", session_response.request.headers["User-Agent"])

    cookie_response = requests.get(
        "https://httpbin.org/cookies/set",
        params={"practice": "day2"},
        allow_redirects=False,
        timeout=5.0,
    )
    cookie_response.raise_for_status()
    print("Response cookie:", get_cookie_value(cookie_response, "practice"))

    put_status = update_resource(
        "https://jsonplaceholder.typicode.com/posts/1",
        {
            "id": 1,
            "title": "Updated title",
            "body": "Updated post content",
            "userId": 1,
        },
    )
    print(f"PUT status code: {put_status}")
