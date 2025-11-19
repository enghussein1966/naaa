"""
Advanced Configuration Management for Multimodal Comparator
نظام إدارة التكوين المتقدم للمقارن متعدد الوسائط

Centralized configuration with environment variable support, validation,
dynamic reconfiguration, and integration with environment detection.
"""

import os
from pathlib import Path
from typing import Optional, List, Dict, Any, Union, Callable
from dataclasses import dataclass, field
from enum import Enum
import json
import yaml
import logging
import threading
import time
from datetime import datetime
from dotenv import load_dotenv
from packaging import version

# Import environment management
try:
    from .environment_manager import EnvironmentManager, EnvironmentProfile
    ENVIRONMENT_MANAGER_AVAILABLE = True
except ImportError:
    ENVIRONMENT_MANAGER_AVAILABLE = False

# Load environment variables
load_dotenv()

class LogLevel(str, Enum):
    """Available log levels"""
    DEBUG = "DEBUG"
    INFO = "INFO" 
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class DatabaseType(str, Enum):
    """Available database types"""
    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"

@dataclass
class ConfigValidationRule:
    """Configuration validation rule"""
    field_path: str
    validator: Callable[[Any], bool]
    error_message: str
    warning_only: bool = False

@dataclass
class ConfigChangeEvent:
    """Configuration change event"""
    field_path: str
    old_value: Any
    new_value: Any
    timestamp: datetime
    source: str  # 'environment', 'file', 'api', 'auto'

class ConfigWatchMode(Enum):
    """Configuration watch modes"""
    NONE = "none"
    FILE_ONLY = "file_only"
    ENVIRONMENT_ONLY = "environment_only"
    ALL = "all"

class Environment(Enum):
    """Application environments"""
    DEVELOPMENT = "development"
    TESTING = "testing"
    STAGING = "staging"
    PRODUCTION = "production"
    """Application environments"""
    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"

@dataclass
class DatabaseConfig:
    """Database configuration"""
    type: DatabaseType = DatabaseType.SQLITE
    url: Optional[str] = None
    host: str = "localhost"
    port: int = 5432
    name: str = "multimodal_comparator"
    user: str = "postgres"
    password: str = ""
    pool_size: int = 5
    max_overflow: int = 10
    pool_timeout: int = 30
    
    def __post_init__(self):
        if not self.url:
            if self.type == DatabaseType.SQLITE:
                self.url = f"sqlite:///data/multimodal_comparator.db"
            else:
                self.url = f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"

@dataclass
class APIConfig:
    """API server configuration"""
    host: str = "127.0.0.1"
    port: int = 8000
    workers: int = 1
    debug: bool = False
    reload: bool = False
    secret_key: str = "change-this-in-production"
    jwt_expiration_hours: int = 24
    cors_origins: List[str] = field(default_factory=lambda: [
        "http://localhost:3000",
        "http://localhost:5173", 
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173"
    ])
    request_timeout: int = 300  # 5 minutes
    max_request_size: int = 100 * 1024 * 1024  # 100MB

@dataclass
class MediaConfig:
    """Media processing configuration"""
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    supported_image_formats: List[str] = field(default_factory=lambda: [
        ".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp", ".gif"
    ])
    supported_video_formats: List[str] = field(default_factory=lambda: [
        ".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv", ".wmv"
    ])
    supported_audio_formats: List[str] = field(default_factory=lambda: [
        ".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma"
    ])
    supported_text_formats: List[str] = field(default_factory=lambda: [
        ".txt", ".md", ".rtf", ".doc", ".docx", ".pdf"
    ])
    
    # Processing limits
    max_concurrent_jobs: int = 3
    job_timeout_seconds: int = 300  # 5 minutes
    chunk_size: int = 8192  # For file uploads

