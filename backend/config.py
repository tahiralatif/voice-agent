import os

from dotenv import load_dotenv

load_dotenv()


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"{name} not set")
    return value


def require_non_empty(value: str, name: str = "Value") -> str:
    if not value or not value.strip():
        raise ValueError(f"{name} cannot be empty")
    return value
