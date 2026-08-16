from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    project_name: str = Field(alias="PROJECT_NAME")
    version: str = Field(alias="VERSION")
    environment: str = Field(alias="ENVIRONMENT")
    debug: bool = Field(alias="DEBUG")

    api_host: str = Field(alias="API_HOST")
    api_port: int = Field(alias="API_PORT")

    mongodb_uri: str = Field(alias="MONGODB_URI")
    database_name: str = Field(alias="DATABASE_NAME")

    jwt_secret_key: str = Field(alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(
        alias="ACCESS_TOKEN_EXPIRE_MINUTES"
    )
    refresh_token_expire_days: int = Field(
        alias="REFRESH_TOKEN_EXPIRE_DAYS"
    )

    redis_url: str = Field(alias="REDIS_URL")

    allowed_origins: str = Field(alias="ALLOWED_ORIGINS")

    smtp_host: str = Field(default="smtp.gmail.com", alias="SMTP_HOST")
    smtp_port: int = Field(default=587, alias="SMTP_PORT")
    smtp_username: str | None = Field(default=None, alias="SMTP_USERNAME")
    smtp_password: str | None = Field(default=None, alias="SMTP_PASSWORD")

    yahoo_finance_api_key: str | None = Field(default=None, alias="YAHOO_FINANCE_API_KEY")
    alpha_vantage_api_key: str | None = Field(default=None, alias="ALPHA_VANTAGE_API_KEY")

    model_path: str = Field(default="../ml/models", alias="MODEL_PATH")
    model_version: str = Field(default="v1", alias="MODEL_VERSION")

    google_client_id: str | None = Field(default=None, alias="GOOGLE_CLIENT_ID")
    google_client_secret: str | None = Field(default=None, alias="GOOGLE_CLIENT_SECRET")
    google_redirect_uri: str = Field(
        default="http://127.0.0.1:5173/api/auth/google/callback",
        alias="GOOGLE_REDIRECT_URI",
    )
    frontend_url: str = Field(
        default="http://127.0.0.1:5173", alias="FRONTEND_URL"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()


settings = get_settings()