@dataclass
class MLConfig:
    """Machine Learning models configuration"""
    # Model settings
    sentence_transformer_model: str = "all-MiniLM-L6-v2"
    clip_model: str = "ViT-B/32"
    efficientnet_model: str = "efficientnet-b0"
    
    # Processing settings
    batch_size: int = 32
    device: str = "auto"  # auto, cpu, cuda
    enable_gpu: bool = True
    model_cache_dir: str = "models/cache"
    
    # Feature extraction settings
    image_size: int = 224
    max_text_length: int = 512
    audio_sample_rate: int = 22050
    video_fps: int = 1  # frames per second for video analysis

@dataclass
class CacheConfig:
    """Caching configuration"""
    enable_embedding_cache: bool = True
    enable_result_cache: bool = True
    cache_ttl_hours: int = 24
    max_cache_size_mb: int = 1024  # 1GB
    cache_backend: str = "memory"  # memory, redis, file
    redis_url: Optional[str] = None

@dataclass
class LoggingConfig:
    """Logging configuration"""
    level: LogLevel = LogLevel.INFO
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format: str = "%Y-%m-%d %H:%M:%S"
    file_path: Optional[str] = "logs/multimodal_comparator.log"
    max_file_size_mb: int = 10
    backup_count: int = 5
    enable_console: bool = True
    enable_file: bool = True

@dataclass
class SecurityConfig:
    """Security configuration"""
    enable_rate_limiting: bool = True
    rate_limit_requests: int = 100
    rate_limit_period: int = 60  # seconds
    enable_input_validation: bool = True
    max_upload_files: int = 10
    allowed_content_types: List[str] = field(default_factory=lambda: [
        "image/*", "video/*", "audio/*", "text/*", "application/pdf"
    ])

