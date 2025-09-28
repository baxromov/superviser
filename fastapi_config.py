"""Configuration settings for FastAPI integration."""

import os
from typing import Optional
from pydantic import BaseSettings


class FastAPIConfig(BaseSettings):
    """Configuration settings for FastAPI integration."""

    # Server settings
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = False
    workers: int = 1

    # API settings
    title: str = "Multi-Agent System API"
    description: str = "API for interacting with the multi-agent system"
    version: str = "1.0.0"

    # CORS settings
    allow_origins: list = ["*"]
    allow_credentials: bool = True
    allow_methods: list = ["*"]
    allow_headers: list = ["*"]

    # Logging settings
    log_level: str = "INFO"

    # Multi-agent system settings
    recursion_limit: int = 15
    conversation_history_limit: int = 20

    # Security settings (optional)
    api_key_header: Optional[str] = None
    api_key: Optional[str] = None

    class Config:
        env_file = ".env"
        env_prefix = "FASTAPI_"


# Global config instance
config = FastAPIConfig()