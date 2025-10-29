from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    docling_url: str | None = None
    elastic_url: str | None = None
    elastic_user: str | None = None
    elastic_password: str | None = None
    elastic_index_name: str | None = None
    aristote_api_url: str | None = None
    aristote_api_key: str | None = None
    aristote_model_name: str = "casperhansen/llama-3.3-70b-instruct-awq"
    target_hour: int | None = 8
    target_minute: int | None = 0

    model_config = SettingsConfigDict(env_file=".env")


@lru_cache
def get_settings() -> Settings:
    """
    Get the settings from the environment variables
    """
    return Settings()
