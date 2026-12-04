import os


def get_api_key() -> str:
    """Read the API key from the environment."""
    return os.environ["API_KEY"]
