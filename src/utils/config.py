"""
Configuration management for F0tron.

Loads configuration from YAML files and environment variables.
Environment variables take precedence over config files.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

# Load environment variables
load_dotenv()


class Config(BaseSettings):
    """
    Application configuration.

    Automatically loads from .env file and environment variables.
    """

    # Application
    app_name: str = Field(default="F0tron", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=False, alias="DEBUG")

    # API Keys - Market Data
    alpha_vantage_api_key: Optional[str] = Field(
        default=None, alias="ALPHA_VANTAGE_API_KEY"
    )
    finnhub_api_key: Optional[str] = Field(default=None, alias="FINNHUB_API_KEY")
    polygon_api_key: Optional[str] = Field(default=None, alias="POLYGON_API_KEY")
    yahoo_finance_api_key: Optional[str] = Field(
        default=None, alias="YAHOO_FINANCE_API_KEY"
    )

    # API Keys - News
    news_api_key: Optional[str] = Field(default=None, alias="NEWS_API_KEY")
    benzinga_api_key: Optional[str] = Field(default=None, alias="BENZINGA_API_KEY")

    # API Keys - Social
    twitter_bearer_token: Optional[str] = Field(
        default=None, alias="TWITTER_BEARER_TOKEN"
    )
    reddit_client_id: Optional[str] = Field(default=None, alias="REDDIT_CLIENT_ID")
    reddit_client_secret: Optional[str] = Field(
        default=None, alias="REDDIT_CLIENT_SECRET"
    )

    # API Keys - AI
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(
        default="gpt-4-turbo-preview", alias="OPENAI_MODEL"
    )
    anthropic_api_key: Optional[str] = Field(default=None, alias="ANTHROPIC_API_KEY")
    anthropic_model: str = Field(
        default="claude-3-opus-20240229", alias="ANTHROPIC_MODEL"
    )

    # Google Sheets
    google_sheets_credentials_file: Optional[str] = Field(
        default=None, alias="GOOGLE_SHEETS_CREDENTIALS_FILE"
    )
    google_sheet_id: Optional[str] = Field(default=None, alias="GOOGLE_SHEET_ID")
    google_sheet_name: str = Field(
        default="Pre-Market Analysis", alias="GOOGLE_SHEET_NAME"
    )

    # Cache
    cache_backend: str = Field(default="sqlite", alias="CACHE_BACKEND")
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    sqlite_cache_file: str = Field(
        default="cache/f0tron_cache.db", alias="SQLITE_CACHE_FILE"
    )
    cache_ttl: int = Field(default=300, alias="CACHE_TTL")
    enable_caching: bool = Field(default=True, alias="ENABLE_CACHING")

    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_file: str = Field(default="logs/f0tron.log", alias="LOG_FILE")
    log_json: bool = Field(default=False, alias="LOG_JSON")

    # Application Settings
    top_n_gainers: int = Field(default=20, alias="TOP_N_GAINERS")
    min_stock_price: float = Field(default=1.0, alias="MIN_STOCK_PRICE")
    max_stock_price: float = Field(default=500.0, alias="MAX_STOCK_PRICE")
    min_volume: int = Field(default=100000, alias="MIN_VOLUME")

    # Performance
    max_concurrent_requests: int = Field(
        default=10, alias="MAX_CONCURRENT_REQUESTS"
    )
    request_timeout: int = Field(default=10, alias="REQUEST_TIMEOUT")
    max_retries: int = Field(default=3, alias="MAX_RETRIES")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Singleton config instance
_config_instance: Optional[Config] = None
_yaml_config: Optional[Dict[str, Any]] = None


def load_yaml_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    """Load configuration from YAML file."""
    global _yaml_config

    if _yaml_config is not None:
        return _yaml_config

    config_file = Path(config_path)
    if not config_file.exists():
        return {}

    with open(config_file, "r") as f:
        _yaml_config = yaml.safe_load(f)

    return _yaml_config


def get_config() -> Config:
    """Get configuration instance (singleton)."""
    global _config_instance

    if _config_instance is None:
        _config_instance = Config()

    return _config_instance


def get_yaml_value(key_path: str, default: Any = None) -> Any:
    """
    Get value from YAML config using dot notation.

    Args:
        key_path: Dot-separated path (e.g., 'data.providers')
        default: Default value if key not found

    Returns:
        Configuration value
    """
    config = load_yaml_config()
    keys = key_path.split(".")

    value = config
    for key in keys:
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            return default

    return value
