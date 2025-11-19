"""
Configuration module for Multimodal Comparator backend.
"""
import os
from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings using Pydantic BaseSettings."""
    
    # Application
    APP_NAME: str = "Multimodal Comparator API"
    APP_VERSION: str = "2.0.0"
    APP_DESCRIPTION: str = "Advanced multimodal content comparison system"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = True
    LOG_LEVEL: str = "INFO"
    
    # Database
    DATABASE_URL: str = "sqlite:///./multimodal_comparator.db"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # Security
    SECRET_KEY: str = "change-this-super-secret-key-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    ALGORITHM: str = "HS256"
    
    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173,http://127.0.0.1:3000,http://127.0.0.1:5173"
    CORS_CREDENTIALS: bool = True
    CORS_METHODS: str = "*"
    CORS_HEADERS: str = "*"
    
    # File Upload
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE: int = 524288000  # 500MB
    MODEL_CACHE_DIR: str = "models"
    
    # Paths (computed properties)
    @property
    def BASE_DIR(self) -> Path:
        return Path(__file__).resolve().parent.parent.parent
    
    @property
    def DATA_DIR(self) -> Path:
        return self.BASE_DIR / "data"
    
    @property
    def UPLOADS_DIR(self) -> Path:
        return self.DATA_DIR / "uploads"
    
    @property
    def MODELS_DIR(self) -> Path:
        return self.BASE_DIR / "models"
    
    @property
    def CORS_ORIGINS_LIST(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    @property
    def CORS_METHODS_LIST(self) -> List[str]:
        return [method.strip() for method in self.CORS_METHODS.split(",")] if self.CORS_METHODS != "*" else ["*"]
    
    @property
    def CORS_HEADERS_LIST(self) -> List[str]:
        return [header.strip() for header in self.CORS_HEADERS.split(",")] if self.CORS_HEADERS != "*" else ["*"]
    
    def ensure_directories(self):
        """Ensure all required directories exist."""
        directories = [
            self.DATA_DIR,
            self.UPLOADS_DIR,
            self.MODELS_DIR,
            self.BASE_DIR / "logs"
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()

# Ensure directories exist
settings.ensure_directories()

def get_config():
    """Get configuration settings."""
    return settings