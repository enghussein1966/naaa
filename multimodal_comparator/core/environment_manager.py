"""
Advanced Environment Management System
نظام إدارة البيئة المتقدم

Provides comprehensive environment detection, validation, and dynamic configuration
management with support for multiple deployment scenarios.
"""

import os
import sys
import platform
import subprocess
import psutil
import json
import yaml
import logging
from typing import Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from datetime import datetime
import socket
import ssl
import time
from packaging import version

logger = logging.getLogger(__name__)

class DeploymentType(Enum):
    """Deployment types"""
    DEVELOPMENT = "development"
    TESTING = "testing"
    STAGING = "staging"
    PRODUCTION = "production"
    DOCKER = "docker"
    KUBERNETES = "kubernetes"
    CLOUD = "cloud"

class OperatingSystem(Enum):
    """Operating systems"""
    WINDOWS = "windows"
    LINUX = "linux"
    MACOS = "macos"
    UNKNOWN = "unknown"

class CloudProvider(Enum):
    """Cloud providers"""
    AWS = "aws"
    AZURE = "azure"
    GCP = "gcp"
    DIGITALOCEAN = "digitalocean"
    HEROKU = "heroku"
    UNKNOWN = "unknown"

@dataclass
class SystemCapabilities:
    """System capabilities and resources"""
    cpu_count: int
    total_memory_gb: float
    available_memory_gb: float
    disk_space_gb: float
    gpu_available: bool
    gpu_count: int
    gpu_memory_gb: float
    docker_available: bool
    kubernetes_available: bool
    python_version: str
    architecture: str
    
@dataclass
class NetworkEnvironment:
    """Network environment information"""
    hostname: str
    ip_address: str
    internet_connection: bool
    dns_servers: List[str]
    proxy_settings: Optional[Dict[str, str]] = None
    firewall_status: Optional[str] = None
    ssl_certificates: List[Dict[str, Any]] = field(default_factory=list)

@dataclass
class ServiceDependencies:
    """Service dependencies status"""
    database_available: bool
    redis_available: bool
    ml_models_available: bool
    external_apis_available: bool
    ffmpeg_available: bool
    dependency_versions: Dict[str, str] = field(default_factory=dict)
    missing_dependencies: List[str] = field(default_factory=list)

@dataclass
class EnvironmentProfile:
    """Complete environment profile"""
    deployment_type: DeploymentType
    operating_system: OperatingSystem
    cloud_provider: CloudProvider
    system_capabilities: SystemCapabilities
    network_environment: NetworkEnvironment
    service_dependencies: ServiceDependencies
    environment_variables: Dict[str, str]
    detected_at: datetime
    is_valid: bool
    validation_errors: List[str] = field(default_factory=list)

