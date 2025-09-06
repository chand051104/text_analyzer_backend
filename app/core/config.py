from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database settings
    database_url: str = "postgresql://text_analyzer:password@localhost:5432/text_analyzer_db"
    
    # Redis/Celery settings
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"
    
    # Security settings
    secret_key: str = "your-super-secret-key-here-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Application settings
    debug: bool = True
    project_name: str = "Text Analyzer Backend"
    version: str = "1.0.0"
    
    class Config:
        env_file = ".env"


settings = Settings()
