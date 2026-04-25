from functools import lru_cache
from typing import Optional

from pydantic import field_validator

from pydantic_settings import BaseSettings, SettingsConfigDict


INSECURE_JWT_SECRETS = {
    "change-me",
    "change-this-secret-key",
}


class Settings(BaseSettings):
    app_name: str = "CHris API"
    app_version: str = "0.1.0"
    debug: bool = False
    api_v1_str: str = "/api/v1"
    database_url: Optional[str] = None
    db_echo: bool = False
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cloudinary_cloud_name: Optional[str] = None
    cloudinary_api_key: Optional[str] = None
    cloudinary_api_secret: Optional[str] = None
    cloudinary_folder: str = "chris"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @field_validator("jwt_secret_key")
    @classmethod
    def validate_jwt_secret_key(cls, value: str) -> str:
        cleaned_value = value.strip()
        if not cleaned_value:
            raise ValueError("JWT_SECRET_KEY is required.")
        if cleaned_value in INSECURE_JWT_SECRETS:
            raise ValueError("JWT_SECRET_KEY must be replaced with a secure value.")
        if len(cleaned_value) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters long.")
        return cleaned_value

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
