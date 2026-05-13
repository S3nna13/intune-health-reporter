"""Application configuration."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Settings loaded from environment variables."""

    TENANT_ID: str
    CLIENT_ID: str
    CLIENT_SECRET: str
    SENDGRID_API_KEY: str | None = None
    SENDER_EMAIL: str | None = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
