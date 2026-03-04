"""
config.py
---------
Application-wide configuration loaded from environment variables.
"""

from pydantic import BaseModel


class Settings(BaseModel):
    """Central settings for the API Analyzer backend."""

    app_name: str = "Universal AI API Analyzer"
    app_version: str = "1.0.0"
    debug: bool = False

    # CORS
    allowed_origins: list = ["http://localhost:3000", "http://localhost:5173"]

    # Request timeouts (seconds)
    request_timeout: int = 30
    latency_test_timeout: int = 15


settings = Settings()
