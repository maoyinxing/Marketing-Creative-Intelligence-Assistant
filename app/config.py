"""Settings shared by the API and later workflow modules."""

from functools import lru_cache
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="APP_",
        extra="ignore",
    )

    app_name: str = "Marketing Creative Intelligence Assistant"
    environment: str = "local"
    milvus_uri: str = "storage/milvus_demo.db"
    qwen_api_key: SecretStr | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
