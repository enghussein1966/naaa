#!/usr/bin/env python3
"""
Consolidated Configuration Management
Unified settings with environment variable support and no duplicate enums
"""

from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import List, Optional
from pathlib import Path
import os
from enum import Enum

class EnvironmentEnum(str, Enum):
    """Single source of truth for environment values"""
    DEVELOPMENT = "development"
    TESTING = "testing" 
    STAGING = "staging"
    PRODUCTION = "production"

class LogLevelEnum(str, Enum):
    """Single source of truth for log levels"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class ConsolidatedSettings(BaseSettings):
    """
    Consolidated application settings with environment variable support
    This replaces all scattered config files and removes duplication
    """
    
    # Application
    app_name: str = "Multimodal Comparator"
    app_version: str = "2.0.0"
    environment: EnvironmentEnum = EnvironmentEnum.DEVELOPMENT
    debug: bool = True
    
    # Database
    database_url: str = Field(
        default="sqlite+aiosqlite:///./multimodal_comparator.db",
        description="Database connection URL"
    )
    
    # Security
    secret_key: str = Field(
        default="your-super-secret-key-change-in-production-please",
        description="Secret key for encryption"
    )
    jwt_secret_key: str = Field(
        default="your-jwt-secret-key-change-in-production-please",
        description="JWT secret key"
    )
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    
    # File Upload
    max_file_size: int = 500_000_000  # 500MB
    upload_folder: str = "uploads"
    
    # CORS
    allowed_origins: List[str] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:5000", 
            "http://localhost:8000",
            "http://127.0.0.1:3000"
        ]
    )
    
    # API
    api_v1_prefix: str = "/api"
    docs_url: str = "/docs"
    redoc_url: str = "/redoc"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Monitoring
    enable_metrics: bool = True
    metrics_port: int = 9090
    
    # Redis (Optional)
    redis_url: Optional[str] = "redis://localhost:6379/0"
    
    # Email (Optional)
    smtp_server: Optional[str] = None
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    email_from: str = "noreply@multimodal-comparator.local"
    
    # Logging
    log_level: LogLevelEnum = LogLevelEnum.INFO
    log_file: str = "logs/app.log"
    
    # Performance
    worker_processes: int = 1
    max_workers: int = 4
    
    # Models
    models_directory: str = "models"
    enable_gpu: bool = False
    model_cache_size: int = 1000
    
    @validator("allowed_origins", pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @validator("upload_folder")
    def create_upload_folder(cls, v):
        Path(v).mkdir(parents=True, exist_ok=True)
        return v
    
    @validator("models_directory")
    def create_models_directory(cls, v):
        Path(v).mkdir(parents=True, exist_ok=True)
        return v
    
    @validator("log_file")
    def create_log_directory(cls, v):
        Path(v).parent.mkdir(parents=True, exist_ok=True)
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

# Global settings instance
_settings: Optional[ConsolidatedSettings] = None

def get_settings() -> ConsolidatedSettings:
    """
    Get application settings (singleton pattern)
    """
    global _settings
    if _settings is None:
        _settings = ConsolidatedSettings()
    return _settings

def reload_settings():
    """
    Reload settings from environment/file
    """
    global _settings
    _settings = None
    return get_settings()