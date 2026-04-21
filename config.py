"""
Bazaar AI — Application Configuration
Uses pydantic-settings to load from environment variables / .env file.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Firebase
    firebase_service_account_json: str = ""
    firebase_credentials_base64: str = ""

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    # CORS
    frontend_url: str = "http://bazaar-ai-plum.vercel.app"
    extra_origins: str = "" # Comma-separated list

    # Environment
    environment: str = "development"

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"

    @property
    def allowed_origins(self) -> list[str]:
        origins = [
            "http://localhost:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:3001",
            self.frontend_url,
            "https://bazaar-ai-plum.vercel.app",
        ]
        
        # Add extra origins if provided
        if self.extra_origins:
            extra = [o.strip() for o in self.extra_origins.split(",") if o.strip()]
            origins.extend(extra)
            
        return list(set(o for o in origins if o))


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
