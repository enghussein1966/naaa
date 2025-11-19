"""
Configuration Schema and Validation System
نظام مخطط التكوين والتحقق من الصحة

Provides comprehensive configuration schema definition, validation,
and type checking for the multimodal comparator application.
"""

import re
import json
import jsonschema
from typing import Dict, List, Any, Optional, Union, Type, get_type_hints
from dataclasses import dataclass, field, fields
from enum import Enum
from pathlib import Path
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ValidationLevel(Enum):
    """Validation severity levels"""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"

@dataclass
class ValidationResult:
    """Configuration validation result"""
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    info: List[str] = field(default_factory=list)
    field_path: str = ""
    
    def add_issue(self, level: ValidationLevel, message: str):
        """Add validation issue"""
        if level == ValidationLevel.ERROR:
            self.errors.append(message)
            self.is_valid = False
        elif level == ValidationLevel.WARNING:
            self.warnings.append(message)
        elif level == ValidationLevel.INFO:
            self.info.append(message)

class ConfigurationSchema:
    """Configuration schema definition and validation"""
    
    def __init__(self):
        self.schema = self._build_schema()
        self.validators = self._build_validators()
        self.environment_requirements = self._build_environment_requirements()
    
    def _build_schema(self) -> Dict[str, Any]:
        """Build JSON schema for configuration"""
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "title": "Multimodal Comparator Configuration",
            "type": "object",
            "properties": {
                "app_name": {
                    "type": "string",
                    "minLength": 1,
                    "maxLength": 100
                },
                "app_version": {
                    "type": "string",
                    "pattern": r"^\d+\.\d+\.\d+$"
                },
                "environment": {
                    "type": "string",
                    "enum": ["development", "testing", "staging", "production"]
                },
                "debug": {
                    "type": "boolean"
                },
                "database": {
                    "type": "object",
                    "properties": {
                        "type": {
                            "type": "string",
                            "enum": ["sqlite", "postgresql"]
                        },
                        "url": {
                            "type": ["string", "null"]
                        },
                        "host": {
                            "type": "string",
                            "format": "hostname"
                        },
                        "port": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 65535
                        },
                        "name": {
                            "type": "string",
                            "minLength": 1,
                            "maxLength": 63
                        },
                        "user": {
                            "type": "string",
                            "minLength": 1
                        },
                        "password": {
                            "type": "string"
                        },
                        "pool_size": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 100
                        },
                        "max_overflow": {
                            "type": "integer",
                            "minimum": 0,
                            "maximum": 100
                        },
                        "pool_timeout": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 300
                        }
                    },
                    "required": ["type", "host", "port", "name"],
                    "additionalProperties": False
                },
                "api": {
                    "type": "object",
                    "properties": {
                        "host": {
                            "type": "string",
                            "anyOf": [
                                {"format": "hostname"},
                                {"format": "ipv4"},
                                {"format": "ipv6"}
                            ]
                        },
                        "port": {
                            "type": "integer",
                            "minimum": 1024,
                            "maximum": 65535
                        },
                        "workers": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 32
                        },
                        "debug": {
                            "type": "boolean"
                        },
                        "reload": {
                            "type": "boolean"
                        },
                        "secret_key": {
                            "type": "string",
                            "minLength": 32
                        },
                        "jwt_expiration_hours": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 168  # 1 week
                        },
                        "cors_origins": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "format": "uri"
                            }
                        },
                        "request_timeout": {
                            "type": "integer",
                            "minimum": 30,
                            "maximum": 3600
                        },
                        "max_request_size": {
                            "type": "integer",
                            "minimum": 1024,
                            "maximum": 1073741824  # 1GB
                        }
                    },
                    "required": ["host", "port", "secret_key"],
                    "additionalProperties": False
                },
                "media": {
                    "type": "object",
                    "properties": {
                        "max_file_size": {
                            "type": "integer",
                            "minimum": 1024,
                            "maximum": 10737418240  # 10GB
                        },
                        "supported_image_formats": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "pattern": r"^\.[a-zA-Z0-9]+$"
                            }
                        },
                        "supported_video_formats": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "pattern": r"^\.[a-zA-Z0-9]+$"
                            }
                        },
                        "supported_audio_formats": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "pattern": r"^\.[a-zA-Z0-9]+$"
                            }
                        },
                        "supported_text_formats": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "pattern": r"^\.[a-zA-Z0-9]+$"
                            }
                        },
                        "max_concurrent_jobs": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 20
                        },
                        "job_timeout_seconds": {
                            "type": "integer",
                            "minimum": 30,
                            "maximum": 3600
                        },
                        "chunk_size": {
                            "type": "integer",
                            "minimum": 1024,
                            "maximum": 1048576  # 1MB
                        }
                    },
                    "required": ["max_file_size", "max_concurrent_jobs"],
                    "additionalProperties": False
                },
                "ml": {
                    "type": "object",
                    "properties": {
                        "sentence_transformer_model": {
                            "type": "string",
                            "minLength": 1
                        },
                        "clip_model": {
                            "type": "string",
                            "minLength": 1
                        },
                        "efficientnet_model": {
                            "type": "string",
                            "minLength": 1
                        },
                        "batch_size": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 1024
                        },
                        "device": {
                            "type": "string",
                            "enum": ["auto", "cpu", "cuda", "mps"]
                        },
                        "enable_gpu": {
                            "type": "boolean"
                        },
                        "model_cache_dir": {
                            "type": "string",
                            "minLength": 1
                        },
                        "image_size": {
                            "type": "integer",
                            "minimum": 32,
                            "maximum": 1024
                        },
                        "max_text_length": {
                            "type": "integer",
                            "minimum": 32,
                            "maximum": 8192
                        },
                        "audio_sample_rate": {
                            "type": "integer",
                            "minimum": 8000,
                            "maximum": 96000
                        },
                        "video_fps": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 60
                        }
                    },
                    "required": ["batch_size", "device"],
                    "additionalProperties": False
                },
                "cache": {
                    "type": "object",
                    "properties": {
                        "enable_embedding_cache": {
                            "type": "boolean"
                        },
                        "enable_result_cache": {
                            "type": "boolean"
                        },
                        "cache_ttl_hours": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 168  # 1 week
                        },
                        "max_cache_size_mb": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 10240  # 10GB
                        },
                        "cache_backend": {
                            "type": "string",
                            "enum": ["memory", "redis", "file"]
                        },
                        "redis_url": {
                            "type": ["string", "null"],
                            "format": "uri"
                        }
                    },
                    "required": ["cache_backend"],
                    "additionalProperties": False
                },
                "logging": {
                    "type": "object",
                    "properties": {
                        "level": {
                            "type": "string",
                            "enum": ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
                        },
                        "format": {
                            "type": "string",
                            "minLength": 1
                        },
                        "date_format": {
                            "type": "string",
                            "minLength": 1
                        },
                        "file_path": {
                            "type": ["string", "null"]
                        },
                        "max_file_size_mb": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 1024
                        },
                        "backup_count": {
                            "type": "integer",
                            "minimum": 0,
                            "maximum": 100
                        },
                        "enable_console": {
                            "type": "boolean"
                        },
                        "enable_file": {
                            "type": "boolean"
                        }
                    },
                    "required": ["level"],
                    "additionalProperties": False
                },
                "security": {
                    "type": "object",
                    "properties": {
                        "enable_rate_limiting": {
                            "type": "boolean"
                        },
                        "rate_limit_requests": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 10000
                        },
                        "rate_limit_period": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 3600
                        },
                        "enable_input_validation": {
                            "type": "boolean"
                        },
                        "max_upload_files": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 100
                        },
                        "allowed_content_types": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "pattern": r"^[a-zA-Z0-9]+(\/[a-zA-Z0-9\*\-\+]+)?$"
                            }
                        }
                    },
                    "additionalProperties": False
                }
            },
            "required": ["app_name", "app_version", "environment"],
            "additionalProperties": False
        }
    
    def _build_validators(self) -> Dict[str, callable]:
        """Build custom validators"""
        return {
            "secret_key_strength": self._validate_secret_key_strength,
            "database_url_format": self._validate_database_url_format,
            "file_extensions": self._validate_file_extensions,
            "model_accessibility": self._validate_model_accessibility,
            "path_exists": self._validate_path_exists,
            "port_availability": self._validate_port_availability,
            "memory_requirements": self._validate_memory_requirements
        }
    
    def _build_environment_requirements(self) -> Dict[str, Dict[str, Any]]:
        """Build environment-specific requirements"""
        return {
            "development": {
                "required_features": ["debug"],
                "optional_features": ["gpu", "redis"],
                "min_memory_gb": 2,
                "recommended_memory_gb": 4
            },
            "testing": {
                "required_features": ["database"],
                "optional_features": ["redis"],
                "min_memory_gb": 2,
                "recommended_memory_gb": 4
            },
            "staging": {
                "required_features": ["database", "redis", "ssl"],
                "optional_features": ["gpu"],
                "min_memory_gb": 4,
                "recommended_memory_gb": 8
            },
            "production": {
                "required_features": ["database", "redis", "ssl", "monitoring"],
                "optional_features": ["gpu"],
                "min_memory_gb": 8,
                "recommended_memory_gb": 16
            }
        }
    
    def validate_config(self, config_dict: Dict[str, Any]) -> ValidationResult:
        """Validate configuration against schema"""
        result = ValidationResult(is_valid=True)
        
        try:
            # JSON Schema validation
            jsonschema.validate(config_dict, self.schema)
            result.add_issue(ValidationLevel.INFO, "JSON schema validation passed")
            
        except jsonschema.ValidationError as e:
            result.add_issue(ValidationLevel.ERROR, f"Schema validation failed: {e.message}")
            result.field_path = ".".join(str(p) for p in e.absolute_path)
        
        except jsonschema.SchemaError as e:
            result.add_issue(ValidationLevel.ERROR, f"Schema error: {e.message}")
        
        # Custom validations
        self._run_custom_validations(config_dict, result)
        
        # Environment-specific validations
        if "environment" in config_dict:
            self._validate_environment_requirements(config_dict, result)
        
        return result
    
    def _run_custom_validations(self, config_dict: Dict[str, Any], result: ValidationResult):
        """Run custom validation rules"""
        
        # Validate secret key strength
        if "api" in config_dict and "secret_key" in config_dict["api"]:
            if not self.validators["secret_key_strength"](config_dict["api"]["secret_key"]):
                result.add_issue(
                    ValidationLevel.WARNING,
                    "API secret key should be more complex for production use"
                )
        
        # Validate database URL format
        if "database" in config_dict:
            db_config = config_dict["database"]
            if "url" in db_config and db_config["url"]:
                if not self.validators["database_url_format"](db_config["url"], db_config.get("type")):
                    result.add_issue(
                        ValidationLevel.ERROR,
                        "Database URL format is invalid for the specified database type"
                    )
        
        # Validate file extensions
        if "media" in config_dict:
            media_config = config_dict["media"]
            for format_type in ["image", "video", "audio", "text"]:
                key = f"supported_{format_type}_formats"
                if key in media_config:
                    if not self.validators["file_extensions"](media_config[key]):
                        result.add_issue(
                            ValidationLevel.WARNING,
                            f"Some {format_type} file extensions may not be supported"
                        )
        
        # Validate model accessibility
        if "ml" in config_dict:
            ml_config = config_dict["ml"]
            for model_key in ["sentence_transformer_model", "clip_model", "efficientnet_model"]:
                if model_key in ml_config:
                    if not self.validators["model_accessibility"](ml_config[model_key]):
                        result.add_issue(
                            ValidationLevel.WARNING,
                            f"Model {ml_config[model_key]} may not be accessible"
                        )
    
    def _validate_environment_requirements(self, config_dict: Dict[str, Any], result: ValidationResult):
        """Validate environment-specific requirements"""
        environment = config_dict.get("environment", "development")
        
        if environment not in self.environment_requirements:
            result.add_issue(ValidationLevel.WARNING, f"Unknown environment: {environment}")
            return
        
        requirements = self.environment_requirements[environment]
        
        # Check required features
        for feature in requirements.get("required_features", []):
            if not self._check_feature_availability(config_dict, feature):
                result.add_issue(
                    ValidationLevel.ERROR,
                    f"Required feature '{feature}' not properly configured for {environment}"
                )
        
        # Check memory requirements
        min_memory = requirements.get("min_memory_gb", 0)
        if min_memory > 0:
            # This would need to be enhanced to check actual system memory
            result.add_issue(
                ValidationLevel.INFO,
                f"Minimum {min_memory}GB RAM required for {environment} environment"
            )
    
    def _check_feature_availability(self, config_dict: Dict[str, Any], feature: str) -> bool:
        """Check if a feature is properly configured"""
        feature_checks = {
            "debug": lambda c: c.get("debug", False),
            "database": lambda c: "database" in c and c["database"].get("type"),
            "redis": lambda c: "cache" in c and c["cache"].get("cache_backend") == "redis",
            "ssl": lambda c: "api" in c and c["api"].get("host", "").startswith("https"),
            "gpu": lambda c: "ml" in c and c["ml"].get("enable_gpu", False),
            "monitoring": lambda c: True  # Would need actual monitoring check
        }
        
        check_func = feature_checks.get(feature)
        return check_func(config_dict) if check_func else True
    
    # Custom validator implementations
    def _validate_secret_key_strength(self, secret_key: str) -> bool:
        """Validate secret key strength"""
        if len(secret_key) < 32:
            return False
        
        # Check for complexity
        has_upper = any(c.isupper() for c in secret_key)
        has_lower = any(c.islower() for c in secret_key)
        has_digit = any(c.isdigit() for c in secret_key)
        has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in secret_key)
        
        return sum([has_upper, has_lower, has_digit, has_special]) >= 3
    
    def _validate_database_url_format(self, url: str, db_type: str) -> bool:
        """Validate database URL format"""
        if db_type == "sqlite":
            return url.startswith("sqlite:///") or url.endswith(".db")
        elif db_type == "postgresql":
            return url.startswith("postgresql://") or url.startswith("postgres://")
        return True
    
    def _validate_file_extensions(self, extensions: List[str]) -> bool:
        """Validate file extensions format"""
        for ext in extensions:
            if not re.match(r"^\.[a-zA-Z0-9]+$", ext):
                return False
        return True
    
    def _validate_model_accessibility(self, model_name: str) -> bool:
        """Validate model accessibility (simplified)"""
        # In a real implementation, this would check if the model can be downloaded
        # or is available in the model cache
        return len(model_name) > 0 and not model_name.startswith("invalid/")
    
    def _validate_path_exists(self, path: str) -> bool:
        """Validate path exists"""
        return Path(path).exists()
    
    def _validate_port_availability(self, port: int) -> bool:
        """Validate port availability (simplified)"""
        # In a real implementation, this would check if the port is actually available
        return 1024 <= port <= 65535
    
    def _validate_memory_requirements(self, config_dict: Dict[str, Any]) -> bool:
        """Validate memory requirements"""
        # This would be enhanced to check actual system memory against requirements
        return True
    
    def generate_config_template(self, environment: str = "development") -> Dict[str, Any]:
        """Generate configuration template for specific environment"""
        template = {
            "app_name": "Multimodal Comparator",
            "app_version": "2.0.0",
            "environment": environment,
            "debug": environment == "development",
            "database": {
                "type": "sqlite" if environment == "development" else "postgresql",
                "host": "localhost",
                "port": 5432,
                "name": "multimodal_comparator",
                "user": "postgres",
                "password": "change-me",
                "pool_size": 5 if environment == "development" else 10
            },
            "api": {
                "host": "127.0.0.1",
                "port": 8000,
                "workers": 1 if environment == "development" else 4,
                "debug": environment == "development",
                "secret_key": "change-this-in-production-use-strong-key",
                "jwt_expiration_hours": 24
            },
            "media": {
                "max_file_size": 104857600,  # 100MB
                "max_concurrent_jobs": 3,
                "job_timeout_seconds": 300
            },
            "ml": {
                "batch_size": 16 if environment == "development" else 32,
                "device": "auto",
                "enable_gpu": True
            },
            "cache": {
                "enable_embedding_cache": True,
                "enable_result_cache": True,
                "cache_ttl_hours": 24,
                "cache_backend": "memory" if environment == "development" else "redis"
            },
            "logging": {
                "level": "DEBUG" if environment == "development" else "INFO",
                "enable_console": True,
                "enable_file": True
            },
            "security": {
                "enable_rate_limiting": environment == "production",
                "enable_input_validation": True
            }
        }
        
        return template
    
    def get_schema_documentation(self) -> Dict[str, Any]:
        """Get schema documentation"""
        return {
            "schema": self.schema,
            "environment_requirements": self.environment_requirements,
            "validation_rules": list(self.validators.keys()),
            "supported_environments": list(self.environment_requirements.keys())
        }

# Global schema instance
_schema_instance: Optional[ConfigurationSchema] = None

def get_config_schema() -> ConfigurationSchema:
    """Get global configuration schema instance"""
    global _schema_instance
    if _schema_instance is None:
        _schema_instance = ConfigurationSchema()
    return _schema_instance

def validate_config_dict(config_dict: Dict[str, Any]) -> ValidationResult:
    """Validate configuration dictionary"""
    schema = get_config_schema()
    return schema.validate_config(config_dict)

def generate_config_template(environment: str = "development") -> Dict[str, Any]:
    """Generate configuration template"""
    schema = get_config_schema()
    return schema.generate_config_template(environment)