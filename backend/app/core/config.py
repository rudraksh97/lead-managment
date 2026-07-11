from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    MAILGUN_API_KEY: Optional[str] = None
    
    # We will use pydantic_settings to load these from .env if present
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
