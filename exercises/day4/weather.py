import requests


def get_weather(city: str) -> int:
    """Return the city's temperature from the weather response."""
    response = requests.get(
        "https://example.com/weather",
        params={"city": city},
        timeout=5,
    )
    response.raise_for_status()
    return int(response.json()["temp"])
