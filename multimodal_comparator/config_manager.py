#!/usr/bin/env python3
"""
Configuration Manager for Medical AI System
مدير التكوين لنظام الذكاء الاصطناعي الطبي
"""

import os
import json
import yaml
from typing import Dict, Any, Optional, Union, List
from pathlib import Path
from dataclasses import dataclass, asdict
import logging

@dataclass
class DatabaseConfig:
    """Database configuration"""
    type: str = 'sqlite'
    url: str = 'medical_ai.db'
    host: str = 'localhost'
    port: int = 5432
    username: str = 'postgres'
    password: str = 'password'
    database: str = 'medical_ai'
    pool_size: int = 10
    max_overflow: int = 20
    echo: bool = False

@dataclass
class APIConfig:
    """API configuration"""
    secret_key: str = 'your-secret-key-here'
    host: str = '0.0.0.0'
    port: int = 8080
    debug: bool = False
    cors_origins: list = None
    timeout: int = 30
    max_request_size: int = 16 * 1024 * 1024  # 16MB
    
    def __post_init__(self):
        if self.cors_origins is None:
            self.cors_origins = ['http://localhost:3000', 'http://localhost:8080']

@dataclass
class ServicesConfig:
    """Services configuration"""
    frontend_url: str = 'http://localhost:3000'
    api_gateway_url: str = 'http://localhost:8081'
    ml_models_url: str = 'http://localhost:5001'
    flask_backend_url: str = 'http://localhost:8080'
    fastapi_clinical_url: str = 'http://localhost:8000'

@dataclass
class MLConfig:
    """Machine Learning configuration"""
    models_path: str = 'models'
    training_data_path: str = 'training_data'
    batch_size: int = 32
    learning_rate: float = 0.001
    epochs: int = 100
    validation_split: float = 0.2
    model_save_interval: int = 10

@dataclass
class LoggingConfig:
    """Logging configuration"""
    level: str = 'INFO'
    file: str = 'logs/medical_ai_system.log'
    max_size: int = 10 * 1024 * 1024  # 10MB
    backup_count: int = 5
    format: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format: str = '%Y-%m-%d %H:%M:%S'

@dataclass
class SecurityConfig:
    """Security configuration"""
    enable_encryption: bool = True
    enable_rate_limiting: bool = True
    max_requests_per_minute: int = 100
    session_timeout: int = 3600
    password_min_length: int = 8
    enable_two_factor: bool = False
    ip_whitelist: list = None
    ip_blacklist: list = None
    
    def __post_init__(self):
        if self.ip_whitelist is None:
            self.ip_whitelist = []
        if self.ip_blacklist is None:
            self.ip_blacklist = []

@dataclass
class MonitoringConfig:
    """Monitoring configuration"""
    enable_monitoring: bool = True
    monitoring_interval: int = 60
    enable_alerts: bool = True
    alert_email: str = None
    enable_metrics: bool = True
    metrics_retention_days: int = 30

@dataclass
class BackupConfig:
    """Backup configuration"""
    enable_backup: bool = True
    backup_interval: int = 24
    backup_retention_days: int = 30
    backup_location: str = 'backups'
    enable_encryption: bool = True

@dataclass
class ErrorHandlingConfig:
    """Error handling configuration"""
    enable_error_handling: bool = True
    max_error_history: int = 10000
    enable_retry: bool = True
    max_retries: int = 3
    retry_delay: float = 1.0
    enable_circuit_breaker: bool = True

