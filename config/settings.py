"""Environment configuration. Override the URLs to run the same suite elsewhere."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    web_url: str
    api_url: str
    api_timeout_seconds: float


def load_settings() -> Settings:
    return Settings(
        web_url=os.getenv("TOOLSHOP_WEB_URL", "https://practicesoftwaretesting.com").rstrip("/"),
        api_url=os.getenv("TOOLSHOP_API_URL", "https://api.practicesoftwaretesting.com").rstrip("/"),
        api_timeout_seconds=float(os.getenv("TOOLSHOP_API_TIMEOUT", "20")),
    )