class Config:
    """Advanced configuration class with dynamic updates and environment integration"""
    
    def __init__(self, env: Optional[Environment] = None, watch_mode: ConfigWatchMode = ConfigWatchMode.NONE):
        self.environment = env or Environment(os.getenv("ENVIRONMENT", Environment.DEVELOPMENT.value))
        self.watch_mode = watch_mode
        
        # Application info
        self.app_name = "Multimodal Comparator"
        self.app_version = "2.0.0"
        self.debug = self.environment == Environment.DEVELOPMENT
        
        # Configuration management
        self.config_lock = threading.RLock()
        self.change_listeners: List[Callable[[ConfigChangeEvent], None]] = []
        self.validation_rules: List[ConfigValidationRule] = []
        self.last_update = datetime.now()
        self.update_count = 0
        
        # Environment integration
        self.environment_manager: Optional[EnvironmentManager] = None
        self.environment_profile: Optional[EnvironmentProfile] = None
        
        # Configuration watching
        self.config_watcher_active = False
        self.config_watch_thread: Optional[threading.Thread] = None
        
        # Load configurations
        self._initialize_configurations()
        
        # Setup environment integration
        if ENVIRONMENT_MANAGER_AVAILABLE:
            self._setup_environment_integration()
        
        # Setup configuration watching
        if watch_mode != ConfigWatchMode.NONE:
            self._start_config_watcher()
    
    def _initialize_configurations(self):
        """Initialize all configuration sections"""
        with self.config_lock:
            self.database = self._load_database_config()
            self.api = self._load_api_config()
            self.media = self._load_media_config()
            self.ml = self._load_ml_config()
            self.cache = self._load_cache_config()
            self.logging = self._load_logging_config()
            self.security = self._load_security_config()
            
            # Paths
            self.base_dir = Path(__file__).parent.parent.absolute()
            self.data_dir = self.base_dir / "data"
            self.uploads_dir = self.data_dir / "uploads"
            self.cache_dir = self.data_dir / "cache"
            self.reports_dir = self.data_dir / "reports"
            self.logs_dir = self.base_dir / "logs"
            self.models_dir = self.base_dir / "models"
            
            # Ensure directories exist
            self._ensure_directories()
            
            # Setup validation rules
            self._setup_validation_rules()
    
    def _setup_environment_integration(self):
        """Setup environment manager integration"""
        try:
            self.environment_manager = EnvironmentManager()
            self.environment_profile = self.environment_manager.initialize()
            
            # Apply environment-specific optimizations
            env_optimizations = self.environment_manager.optimize_for_environment()
            self._apply_environment_optimizations(env_optimizations)
            
            # Get environment-specific config
            env_config = self.environment_manager.get_environment_specific_config()
            self._apply_environment_config(env_config)
            
            logging.getLogger(__name__).info("Environment integration setup successful")
            
        except Exception as e:
            logging.getLogger(__name__).warning(f"Environment integration failed: {e}")
    
    def _apply_environment_optimizations(self, optimizations: Dict[str, Any]):
        """Apply environment-specific optimizations"""
        if "batch_size" in optimizations:
            self.ml.batch_size = optimizations["batch_size"]
        
        if "device" in optimizations:
            self.ml.device = optimizations["device"]
        
        if "workers" in optimizations:
            self.api.workers = optimizations["workers"]
        
        if "debug" in optimizations:
            self.debug = optimizations["debug"]
            self.api.debug = optimizations["debug"]
    
    def _apply_environment_config(self, env_config: Dict[str, Any]):
        """Apply environment-specific configuration"""
        if "database" in env_config:
            db_config = env_config["database"]
            for key, value in db_config.items():
                if hasattr(self.database, key):
                    setattr(self.database, key, value)
        
        if "logging" in env_config:
            log_config = env_config["logging"]
            for key, value in log_config.items():
                if hasattr(self.logging, key):
                    setattr(self.logging, key, value)
    
    def _setup_validation_rules(self):
        """Setup configuration validation rules"""
        self.validation_rules = [
            ConfigValidationRule(
                "database.pool_size",
                lambda x: isinstance(x, int) and 1 <= x <= 100,
                "Database pool size must be between 1 and 100"
            ),
            ConfigValidationRule(
                "api.port",
                lambda x: isinstance(x, int) and 1024 <= x <= 65535,
                "API port must be between 1024 and 65535"
            ),
            ConfigValidationRule(
                "media.max_file_size",
                lambda x: isinstance(x, int) and x > 0,
                "Max file size must be positive"
            ),
            ConfigValidationRule(
                "ml.batch_size",
                lambda x: isinstance(x, int) and 1 <= x <= 1024,
                "ML batch size must be between 1 and 1024"
            ),
            ConfigValidationRule(
                "cache.max_cache_size_mb",
                lambda x: isinstance(x, int) and x > 0,
                "Cache size must be positive"
            )
        ]
    
    def _start_config_watcher(self):
        """Start configuration file watcher"""
        if self.config_watcher_active:
            return
        
        self.config_watcher_active = True
        self.config_watch_thread = threading.Thread(
            target=self._config_watcher_loop,
            daemon=True
        )
        self.config_watch_thread.start()
    
    def _config_watcher_loop(self):
        """Configuration watcher main loop"""
        last_env_check = 0
        env_check_interval = 30  # Check environment variables every 30 seconds
        
        while self.config_watcher_active:
            try:
                current_time = time.time()
                
                # Check environment variables periodically
                if (self.watch_mode in [ConfigWatchMode.ENVIRONMENT_ONLY, ConfigWatchMode.ALL] and
                    current_time - last_env_check >= env_check_interval):
                    self._check_environment_changes()
                    last_env_check = current_time
                
                time.sleep(5)  # Check every 5 seconds
                
            except Exception as e:
                logging.getLogger(__name__).error(f"Config watcher error: {e}")
                time.sleep(10)  # Wait longer on error
    
    def _check_environment_changes(self):
        """Check for environment variable changes"""
        # This is a simplified implementation
    def add_change_listener(self, listener: Callable[[ConfigChangeEvent], None]):
        """Add configuration change listener"""
        with self.config_lock:
            self.change_listeners.append(listener)
    
    def remove_change_listener(self, listener: Callable[[ConfigChangeEvent], None]):
        """Remove configuration change listener"""
        with self.config_lock:
            if listener in self.change_listeners:
                self.change_listeners.remove(listener)
    
    def _notify_change_listeners(self, event: ConfigChangeEvent):
        """Notify configuration change listeners"""
        for listener in self.change_listeners:
            try:
                listener(event)
            except Exception as e:
                logging.getLogger(__name__).error(f"Config change listener error: {e}")
    
    def update_config_value(self, field_path: str, value: Any, source: str = "api") -> bool:
        """Update configuration value dynamically"""
        with self.config_lock:
            try:
                # Navigate to the field
                parts = field_path.split('.')
                obj = self
                
                # Navigate to parent object
                for part in parts[:-1]:
                    obj = getattr(obj, part)
                
                # Get old value
                field_name = parts[-1]
                old_value = getattr(obj, field_name)
                
                # Validate new value
                if not self._validate_field_value(field_path, value):
                    return False
                
                # Set new value
                setattr(obj, field_name, value)
                
                # Create change event
                event = ConfigChangeEvent(
                    field_path=field_path,
                    old_value=old_value,
                    new_value=value,
                    timestamp=datetime.now(),
                    source=source
                )
                
                # Notify listeners
                self._notify_change_listeners(event)
                
                # Update metadata
                self.last_update = datetime.now()
                self.update_count += 1
                
                logging.getLogger(__name__).info(f"Config updated: {field_path} = {value}")
                return True
                
            except Exception as e:
                logging.getLogger(__name__).error(f"Failed to update config {field_path}: {e}")
                return False
    
    def _validate_field_value(self, field_path: str, value: Any) -> bool:
        """Validate field value against rules"""
        for rule in self.validation_rules:
            if rule.field_path == field_path:
                try:
                    if not rule.validator(value):
                        if rule.warning_only:
                            logging.getLogger(__name__).warning(f"Validation warning: {rule.error_message}")
                        else:
                            logging.getLogger(__name__).error(f"Validation error: {rule.error_message}")
                            return False
                except Exception as e:
                    logging.getLogger(__name__).error(f"Validation error: {e}")
                    return False
        return True
    
    def validate_all_config(self) -> Dict[str, List[str]]:
        """Validate entire configuration"""
        errors = []
        warnings = []
        
        for rule in self.validation_rules:
            try:
                # Navigate to field value
                parts = rule.field_path.split('.')
                obj = self
                for part in parts:
                    obj = getattr(obj, part)
                
                # Validate
                if not rule.validator(obj):
                    if rule.warning_only:
                        warnings.append(f"{rule.field_path}: {rule.error_message}")
                    else:
                        errors.append(f"{rule.field_path}: {rule.error_message}")
                        
            except Exception as e:
                errors.append(f"{rule.field_path}: Validation failed - {e}")
        
        return {"errors": errors, "warnings": warnings}
    
    def reload_from_environment(self) -> bool:
        """Reload configuration from environment variables"""
        try:
            with self.config_lock:
                # Store old values for change events
                old_config = self.to_dict()
                
                # Reload configurations
                self._initialize_configurations()
                
                # Re-apply environment optimizations if available
                if self.environment_manager:
                    env_optimizations = self.environment_manager.optimize_for_environment()
                    self._apply_environment_optimizations(env_optimizations)
                
                # Generate change events
                new_config = self.to_dict()
                self._generate_change_events(old_config, new_config, "environment")
                
                logging.getLogger(__name__).info("Configuration reloaded from environment")
                return True
                
        except Exception as e:
            logging.getLogger(__name__).error(f"Failed to reload configuration: {e}")
            return False
    
    def _generate_change_events(self, old_config: Dict, new_config: Dict, source: str, prefix: str = ""):
        """Generate change events for configuration differences"""
        for key, new_value in new_config.items():
            field_path = f"{prefix}.{key}" if prefix else key
            
            if isinstance(new_value, dict):
                old_value = old_config.get(key, {})
                if isinstance(old_value, dict):
                    self._generate_change_events(old_value, new_value, source, field_path)
            else:
                old_value = old_config.get(key)
                if old_value != new_value:
                    event = ConfigChangeEvent(
                        field_path=field_path,
                        old_value=old_value,
                        new_value=new_value,
                        timestamp=datetime.now(),
                        source=source
                    )
                    self._notify_change_listeners(event)
    
    def get_config_health(self) -> Dict[str, Any]:
        """Get configuration health status"""
        validation_result = self.validate_all_config()
        
        health_status = {
            "is_healthy": len(validation_result["errors"]) == 0,
            "last_update": self.last_update.isoformat(),
            "update_count": self.update_count,
            "environment": self.environment.value,
            "watch_mode": self.watch_mode.value,
            "validation": validation_result
        }
        
        # Add environment information if available
        if self.environment_manager:
            env_info = self.environment_manager.get_environment_info()
            health_status["environment_info"] = {
                "deployment_type": env_info["profile"]["deployment_type"],
                "system_valid": env_info["validation"]["is_valid"],
                "dependencies_ok": all([
                    env_info["dependencies"]["database_available"],
                    len(env_info["dependencies"]["missing"]) == 0
                ])
            }
        
        return health_status
    
    def export_config(self, format: str = "json", include_sensitive: bool = False) -> str:
        """Export configuration in specified format"""
        config_dict = self.to_dict()
        
        # Remove sensitive information if requested
        if not include_sensitive:
            config_dict = self._remove_sensitive_data(config_dict)
        
        if format.lower() == "yaml":
            return yaml.dump(config_dict, default_flow_style=False)
        elif format.lower() == "json":
            return json.dumps(config_dict, indent=2, ensure_ascii=False)
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def _remove_sensitive_data(self, config_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Remove sensitive data from configuration"""
        sensitive_keys = [
            "password", "secret", "key", "token", "credential"
        ]
        
        def remove_sensitive(obj, path=""):
            if isinstance(obj, dict):
                result = {}
                for key, value in obj.items():
                    key_lower = key.lower()
                    if any(sensitive in key_lower for sensitive in sensitive_keys):
                        result[key] = "***REDACTED***"
                    else:
                        result[key] = remove_sensitive(value, f"{path}.{key}" if path else key)
                return result
            elif isinstance(obj, list):
                return [remove_sensitive(item, f"{path}[{i}]") for i, item in enumerate(obj)]
            else:
                return obj
        
        return remove_sensitive(config_dict)
    
    def stop_config_watcher(self):
        """Stop configuration watcher"""
        self.config_watcher_active = False
        if self.config_watch_thread and self.config_watch_thread.is_alive():
            self.config_watch_thread.join(timeout=5.0)
    
    def _load_database_config(self) -> DatabaseConfig:
        """Load database configuration from environment"""
        return DatabaseConfig(
            type=DatabaseType(os.getenv("DB_TYPE", "sqlite")),
            url=os.getenv("DATABASE_URL"),
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "5432")),
            name=os.getenv("DB_NAME", "multimodal_comparator"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", ""),
            pool_size=int(os.getenv("DB_POOL_SIZE", "5")),
            max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "10"))
        )
    
    def _load_api_config(self) -> APIConfig:
        """Load API configuration from environment"""
        return APIConfig(
            host=os.getenv("API_HOST", "127.0.0.1"),
            port=int(os.getenv("API_PORT", "8000")),
            workers=int(os.getenv("API_WORKERS", "1")),
            debug=os.getenv("API_DEBUG", str(self.debug)).lower() == "true",
            reload=os.getenv("API_RELOAD", str(self.debug)).lower() == "true",
            secret_key=os.getenv("SECRET_KEY", "change-this-in-production"),
            jwt_expiration_hours=int(os.getenv("JWT_EXPIRATION_HOURS", "24")),
            request_timeout=int(os.getenv("REQUEST_TIMEOUT", "300")),
            max_request_size=int(os.getenv("MAX_REQUEST_SIZE", str(100 * 1024 * 1024)))
        )
    
    def _load_media_config(self) -> MediaConfig:
        """Load media configuration from environment"""
        return MediaConfig(
            max_file_size=int(os.getenv("MAX_FILE_SIZE", str(100 * 1024 * 1024))),
            max_concurrent_jobs=int(os.getenv("MAX_CONCURRENT_JOBS", "3")),
            job_timeout_seconds=int(os.getenv("JOB_TIMEOUT", "300")),
            chunk_size=int(os.getenv("UPLOAD_CHUNK_SIZE", "8192"))
        )
    
    def _load_ml_config(self) -> MLConfig:
        """Load ML configuration from environment"""
        return MLConfig(
            sentence_transformer_model=os.getenv("SENTENCE_TRANSFORMER_MODEL", "all-MiniLM-L6-v2"),
            clip_model=os.getenv("CLIP_MODEL", "ViT-B/32"),
            efficientnet_model=os.getenv("EFFICIENTNET_MODEL", "efficientnet-b0"),
            batch_size=int(os.getenv("ML_BATCH_SIZE", "32")),
            device=os.getenv("ML_DEVICE", "auto"),
            enable_gpu=os.getenv("ENABLE_GPU", "true").lower() == "true",
            model_cache_dir=os.getenv("MODEL_CACHE_DIR", "models/cache")
        )
    
    def _load_cache_config(self) -> CacheConfig:
        """Load cache configuration from environment"""
        return CacheConfig(
            enable_embedding_cache=os.getenv("ENABLE_EMBEDDING_CACHE", "true").lower() == "true",
            enable_result_cache=os.getenv("ENABLE_RESULT_CACHE", "true").lower() == "true",
            cache_ttl_hours=int(os.getenv("CACHE_TTL_HOURS", "24")),
            max_cache_size_mb=int(os.getenv("MAX_CACHE_SIZE_MB", "1024")),
            cache_backend=os.getenv("CACHE_BACKEND", "memory"),
            redis_url=os.getenv("REDIS_URL")
        )
    
    def _load_logging_config(self) -> LoggingConfig:
        """Load logging configuration from environment"""
        return LoggingConfig(
            level=LogLevel(os.getenv("LOG_LEVEL", "INFO")),
            file_path=os.getenv("LOG_FILE", "logs/multimodal_comparator.log"),
            max_file_size_mb=int(os.getenv("LOG_MAX_SIZE_MB", "10")),
            backup_count=int(os.getenv("LOG_BACKUP_COUNT", "5")),
            enable_console=os.getenv("LOG_ENABLE_CONSOLE", "true").lower() == "true",
            enable_file=os.getenv("LOG_ENABLE_FILE", "true").lower() == "true"
        )
    
    def _load_security_config(self) -> SecurityConfig:
        """Load security configuration from environment"""
        return SecurityConfig(
            enable_rate_limiting=os.getenv("ENABLE_RATE_LIMITING", "true").lower() == "true",
            rate_limit_requests=int(os.getenv("RATE_LIMIT_REQUESTS", "100")),
            rate_limit_period=int(os.getenv("RATE_LIMIT_PERIOD", "60")),
            enable_input_validation=os.getenv("ENABLE_INPUT_VALIDATION", "true").lower() == "true",
            max_upload_files=int(os.getenv("MAX_UPLOAD_FILES", "10"))
        )
    
    def _ensure_directories(self):
        """Ensure required directories exist"""
        directories = [
            self.data_dir, self.uploads_dir, self.cache_dir,
            self.reports_dir, self.logs_dir, self.models_dir
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def get_file_type(self, filename: str) -> Optional[str]:
        """Determine file type based on extension"""
        ext = Path(filename).suffix.lower()
        
        if ext in self.media.supported_image_formats:
            return "image"
        elif ext in self.media.supported_video_formats:
            return "video"
        elif ext in self.media.supported_audio_formats:
            return "audio"
        elif ext in self.media.supported_text_formats:
            return "text"
        
        return None
    
    def is_allowed_file(self, filename: str) -> bool:
        """Check if a file is allowed based on its extension"""
        return self.get_file_type(filename) is not None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            "app_name": self.app_name,
            "app_version": self.app_version,
            "environment": self.environment.value,
            "debug": self.debug,
            "database": {
                "type": self.database.type.value,
                "host": self.database.host,
                "port": self.database.port,
                "name": self.database.name,
                "pool_size": self.database.pool_size
            },
            "api": {
                "host": self.api.host,
                "port": self.api.port,
                "debug": self.api.debug,
                "workers": self.api.workers
            },
            "media": {
                "max_file_size": self.media.max_file_size,
                "max_concurrent_jobs": self.media.max_concurrent_jobs,
                "supported_formats": {
                    "image": self.media.supported_image_formats,
                    "video": self.media.supported_video_formats,
                    "audio": self.media.supported_audio_formats,
                    "text": self.media.supported_text_formats
                }
            }
        }
    
    def save_to_file(self, filepath: Union[str, Path]):
        """Save configuration to JSON file"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)

# Global configuration instance with enhanced management
_config: Optional[Config] = None
_config_lock = threading.RLock()
_config_callbacks: List[Callable[[Config], None]] = []

def get_config() -> Config:
    """Get the global configuration instance"""
    global _config
    with _config_lock:
        if _config is None:
            _config = Config()
        return _config

def init_config(environment: Optional[Environment] = None, 
               watch_mode: ConfigWatchMode = ConfigWatchMode.NONE,
               force_reinit: bool = False) -> Config:
    """Initialize the global configuration with enhanced options"""
    global _config
    with _config_lock:
        if _config is None or force_reinit:
            # Stop existing watcher if any
            if _config and hasattr(_config, 'stop_config_watcher'):
                _config.stop_config_watcher()
            
            _config = Config(environment, watch_mode)
            
            # Notify callbacks
            for callback in _config_callbacks:
                try:
                    callback(_config)
                except Exception as e:
                    logging.getLogger(__name__).error(f"Config callback error: {e}")
        
        return _config

def add_config_callback(callback: Callable[[Config], None]):
    """Add callback to be called when configuration is initialized"""
    global _config_callbacks
    with _config_lock:
        _config_callbacks.append(callback)
        
        # Call immediately if config already exists
        if _config:
            try:
                callback(_config)
            except Exception as e:
                logging.getLogger(__name__).error(f"Config callback error: {e}")

def remove_config_callback(callback: Callable[[Config], None]):
    """Remove configuration callback"""
    global _config_callbacks
    with _config_lock:
        if callback in _config_callbacks:
            _config_callbacks.remove(callback)

def reload_global_config() -> bool:
    """Reload global configuration from environment"""
    global _config
    with _config_lock:
        if _config:
            return _config.reload_from_environment()
        return False

def update_global_config(field_path: str, value: Any, source: str = "api") -> bool:
    """Update global configuration value"""
    global _config
    with _config_lock:
        if _config:
            return _config.update_config_value(field_path, value, source)
        return False

def get_config_health() -> Dict[str, Any]:
    """Get global configuration health status"""
    global _config
    with _config_lock:
        if _config:
            return _config.get_config_health()
        return {"is_healthy": False, "error": "Configuration not initialized"}

def validate_global_config() -> Dict[str, List[str]]:
    """Validate global configuration"""
    global _config
    with _config_lock:
        if _config:
            return _config.validate_all_config()
        return {"errors": ["Configuration not initialized"], "warnings": []}

# Enhanced convenience accessor with lazy initialization
class ConfigProxy:
    """Proxy for lazy configuration access"""
    
    def __getattr__(self, name):
        config = get_config()
        return getattr(config, name)
    
    def __setattr__(self, name, value):
        config = get_config()
        setattr(config, name, value)

settings = ConfigProxy()