class EnvironmentDetector:
    """Advanced environment detection system"""
    
    def __init__(self):
        self.detection_cache: Optional[EnvironmentProfile] = None
        self.cache_ttl = 300  # 5 minutes
        self.last_detection = 0
    
    def detect_environment(self, force_refresh: bool = False) -> EnvironmentProfile:
        """Detect complete environment profile"""
        current_time = time.time()
        
        # Use cache if available and not expired
        if (not force_refresh and 
            self.detection_cache and 
            current_time - self.last_detection < self.cache_ttl):
            return self.detection_cache
        
        logger.info("Detecting environment profile...")
        
        try:
            # Detect basic environment
            deployment_type = self._detect_deployment_type()
            operating_system = self._detect_operating_system()
            cloud_provider = self._detect_cloud_provider()
            
            # Detect system capabilities
            system_capabilities = self._detect_system_capabilities()
            
            # Detect network environment
            network_environment = self._detect_network_environment()
            
            # Detect service dependencies
            service_dependencies = self._detect_service_dependencies()
            
            # Get environment variables
            environment_variables = dict(os.environ)
            
            # Create profile
            profile = EnvironmentProfile(
                deployment_type=deployment_type,
                operating_system=operating_system,
                cloud_provider=cloud_provider,
                system_capabilities=system_capabilities,
                network_environment=network_environment,
                service_dependencies=service_dependencies,
                environment_variables=environment_variables,
                detected_at=datetime.now(),
                is_valid=True
            )
            
            # Validate profile
            self._validate_profile(profile)
            
            # Cache result
            self.detection_cache = profile
            self.last_detection = current_time
            
            logger.info(f"Environment detected: {deployment_type.value} on {operating_system.value}")
            return profile
            
        except Exception as e:
            logger.error(f"Environment detection failed: {e}")
            # Return minimal profile
            return EnvironmentProfile(
                deployment_type=DeploymentType.DEVELOPMENT,
                operating_system=self._detect_operating_system(),
                cloud_provider=CloudProvider.UNKNOWN,
                system_capabilities=self._get_minimal_capabilities(),
                network_environment=self._get_minimal_network(),
                service_dependencies=self._get_minimal_dependencies(),
                environment_variables={},
                detected_at=datetime.now(),
                is_valid=False,
                validation_errors=[str(e)]
            )
    
    def _detect_deployment_type(self) -> DeploymentType:
        """Detect deployment type"""
        # Check environment variables first
        env_deployment = os.getenv("DEPLOYMENT_TYPE", "").lower()
        if env_deployment:
            try:
                return DeploymentType(env_deployment)
            except ValueError:
                pass
        
        # Check for container environment
        if os.path.exists("/.dockerenv") or os.getenv("DOCKER_CONTAINER"):
            return DeploymentType.DOCKER
        
        # Check for Kubernetes
        if (os.getenv("KUBERNETES_SERVICE_HOST") or 
            os.path.exists("/var/run/secrets/kubernetes.io")):
            return DeploymentType.KUBERNETES
        
        # Check for cloud environments
        cloud_provider = self._detect_cloud_provider()
        if cloud_provider != CloudProvider.UNKNOWN:
            return DeploymentType.CLOUD
        
        # Check for development indicators
        if (os.getenv("DEBUG", "").lower() == "true" or
            os.getenv("FLASK_ENV") == "development" or
            os.getenv("ENVIRONMENT") == "development"):
            return DeploymentType.DEVELOPMENT
        
        # Check for testing
        if (os.getenv("TESTING", "").lower() == "true" or
            "pytest" in sys.modules or
            "unittest" in sys.modules):
            return DeploymentType.TESTING
        
        # Default to development
        return DeploymentType.DEVELOPMENT
    
    def _detect_operating_system(self) -> OperatingSystem:
        """Detect operating system"""
        system = platform.system().lower()
        
        if system == "windows":
            return OperatingSystem.WINDOWS
        elif system == "linux":
            return OperatingSystem.LINUX
        elif system == "darwin":
            return OperatingSystem.MACOS
        else:
            return OperatingSystem.UNKNOWN
    
    def _detect_cloud_provider(self) -> CloudProvider:
        """Detect cloud provider"""
        # Check environment variables
        if os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION"):
            return CloudProvider.AWS
        
        if os.getenv("AZURE_SUBSCRIPTION_ID") or os.getenv("AZURE_RESOURCE_GROUP"):
            return CloudProvider.AZURE
        
        if os.getenv("GOOGLE_CLOUD_PROJECT") or os.getenv("GCP_PROJECT"):
            return CloudProvider.GCP
        
        if os.getenv("DYNO") or os.getenv("HEROKU_APP_NAME"):
            return CloudProvider.HEROKU
        
        # Try to detect from metadata services (with timeout)
        try:
            import requests
            
            # AWS metadata
            try:
                response = requests.get(
                    "http://169.254.169.254/latest/meta-data/instance-id",
                    timeout=2
                )
                if response.status_code == 200:
                    return CloudProvider.AWS
            except:
                pass
            
            # Azure metadata
            try:
                response = requests.get(
                    "http://169.254.169.254/metadata/instance?api-version=2021-02-01",
                    headers={"Metadata": "true"},
                    timeout=2
                )
                if response.status_code == 200:
                    return CloudProvider.AZURE
            except:
                pass
            
            # GCP metadata
            try:
                response = requests.get(
                    "http://metadata.google.internal/computeMetadata/v1/instance/id",
                    headers={"Metadata-Flavor": "Google"},
                    timeout=2
                )
                if response.status_code == 200:
                    return CloudProvider.GCP
            except:
                pass
                
        except ImportError:
            # requests not available
            pass
        
        return CloudProvider.UNKNOWN
    
    def _detect_system_capabilities(self) -> SystemCapabilities:
        """Detect system capabilities"""
        try:
            # CPU information
            cpu_count = psutil.cpu_count(logical=True)
            
            # Memory information
            memory = psutil.virtual_memory()
            total_memory_gb = memory.total / (1024**3)
            available_memory_gb = memory.available / (1024**3)
            
            # Disk space
            disk = psutil.disk_usage('.')
            disk_space_gb = disk.free / (1024**3)
            
            # GPU detection
            gpu_available = False
            gpu_count = 0
            gpu_memory_gb = 0.0
            
            try:
                import torch
                if torch.cuda.is_available():
                    gpu_available = True
                    gpu_count = torch.cuda.device_count()
                    for i in range(gpu_count):
                        gpu_memory_gb += torch.cuda.get_device_properties(i).total_memory / (1024**3)
            except ImportError:
                pass
            
            # Docker availability
            docker_available = self._check_docker_availability()
            
            # Kubernetes availability
            kubernetes_available = self._check_kubernetes_availability()
            
            # Python version
            python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
            
            # Architecture
            architecture = platform.machine()
            
            return SystemCapabilities(
                cpu_count=cpu_count,
                total_memory_gb=total_memory_gb,
                available_memory_gb=available_memory_gb,
                disk_space_gb=disk_space_gb,
                gpu_available=gpu_available,
                gpu_count=gpu_count,
                gpu_memory_gb=gpu_memory_gb,
                docker_available=docker_available,
                kubernetes_available=kubernetes_available,
                python_version=python_version,
                architecture=architecture
            )
            
        except Exception as e:
            logger.warning(f"Failed to detect full system capabilities: {e}")
            return self._get_minimal_capabilities()
    
    def _detect_network_environment(self) -> NetworkEnvironment:
        """Detect network environment"""
        try:
            # Hostname
            hostname = socket.gethostname()
            
            # IP address
            try:
                # Connect to a remote server to get local IP
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                ip_address = s.getsockname()[0]
                s.close()
            except:
                ip_address = "127.0.0.1"
            
            # Internet connection test
            internet_connection = self._test_internet_connection()
            
            # DNS servers (simplified detection)
            dns_servers = ["8.8.8.8", "1.1.1.1"]  # Default, could be enhanced
            
            return NetworkEnvironment(
                hostname=hostname,
                ip_address=ip_address,
                internet_connection=internet_connection,
                dns_servers=dns_servers
            )
            
        except Exception as e:
            logger.warning(f"Failed to detect network environment: {e}")
            return self._get_minimal_network()
    
    def _detect_service_dependencies(self) -> ServiceDependencies:
        """Detect service dependencies"""
        try:
            # Database availability
            database_available = self._check_database_connection()
            
            # Redis availability
            redis_available = self._check_redis_connection()
            
            # ML models availability
            ml_models_available = self._check_ml_models()
            
            # External APIs availability
            external_apis_available = self._check_external_apis()
            
            # FFmpeg availability
            ffmpeg_available = self._check_ffmpeg()
            
            # Dependency versions
            dependency_versions = self._get_dependency_versions()
            
            # Missing dependencies
            missing_dependencies = self._get_missing_dependencies()
            
            return ServiceDependencies(
                database_available=database_available,
                redis_available=redis_available,
                ml_models_available=ml_models_available,
                external_apis_available=external_apis_available,
                ffmpeg_available=ffmpeg_available,
                dependency_versions=dependency_versions,
                missing_dependencies=missing_dependencies
            )
            
        except Exception as e:
            logger.warning(f"Failed to detect service dependencies: {e}")
            return self._get_minimal_dependencies()
    
    def _validate_profile(self, profile: EnvironmentProfile):
        """Validate environment profile"""
        errors = []
        
        # Check minimum requirements
        if profile.system_capabilities.total_memory_gb < 2:
            errors.append("Insufficient memory: minimum 2GB required")
        
        if profile.system_capabilities.disk_space_gb < 5:
            errors.append("Insufficient disk space: minimum 5GB required")
        
        if version.parse(profile.system_capabilities.python_version) < version.parse("3.8"):
            errors.append("Python 3.8+ required")
        
        # Check critical dependencies for production
        if profile.deployment_type == DeploymentType.PRODUCTION:
            if not profile.service_dependencies.database_available:
                errors.append("Database connection required for production")
            
            if not profile.network_environment.internet_connection:
                errors.append("Internet connection required for production")
        
        profile.validation_errors = errors
        profile.is_valid = len(errors) == 0
    
    def _check_docker_availability(self) -> bool:
        """Check if Docker is available"""
        try:
            result = subprocess.run(
                ["docker", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False
    
    def _check_kubernetes_availability(self) -> bool:
        """Check if Kubernetes is available"""
        try:
            result = subprocess.run(
                ["kubectl", "version", "--client"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False
    
    def _test_internet_connection(self) -> bool:
        """Test internet connectivity"""
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return True
        except:
            return False
    
    def _check_database_connection(self) -> bool:
        """Check database connectivity"""
        try:
            # This would be enhanced to actually test database connection
            # For now, just check if database URL is configured
            return bool(os.getenv("DATABASE_URL"))
        except:
            return False
    
    def _check_redis_connection(self) -> bool:
        """Check Redis connectivity"""
        try:
            # This would be enhanced to actually test Redis connection
            return bool(os.getenv("REDIS_URL") or os.getenv("REDIS_HOST"))
        except:
            return False
    
    def _check_ml_models(self) -> bool:
        """Check ML models availability"""
        try:
            import torch
            import transformers
            return True
        except ImportError:
            return False
    
    def _check_external_apis(self) -> bool:
        """Check external APIs availability"""
        # This would be enhanced to test actual API endpoints
        return self._test_internet_connection()
    
    def _check_ffmpeg(self) -> bool:
        """Check FFmpeg availability"""
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False
    
    def _get_dependency_versions(self) -> Dict[str, str]:
        """Get versions of key dependencies"""
        versions = {}
        
        try:
            versions["python"] = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        except:
            pass
        
        # Check Python packages
        packages = ["torch", "transformers", "fastapi", "pyqt6", "sqlalchemy"]
        for package in packages:
            try:
                module = __import__(package)
                if hasattr(module, "__version__"):
                    versions[package] = module.__version__
            except ImportError:
                pass
        
        return versions
    
    def _get_missing_dependencies(self) -> List[str]:
        """Get list of missing dependencies"""
        missing = []
        
        # Critical packages
        critical_packages = ["torch", "transformers", "fastapi", "pyqt6", "sqlalchemy"]
        for package in critical_packages:
            try:
                __import__(package)
            except ImportError:
                missing.append(package)
        
        # System tools
        system_tools = ["ffmpeg"]
        for tool in system_tools:
            if not self._check_tool_availability(tool):
                missing.append(tool)
        
        return missing
    
    def _check_tool_availability(self, tool: str) -> bool:
        """Check if system tool is available"""
        try:
            result = subprocess.run(
                [tool, "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False
    
    def _get_minimal_capabilities(self) -> SystemCapabilities:
        """Get minimal system capabilities"""
        return SystemCapabilities(
            cpu_count=1,
            total_memory_gb=1.0,
            available_memory_gb=0.5,
            disk_space_gb=1.0,
            gpu_available=False,
            gpu_count=0,
            gpu_memory_gb=0.0,
            docker_available=False,
            kubernetes_available=False,
            python_version="3.8.0",
            architecture="unknown"
        )
    
    def _get_minimal_network(self) -> NetworkEnvironment:
        """Get minimal network environment"""
        return NetworkEnvironment(
            hostname="localhost",
            ip_address="127.0.0.1",
            internet_connection=False,
            dns_servers=[]
        )
    
    def _get_minimal_dependencies(self) -> ServiceDependencies:
        """Get minimal service dependencies"""
        return ServiceDependencies(
            database_available=False,
            redis_available=False,
            ml_models_available=False,
            external_apis_available=False,
            ffmpeg_available=False
        )

class EnvironmentValidator:
    """Environment validation and compatibility checker"""
    
    def __init__(self):
        self.validation_rules: Dict[str, Any] = {}
        self.load_validation_rules()
    
    def load_validation_rules(self):
        """Load validation rules from configuration"""
        self.validation_rules = {
            "minimum_requirements": {
                "python_version": "3.8.0",
                "memory_gb": 2.0,
                "disk_space_gb": 5.0
            },
            "recommended_requirements": {
                "python_version": "3.9.0",
                "memory_gb": 8.0,
                "disk_space_gb": 20.0,
                "gpu_memory_gb": 4.0
            },
            "production_requirements": {
                "database_required": True,
                "internet_required": True,
                "ssl_required": True,
                "backup_storage": True
            }
        }
    
    def validate_environment(self, profile: EnvironmentProfile) -> Dict[str, Any]:
        """Validate environment against requirements"""
        validation_result = {
            "is_valid": True,
            "meets_minimum": True,
            "meets_recommended": True,
            "production_ready": True,
            "warnings": [],
            "errors": [],
            "recommendations": []
        }
        
        # Check minimum requirements
        min_req = self.validation_rules["minimum_requirements"]
        
        if version.parse(profile.system_capabilities.python_version) < version.parse(min_req["python_version"]):
            validation_result["meets_minimum"] = False
            validation_result["errors"].append(f"Python {min_req['python_version']}+ required")
        
        if profile.system_capabilities.total_memory_gb < min_req["memory_gb"]:
            validation_result["meets_minimum"] = False
            validation_result["errors"].append(f"Minimum {min_req['memory_gb']}GB RAM required")
        
        if profile.system_capabilities.disk_space_gb < min_req["disk_space_gb"]:
            validation_result["meets_minimum"] = False
            validation_result["errors"].append(f"Minimum {min_req['disk_space_gb']}GB disk space required")
        
        # Check recommended requirements
        rec_req = self.validation_rules["recommended_requirements"]
        
        if profile.system_capabilities.total_memory_gb < rec_req["memory_gb"]:
            validation_result["meets_recommended"] = False
            validation_result["warnings"].append(f"Recommended {rec_req['memory_gb']}GB RAM for optimal performance")
        
        if not profile.system_capabilities.gpu_available:
            validation_result["recommendations"].append("GPU acceleration recommended for ML processing")
        
        # Check production readiness
        if profile.deployment_type == DeploymentType.PRODUCTION:
            prod_req = self.validation_rules["production_requirements"]
            
            if prod_req["database_required"] and not profile.service_dependencies.database_available:
                validation_result["production_ready"] = False
                validation_result["errors"].append("Database connection required for production")
            
            if prod_req["internet_required"] and not profile.network_environment.internet_connection:
                validation_result["production_ready"] = False
                validation_result["errors"].append("Internet connection required for production")
        
        # Set overall validity
        validation_result["is_valid"] = (
            validation_result["meets_minimum"] and
            len(validation_result["errors"]) == 0
        )
        
        return validation_result

class EnvironmentManager:
    """Main environment management system"""
    
    def __init__(self):
        self.detector = EnvironmentDetector()
        self.validator = EnvironmentValidator()
        self.current_profile: Optional[EnvironmentProfile] = None
        self.optimization_cache: Dict[str, Any] = {}
    
    def initialize(self) -> EnvironmentProfile:
        """Initialize environment management"""
        logger.info("Initializing environment management...")
        
        # Detect environment
        self.current_profile = self.detector.detect_environment()
        
        # Validate environment
        validation_result = self.validator.validate_environment(self.current_profile)
        
        # Log results
        if validation_result["is_valid"]:
            logger.info("Environment validation successful")
        else:
            logger.warning("Environment validation failed")
            for error in validation_result["errors"]:
                logger.error(f"Validation error: {error}")
        
        for warning in validation_result["warnings"]:
            logger.warning(f"Validation warning: {warning}")
        
        return self.current_profile
    
    def get_environment_info(self) -> Dict[str, Any]:
        """Get comprehensive environment information"""
        if not self.current_profile:
            self.current_profile = self.detector.detect_environment()
        
        validation_result = self.validator.validate_environment(self.current_profile)
        
        return {
            "profile": {
                "deployment_type": self.current_profile.deployment_type.value,
                "operating_system": self.current_profile.operating_system.value,
                "cloud_provider": self.current_profile.cloud_provider.value,
                "detected_at": self.current_profile.detected_at.isoformat(),
                "is_valid": self.current_profile.is_valid
            },
            "system": {
                "cpu_count": self.current_profile.system_capabilities.cpu_count,
                "memory_gb": self.current_profile.system_capabilities.total_memory_gb,
                "gpu_available": self.current_profile.system_capabilities.gpu_available,
                "python_version": self.current_profile.system_capabilities.python_version,
                "architecture": self.current_profile.system_capabilities.architecture
            },
            "network": {
                "hostname": self.current_profile.network_environment.hostname,
                "ip_address": self.current_profile.network_environment.ip_address,
                "internet_connection": self.current_profile.network_environment.internet_connection
            },
            "dependencies": {
                "database_available": self.current_profile.service_dependencies.database_available,
                "redis_available": self.current_profile.service_dependencies.redis_available,
                "ml_models_available": self.current_profile.service_dependencies.ml_models_available,
                "versions": self.current_profile.service_dependencies.dependency_versions,
                "missing": self.current_profile.service_dependencies.missing_dependencies
            },
            "validation": validation_result
        }
    
    def optimize_for_environment(self) -> Dict[str, Any]:
        """Optimize configuration for current environment"""
        if not self.current_profile:
            self.current_profile = self.detector.detect_environment()
        
        optimizations = {}
        
        # Memory optimization
        available_memory = self.current_profile.system_capabilities.available_memory_gb
        if available_memory < 4:
            optimizations["batch_size"] = 8
            optimizations["cache_size"] = "256MB"
        elif available_memory < 8:
            optimizations["batch_size"] = 16
            optimizations["cache_size"] = "512MB"
        else:
            optimizations["batch_size"] = 32
            optimizations["cache_size"] = "1GB"
        
        # GPU optimization
        if self.current_profile.system_capabilities.gpu_available:
            optimizations["device"] = "cuda"
            optimizations["enable_gpu_acceleration"] = True
        else:
            optimizations["device"] = "cpu"
            optimizations["enable_gpu_acceleration"] = False
        
        # Deployment-specific optimizations
        if self.current_profile.deployment_type == DeploymentType.PRODUCTION:
            optimizations["workers"] = min(
                self.current_profile.system_capabilities.cpu_count,
                8
            )
            optimizations["debug"] = False
            optimizations["reload"] = False
        else:
            optimizations["workers"] = 1
            optimizations["debug"] = True
            optimizations["reload"] = True
        
        self.optimization_cache = optimizations
        return optimizations
    
    def get_environment_specific_config(self) -> Dict[str, Any]:
        """Get environment-specific configuration"""
        if not self.current_profile:
            self.current_profile = self.detector.detect_environment()
        
        config = {}
        
        # Database configuration
        if self.current_profile.deployment_type == DeploymentType.PRODUCTION:
            config["database"] = {
                "pool_size": 10,
                "max_overflow": 20,
                "pool_timeout": 30,
                "pool_pre_ping": True
            }
        else:
            config["database"] = {
                "pool_size": 5,
                "max_overflow": 10,
                "pool_timeout": 10,
                "pool_pre_ping": False
            }
        
        # Logging configuration
        if self.current_profile.deployment_type == DeploymentType.PRODUCTION:
            config["logging"] = {
                "level": "INFO",
                "format": "json",
                "file_rotation": True,
                "max_file_size": "100MB"
            }
        else:
            config["logging"] = {
                "level": "DEBUG",
                "format": "colored",
                "file_rotation": False,
                "max_file_size": "10MB"
            }
        
        # Security configuration
        if self.current_profile.deployment_type == DeploymentType.PRODUCTION:
            config["security"] = {
                "enable_https": True,
                "enable_rate_limiting": True,
                "jwt_expiration": 3600,
                "session_timeout": 1800
            }
        else:
            config["security"] = {
                "enable_https": False,
                "enable_rate_limiting": False,
                "jwt_expiration": 86400,
                "session_timeout": 7200
            }
        
        return config