class ConfigManager:
    """Advanced configuration manager"""
    
    def __init__(self, config_file: str = None):
        self.logger = logging.getLogger('config_manager')
        self.config_file = config_file or 'config/medical_ai_config.json'
        
        # Initialize default configurations
        self.database = DatabaseConfig()
        self.api = APIConfig()
        self.services = ServicesConfig()
        self.ml = MLConfig()
        self.logging = LoggingConfig()
        self.security = SecurityConfig()
        self.monitoring = MonitoringConfig()
        self.backup = BackupConfig()
        self.error_handling = ErrorHandlingConfig()
        
        # Load configuration
        self.load_config()
    
    def load_config(self):
        """Load configuration from file and environment"""
        # Load from file if exists
        if os.path.exists(self.config_file):
            self._load_from_file()
        
        # Override with environment variables
        self._load_from_environment()
        
        # Create config directory if it doesn't exist
        config_dir = Path(self.config_file).parent
        config_dir.mkdir(parents=True, exist_ok=True)
    
    def _load_from_file(self):
        """Load configuration from file"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                if self.config_file.endswith('.yaml') or self.config_file.endswith('.yml'):
                    config_data = yaml.safe_load(f)
                else:
                    config_data = json.load(f)
            
            self._apply_config_data(config_data)
            self.logger.info(f"Configuration loaded from {self.config_file}")
            
        except Exception as e:
            self.logger.error(f"Failed to load configuration from file: {e}")
    
    def _load_from_environment(self):
        """Load configuration from environment variables"""
        # Database
        self.database.type = os.getenv('DATABASE_TYPE', self.database.type)
        self.database.url = os.getenv('DATABASE_URL', self.database.url)
        self.database.host = os.getenv('DATABASE_HOST', self.database.host)
        self.database.port = int(os.getenv('DATABASE_PORT', self.database.port))
        self.database.username = os.getenv('DATABASE_USERNAME', self.database.username)
        self.database.password = os.getenv('DATABASE_PASSWORD', self.database.password)
        self.database.database = os.getenv('DATABASE_NAME', self.database.database)
        
        # API
        self.api.secret_key = os.getenv('API_SECRET_KEY', self.api.secret_key)
        self.api.host = os.getenv('API_HOST', self.api.host)
        self.api.port = int(os.getenv('API_PORT', self.api.port))
        self.api.debug = os.getenv('API_DEBUG', 'false').lower() == 'true'
        
        # Security
        self.security.enable_encryption = os.getenv('ENABLE_ENCRYPTION', 'true').lower() == 'true'
        self.security.enable_rate_limiting = os.getenv('ENABLE_RATE_LIMITING', 'true').lower() == 'true'
        self.security.max_requests_per_minute = int(os.getenv('MAX_REQUESTS_PER_MINUTE', self.security.max_requests_per_minute))
        self.security.session_timeout = int(os.getenv('SESSION_TIMEOUT', self.security.session_timeout))
        self.security.password_min_length = int(os.getenv('PASSWORD_MIN_LENGTH', self.security.password_min_length))
        self.security.enable_two_factor = os.getenv('ENABLE_TWO_FACTOR', 'false').lower() == 'true'
        
        # Monitoring
        self.monitoring.enable_monitoring = os.getenv('ENABLE_MONITORING', 'true').lower() == 'true'
        self.monitoring.monitoring_interval = int(os.getenv('MONITORING_INTERVAL', self.monitoring.monitoring_interval))
        self.monitoring.enable_alerts = os.getenv('ENABLE_ALERTS', 'true').lower() == 'true'
        self.monitoring.alert_email = os.getenv('ALERT_EMAIL', self.monitoring.alert_email)
        self.monitoring.enable_metrics = os.getenv('ENABLE_METRICS', 'true').lower() == 'true'
        self.monitoring.metrics_retention_days = int(os.getenv('METRICS_RETENTION_DAYS', self.monitoring.metrics_retention_days))
        
        # Backup
        self.backup.enable_backup = os.getenv('ENABLE_BACKUP', 'true').lower() == 'true'
        self.backup.backup_interval = int(os.getenv('BACKUP_INTERVAL', self.backup.backup_interval))
        self.backup.backup_retention_days = int(os.getenv('BACKUP_RETENTION_DAYS', self.backup.backup_retention_days))
        self.backup.backup_location = os.getenv('BACKUP_LOCATION', self.backup.backup_location)
        self.backup.enable_encryption = os.getenv('BACKUP_ENCRYPTION', 'true').lower() == 'true'
        
        # Error handling
        self.error_handling.enable_error_handling = os.getenv('ENABLE_ERROR_HANDLING', 'true').lower() == 'true'
        self.error_handling.max_error_history = int(os.getenv('MAX_ERROR_HISTORY', self.error_handling.max_error_history))
        self.error_handling.enable_retry = os.getenv('ENABLE_RETRY', 'true').lower() == 'true'
        self.error_handling.max_retries = int(os.getenv('MAX_RETRIES', self.error_handling.max_retries))
        self.error_handling.retry_delay = float(os.getenv('RETRY_DELAY', self.error_handling.retry_delay))
        self.error_handling.enable_circuit_breaker = os.getenv('ENABLE_CIRCUIT_BREAKER', 'true').lower() == 'true'
        
        # Logging
        self.logging.level = os.getenv('LOG_LEVEL', self.logging.level)
        self.logging.file = os.getenv('LOG_FILE', self.logging.file)
        
        self.logger.info("Configuration loaded from environment variables")
    
    def _apply_config_data(self, config_data: Dict[str, Any]):
        """Apply configuration data to config objects"""
        if 'database' in config_data:
            db_data = config_data['database']
            self.database = DatabaseConfig(**db_data)
        
        if 'api' in config_data:
            api_data = config_data['api']
            self.api = APIConfig(**api_data)
        
        if 'services' in config_data:
            services_data = config_data['services']
            self.services = ServicesConfig(**services_data)
        
        if 'ml' in config_data:
            ml_data = config_data['ml']
            self.ml = MLConfig(**ml_data)
        
        if 'logging' in config_data:
            logging_data = config_data['logging']
            self.logging = LoggingConfig(**logging_data)
        
        if 'security' in config_data:
            security_data = config_data['security']
            self.security = SecurityConfig(**security_data)
        
        if 'monitoring' in config_data:
            monitoring_data = config_data['monitoring']
            self.monitoring = MonitoringConfig(**monitoring_data)
        
        if 'backup' in config_data:
            backup_data = config_data['backup']
            self.backup = BackupConfig(**backup_data)
        
        if 'error_handling' in config_data:
            error_data = config_data['error_handling']
            self.error_handling = ErrorHandlingConfig(**error_data)
    
    def save_config(self, config_file: str = None):
        """Save configuration to file"""
        file_path = config_file or self.config_file
        
        try:
            config_data = self.to_dict()
            
            with open(file_path, 'w', encoding='utf-8') as f:
                if file_path.endswith('.yaml') or file_path.endswith('.yml'):
                    yaml.dump(config_data, f, default_flow_style=False, indent=2)
                else:
                    json.dump(config_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Configuration saved to {file_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to save configuration: {e}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            'database': asdict(self.database),
            'api': asdict(self.api),
            'services': asdict(self.services),
            'ml': asdict(self.ml),
            'logging': asdict(self.logging),
            'security': asdict(self.security),
            'monitoring': asdict(self.monitoring),
            'backup': asdict(self.backup),
            'error_handling': asdict(self.error_handling)
        }
    
    def validate_config(self) -> Dict[str, List[str]]:
        """Validate configuration and return any issues"""
        issues = {}
        
        # Validate database config
        if self.database.type not in ['sqlite', 'postgresql', 'mysql']:
            issues.setdefault('database', []).append('Invalid database type')
        
        if self.database.type == 'sqlite' and not self.database.url:
            issues.setdefault('database', []).append('SQLite database URL is required')
        
        # Validate API config
        if not self.api.secret_key or self.api.secret_key == 'your-secret-key-here':
            issues.setdefault('api', []).append('API secret key must be set')
        
        if self.api.port < 1 or self.api.port > 65535:
            issues.setdefault('api', []).append('Invalid API port')
        
        # Validate security config
        if self.security.password_min_length < 6:
            issues.setdefault('security', []).append('Password minimum length should be at least 6')
        
        if self.security.max_requests_per_minute < 1:
            issues.setdefault('security', []).append('Max requests per minute should be at least 1')
        
        # Validate monitoring config
        if self.monitoring.monitoring_interval < 10:
            issues.setdefault('monitoring', []).append('Monitoring interval should be at least 10 seconds')
        
        # Validate backup config
        if self.backup.backup_retention_days < 1:
            issues.setdefault('backup', []).append('Backup retention days should be at least 1')
        
        return issues
    
    def get_config_summary(self) -> Dict[str, Any]:
        """Get configuration summary"""
        return {
            'database_type': self.database.type,
            'api_port': self.api.port,
            'api_debug': self.api.debug,
            'security_enabled': self.security.enable_encryption,
            'monitoring_enabled': self.monitoring.enable_monitoring,
            'backup_enabled': self.backup.enable_backup,
            'error_handling_enabled': self.error_handling.enable_error_handling,
            'log_level': self.logging.level,
            'validation_issues': self.validate_config()
        }
    
    def create_default_config(self, config_file: str = None):
        """Create default configuration file"""
        file_path = config_file or self.config_file
        
        # Create config directory
        config_dir = Path(file_path).parent
        config_dir.mkdir(parents=True, exist_ok=True)
        
        # Save default configuration
        self.save_config(file_path)
        
        self.logger.info(f"Default configuration created at {file_path}")

# Global config manager instance
config_manager = None

def get_config_manager() -> ConfigManager:
    """Get global config manager instance"""
    global config_manager
    if config_manager is None:
        config_manager = ConfigManager()
    return config_manager

def init_config_manager(config_file: str = None) -> ConfigManager:
    """Initialize config manager"""
    global config_manager
    config_manager = ConfigManager(config_file)
    return config_manager

def main():
    """Main function for testing"""
    print("⚙️ Medical AI System - Configuration Manager")
    print("=" * 50)
    
    # Initialize config manager
    config = ConfigManager()
    
    # Show configuration summary
    summary = config.get_config_summary()
    print("\n📋 Configuration Summary:")
    for key, value in summary.items():
        if key != 'validation_issues':
            print(f"  {key}: {value}")
    
    # Show validation issues
    issues = summary['validation_issues']
    if issues:
        print("\n⚠️ Configuration Issues:")
        for section, section_issues in issues.items():
            print(f"  {section}:")
            for issue in section_issues:
                print(f"    - {issue}")
    else:
        print("\n✅ Configuration is valid")
    
    # Save configuration
    config.save_config()
    print(f"\n💾 Configuration saved to {config.config_file}")

if __name__ == '__main__':
    main()
