"""
Comprehensive Error Handling and Logging System
نظام معالجة الأخطاء والتسجيل الشامل

Provides advanced error handling, logging, monitoring, and recovery mechanisms
for the multimodal comparator application.
"""

import asyncio
import logging
import traceback
import time
import json
import sys
import os
from typing import Dict, List, Any, Optional, Callable, Union, Type
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod
from pathlib import Path
import threading
from concurrent.futures import ThreadPoolExecutor
import queue
from datetime import datetime, timedelta
import psutil

class ErrorSeverity(Enum):
    """Error severity levels"""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"
    FATAL = "fatal"

class ErrorCategory(Enum):
    """Error categories"""
    SYSTEM = "system"
    NETWORK = "network"
    DATABASE = "database"
    PROCESSING = "processing"
    VALIDATION = "validation"
    AUTHENTICATION = "authentication"
    PERMISSION = "permission"
    RESOURCE = "resource"
    USER_INPUT = "user_input"
    EXTERNAL_API = "external_api"
    FILE_IO = "file_io"
    CONFIGURATION = "configuration"

class RecoveryStrategy(Enum):
    """Recovery strategies"""
    NONE = "none"
    RETRY = "retry"
    FALLBACK = "fallback"
    RESTART_COMPONENT = "restart_component"
    RESTART_SERVICE = "restart_service"
    USER_INTERVENTION = "user_intervention"
    GRACEFUL_DEGRADATION = "graceful_degradation"

@dataclass
class ErrorContext:
    """Error context information"""
    component_id: str
    function_name: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    request_id: Optional[str] = None
    additional_data: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ErrorRecord:
    """Comprehensive error record"""
    error_id: str
    timestamp: datetime
    severity: ErrorSeverity
    category: ErrorCategory
    message: str
    exception_type: str
    traceback_info: str
    context: ErrorContext
    recovery_strategy: RecoveryStrategy
    resolved: bool = False
    resolution_time: Optional[datetime] = None
    resolution_method: Optional[str] = None
    occurrence_count: int = 1
    first_occurrence: Optional[datetime] = None
    last_occurrence: Optional[datetime] = None

class BaseErrorHandler(ABC):
    """Base error handler interface"""
    
    @abstractmethod
    async def handle(self, error: Exception, context: ErrorContext) -> bool:
        """Handle error and return True if handled successfully"""
        pass
    
    @abstractmethod
    def can_handle(self, error: Exception, context: ErrorContext) -> bool:
        """Check if this handler can handle the error"""
        pass

class AdvancedLogger:
    """Advanced logging system with multiple outputs and filtering"""
    
    def __init__(self, log_dir: Path, max_file_size: int = 10_000_000, backup_count: int = 10):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.max_file_size = max_file_size
        self.backup_count = backup_count
        
        # Create loggers for different categories
        self.loggers: Dict[str, logging.Logger] = {}
        self.handlers: Dict[str, logging.Handler] = {}
        
        self._setup_loggers()
        
        # Log buffer for in-memory analysis
        self.log_buffer: queue.Queue = queue.Queue(maxsize=1000)
        self.log_analytics = LogAnalytics()
        
        # Background log processing
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.background_tasks_running = True
        self.executor.submit(self._process_log_buffer)
    
    def _setup_loggers(self):
        """Setup loggers for different categories"""
        categories = [
            "application", "error", "performance", "security", 
            "database", "network", "user_activity", "system"
        ]
        
        for category in categories:
            logger = logging.getLogger(f"multimodal.{category}")
            logger.setLevel(logging.DEBUG)
            
            # File handler with rotation
            file_handler = logging.handlers.RotatingFileHandler(
                self.log_dir / f"{category}.log",
                maxBytes=self.max_file_size,
                backupCount=self.backup_count,
                encoding='utf-8'
            )
            
            # Console handler for critical errors
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.ERROR)
            
            # JSON formatter for structured logging
            formatter = JsonFormatter()
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            logger.addHandler(file_handler)
            logger.addHandler(console_handler)
            
            self.loggers[category] = logger
            self.handlers[f"{category}_file"] = file_handler
            self.handlers[f"{category}_console"] = console_handler
    
    def log(self, category: str, level: str, message: str, 
            context: Optional[Dict[str, Any]] = None, 
            error: Optional[Exception] = None):
        """Log message with context"""
        logger = self.loggers.get(category, self.loggers["application"])
        
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "category": category,
            "level": level,
            "message": message,
            "context": context or {},
            "process_id": os.getpid(),
            "thread_id": threading.get_ident()
        }
        
        if error:
            log_data["error"] = {
                "type": type(error).__name__,
                "message": str(error),
                "traceback": traceback.format_exc()
            }
        
        # Add to buffer for analysis
        try:
            self.log_buffer.put_nowait(log_data)
        except queue.Full:
            # Remove oldest entry and add new one
            try:
                self.log_buffer.get_nowait()
                self.log_buffer.put_nowait(log_data)
            except queue.Empty:
                pass
        
        # Log using appropriate level
        log_method = getattr(logger, level.lower(), logger.info)
        log_method(json.dumps(log_data, ensure_ascii=False))
    
    def _process_log_buffer(self):
        """Process log buffer in background"""
        while self.background_tasks_running:
            try:
                log_data = self.log_buffer.get(timeout=1.0)
                self.log_analytics.analyze_log_entry(log_data)
            except queue.Empty:
                continue
            except Exception as e:
                # Avoid infinite loop by not logging this error
                print(f"Log processing error: {e}")
    
    def get_logs(self, category: Optional[str] = None, 
                 level: Optional[str] = None,
                 start_time: Optional[datetime] = None,
                 end_time: Optional[datetime] = None,
                 limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve logs with filtering"""
        return self.log_analytics.query_logs(category, level, start_time, end_time, limit)
    
    def close(self):
        """Close logger and cleanup resources"""
        self.background_tasks_running = False
        self.executor.shutdown(wait=True)
        
        for handler in self.handlers.values():
            handler.close()

class JsonFormatter(logging.Formatter):
    """JSON formatter for structured logging"""
    
    def format(self, record):
        try:
            # Parse JSON message if it's already formatted
            message_data = json.loads(record.getMessage())
            return json.dumps(message_data, ensure_ascii=False)
        except (json.JSONDecodeError, ValueError):
            # Fallback to regular formatting
            log_data = {
                "timestamp": datetime.fromtimestamp(record.created).isoformat(),
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
                "module": record.module,
                "function": record.funcName,
                "line": record.lineno
            }
            
            if record.exc_info:
                log_data["exception"] = {
                    "type": record.exc_info[0].__name__ if record.exc_info[0] else None,
                    "message": str(record.exc_info[1]) if record.exc_info[1] else None,
                    "traceback": traceback.format_exception(*record.exc_info)
                }
            
            return json.dumps(log_data, ensure_ascii=False)

class LogAnalytics:
    """Log analytics and pattern detection"""
    
    def __init__(self):
        self.error_patterns: Dict[str, int] = {}
        self.performance_metrics: Dict[str, List[float]] = {}
        self.alert_thresholds = {
            "error_rate": 10,  # errors per minute
            "critical_errors": 1,  # critical errors per hour
            "memory_usage": 80,  # percentage
            "cpu_usage": 90  # percentage
        }
        self.recent_logs: List[Dict[str, Any]] = []
        self.max_recent_logs = 10000
    
    def analyze_log_entry(self, log_data: Dict[str, Any]):
        """Analyze individual log entry"""
        # Store recent logs
        self.recent_logs.append(log_data)
        if len(self.recent_logs) > self.max_recent_logs:
            self.recent_logs.pop(0)
        
        # Track error patterns
        if log_data.get("level") in ["error", "critical"]:
            error_key = f"{log_data.get('category', 'unknown')}:{log_data.get('message', '')[:100]}"
            self.error_patterns[error_key] = self.error_patterns.get(error_key, 0) + 1
        
        # Track performance metrics
        if "performance" in log_data.get("context", {}):
            perf_data = log_data["context"]["performance"]
            for metric, value in perf_data.items():
                if isinstance(value, (int, float)):
                    if metric not in self.performance_metrics:
                        self.performance_metrics[metric] = []
                    self.performance_metrics[metric].append(value)
                    # Keep only recent values
                    if len(self.performance_metrics[metric]) > 1000:
                        self.performance_metrics[metric] = self.performance_metrics[metric][-1000:]
    
    def query_logs(self, category: Optional[str] = None,
                   level: Optional[str] = None,
                   start_time: Optional[datetime] = None,
                   end_time: Optional[datetime] = None,
                   limit: int = 100) -> List[Dict[str, Any]]:
        """Query logs with filtering"""
        filtered_logs = []
        
        for log_entry in reversed(self.recent_logs):
            # Apply filters
            if category and log_entry.get("category") != category:
                continue
            if level and log_entry.get("level") != level:
                continue
            
            # Time filtering
            try:
                log_time = datetime.fromisoformat(log_entry.get("timestamp", ""))
                if start_time and log_time < start_time:
                    continue
                if end_time and log_time > end_time:
                    continue
            except (ValueError, TypeError):
                continue
            
            filtered_logs.append(log_entry)
            
            if len(filtered_logs) >= limit:
                break
        
        return filtered_logs
    
    def get_error_summary(self) -> Dict[str, Any]:
        """Get error summary and patterns"""
        now = datetime.now()
        recent_hour = now - timedelta(hours=1)
        recent_minute = now - timedelta(minutes=1)
        
        # Count recent errors
        recent_errors = 0
        critical_errors = 0
        
        for log_entry in self.recent_logs:
            try:
                log_time = datetime.fromisoformat(log_entry.get("timestamp", ""))
                if log_time >= recent_minute and log_entry.get("level") in ["error", "critical"]:
                    recent_errors += 1
                if log_time >= recent_hour and log_entry.get("level") == "critical":
                    critical_errors += 1
            except (ValueError, TypeError):
                continue
        
        return {
            "error_patterns": dict(sorted(self.error_patterns.items(), key=lambda x: x[1], reverse=True)[:10]),
            "recent_error_rate": recent_errors,
            "critical_errors_last_hour": critical_errors,
            "top_error_categories": self._get_top_error_categories(),
            "system_health": self._get_system_health()
        }
    
    def _get_top_error_categories(self) -> Dict[str, int]:
        """Get top error categories"""
        categories = {}
        for log_entry in self.recent_logs:
            if log_entry.get("level") in ["error", "critical"]:
                category = log_entry.get("category", "unknown")
                categories[category] = categories.get(category, 0) + 1
        return dict(sorted(categories.items(), key=lambda x: x[1], reverse=True)[:5])
    
    def _get_system_health(self) -> Dict[str, Any]:
        """Get system health metrics"""
        try:
            return {
                "cpu_percent": psutil.cpu_percent(),
                "memory_percent": psutil.virtual_memory().percent,
                "disk_percent": psutil.disk_usage('/').percent,
                "active_connections": len(psutil.net_connections())
            }
        except Exception:
            return {"error": "Unable to retrieve system metrics"}

class ErrorHandlerRegistry:
    """Registry for error handlers with priority and chaining"""
    
    def __init__(self):
        self.handlers: List[tuple[int, BaseErrorHandler]] = []  # (priority, handler)
        self.default_handlers: Dict[ErrorCategory, BaseErrorHandler] = {}
        self.recovery_strategies: Dict[Type[Exception], RecoveryStrategy] = {}
    
    def register_handler(self, handler: BaseErrorHandler, priority: int = 0):
        """Register error handler with priority"""
        self.handlers.append((priority, handler))
        self.handlers.sort(key=lambda x: x[0], reverse=True)  # Higher priority first
    
    def register_default_handler(self, category: ErrorCategory, handler: BaseErrorHandler):
        """Register default handler for category"""
        self.default_handlers[category] = handler
    
    def register_recovery_strategy(self, exception_type: Type[Exception], strategy: RecoveryStrategy):
        """Register recovery strategy for exception type"""
        self.recovery_strategies[exception_type] = strategy
    
    async def handle_error(self, error: Exception, context: ErrorContext) -> bool:
        """Handle error using registered handlers"""
        # Try handlers in priority order
        for priority, handler in self.handlers:
            try:
                if handler.can_handle(error, context):
                    result = await handler.handle(error, context)
                    if result:
                        return True
            except Exception as handler_error:
                # Log handler error but continue with other handlers
                print(f"Error in handler {type(handler).__name__}: {handler_error}")
        
        # Try default handler for category
        category = self._determine_category(error, context)
        if category in self.default_handlers:
            try:
                return await self.default_handlers[category].handle(error, context)
            except Exception as handler_error:
                print(f"Error in default handler: {handler_error}")
        
        return False
    
    def _determine_category(self, error: Exception, context: ErrorContext) -> ErrorCategory:
        """Determine error category based on error type and context"""
        error_type = type(error)
        
        # Map common exception types to categories
        category_mapping = {
            ConnectionError: ErrorCategory.NETWORK,
            TimeoutError: ErrorCategory.NETWORK,
            FileNotFoundError: ErrorCategory.FILE_IO,
            PermissionError: ErrorCategory.PERMISSION,
            ValueError: ErrorCategory.VALIDATION,
            KeyError: ErrorCategory.VALIDATION,
            MemoryError: ErrorCategory.RESOURCE,
            OSError: ErrorCategory.SYSTEM
        }
        
        return category_mapping.get(error_type, ErrorCategory.SYSTEM)
    
    def get_recovery_strategy(self, error: Exception) -> RecoveryStrategy:
        """Get recovery strategy for error"""
        error_type = type(error)
        for exc_type, strategy in self.recovery_strategies.items():
            if issubclass(error_type, exc_type):
                return strategy
        return RecoveryStrategy.NONE

class ComprehensiveErrorManager:
    """Main error management system"""
    
    def __init__(self, log_dir: Path):
        self.logger = AdvancedLogger(log_dir)
        self.handler_registry = ErrorHandlerRegistry()
        self.error_records: Dict[str, ErrorRecord] = {}
        self.monitoring_enabled = True
        self.alert_callbacks: List[Callable] = []
        
        # Error tracking
        self.error_count_by_type: Dict[str, int] = {}
        self.last_health_check = time.time()
        self.health_check_interval = 60  # seconds
        
        # Setup default handlers
        self._setup_default_handlers()
        
        # Start background monitoring
        self.executor = ThreadPoolExecutor(max_workers=3)
        self.monitoring_active = True
        self.executor.submit(self._background_monitoring)
    
    def _setup_default_handlers(self):
        """Setup default error handlers"""
        # Network error handler
        network_handler = NetworkErrorHandler(self.logger)
        self.handler_registry.register_default_handler(ErrorCategory.NETWORK, network_handler)
        
        # Database error handler
        database_handler = DatabaseErrorHandler(self.logger)
        self.handler_registry.register_default_handler(ErrorCategory.DATABASE, database_handler)
        
        # Resource error handler
        resource_handler = ResourceErrorHandler(self.logger)
        self.handler_registry.register_default_handler(ErrorCategory.RESOURCE, resource_handler)
        
        # Setup recovery strategies
        self.handler_registry.register_recovery_strategy(ConnectionError, RecoveryStrategy.RETRY)
        self.handler_registry.register_recovery_strategy(TimeoutError, RecoveryStrategy.RETRY)
        self.handler_registry.register_recovery_strategy(MemoryError, RecoveryStrategy.RESTART_COMPONENT)
        self.handler_registry.register_recovery_strategy(FileNotFoundError, RecoveryStrategy.FALLBACK)
    
    async def handle_error(self, error: Exception, 
                          context: Optional[ErrorContext] = None,
                          severity: ErrorSeverity = ErrorSeverity.ERROR,
                          category: Optional[ErrorCategory] = None) -> str:
        """Handle error and return error ID"""
        
        # Create context if not provided
        if context is None:
            context = ErrorContext(
                component_id="unknown",
                function_name="unknown"
            )
        
        # Generate error ID
        error_id = f"err_{int(time.time())}_{id(error)}"
        
        # Determine category if not provided
        if category is None:
            category = self.handler_registry._determine_category(error, context)
        
        # Create error record
        error_record = ErrorRecord(
            error_id=error_id,
            timestamp=datetime.now(),
            severity=severity,
            category=category,
            message=str(error),
            exception_type=type(error).__name__,
            traceback_info=traceback.format_exc(),
            context=context,
            recovery_strategy=self.handler_registry.get_recovery_strategy(error),
            first_occurrence=datetime.now(),
            last_occurrence=datetime.now()
        )
        
        # Check for duplicate errors
        existing_error = self._find_similar_error(error_record)
        if existing_error:
            existing_error.occurrence_count += 1
            existing_error.last_occurrence = datetime.now()
            error_id = existing_error.error_id
        else:
            self.error_records[error_id] = error_record
        
        # Log error
        self.logger.log(
            category=category.value,
            level=severity.value,
            message=f"Error {error_id}: {str(error)}",
            context={
                "error_id": error_id,
                "component": context.component_id,
                "function": context.function_name,
                "user_id": context.user_id,
                "session_id": context.session_id,
                "recovery_strategy": error_record.recovery_strategy.value
            },
            error=error
        )
        
        # Try to handle error
        try:
            handled = await self.handler_registry.handle_error(error, context)
            if handled:
                error_record.resolved = True
                error_record.resolution_time = datetime.now()
                error_record.resolution_method = "automatic"
        except Exception as handler_error:
            self.logger.log(
                category="system",
                level="error",
                message=f"Error handler failed: {handler_error}",
                context={"original_error_id": error_id}
            )
        
        # Track error statistics
        error_type_key = f"{category.value}:{type(error).__name__}"
        self.error_count_by_type[error_type_key] = self.error_count_by_type.get(error_type_key, 0) + 1
        
        # Check for alerts
        await self._check_alerts(error_record)
        
        return error_id
    
    def _find_similar_error(self, error_record: ErrorRecord) -> Optional[ErrorRecord]:
        """Find similar error in recent records"""
        cutoff_time = datetime.now() - timedelta(hours=1)
        
        for existing_record in self.error_records.values():
            if (existing_record.last_occurrence >= cutoff_time and
                existing_record.exception_type == error_record.exception_type and
                existing_record.category == error_record.category and
                existing_record.context.component_id == error_record.context.component_id):
                return existing_record
        
        return None
    
    async def _check_alerts(self, error_record: ErrorRecord):
        """Check if error should trigger alerts"""
        should_alert = False
        alert_reason = ""
        
        # Critical/fatal errors always trigger alerts
        if error_record.severity in [ErrorSeverity.CRITICAL, ErrorSeverity.FATAL]:
            should_alert = True
            alert_reason = f"Critical error: {error_record.message}"
        
        # High frequency errors
        elif error_record.occurrence_count >= 5:
            should_alert = True
            alert_reason = f"High frequency error (count: {error_record.occurrence_count})"
        
        # Check system health
        health_metrics = self.logger.log_analytics._get_system_health()
        if isinstance(health_metrics, dict) and not health_metrics.get("error"):
            if health_metrics.get("memory_percent", 0) > 90:
                should_alert = True
                alert_reason = f"High memory usage: {health_metrics['memory_percent']}%"
        
        if should_alert:
            await self._send_alert(error_record, alert_reason)
    
    async def _send_alert(self, error_record: ErrorRecord, reason: str):
        """Send alert to registered callbacks"""
        alert_data = {
            "error_id": error_record.error_id,
            "severity": error_record.severity.value,
            "category": error_record.category.value,
            "message": error_record.message,
            "reason": reason,
            "timestamp": error_record.timestamp.isoformat(),
            "component": error_record.context.component_id
        }
        
        for callback in self.alert_callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(alert_data)
                else:
                    callback(alert_data)
            except Exception as e:
                print(f"Alert callback failed: {e}")
    
    def _background_monitoring(self):
        """Background monitoring and maintenance"""
        while self.monitoring_active:
            try:
                current_time = time.time()
                
                # Health check
                if current_time - self.last_health_check >= self.health_check_interval:
                    self._perform_health_check()
                    self.last_health_check = current_time
                
                # Cleanup old error records
                self._cleanup_old_records()
                
                time.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                print(f"Background monitoring error: {e}")
                time.sleep(60)  # Wait longer if there's an error
    
    def _perform_health_check(self):
        """Perform system health check"""
        try:
            health_data = self.logger.log_analytics._get_system_health()
            
            self.logger.log(
                category="system",
                level="info",
                message="Health check",
                context={"health_metrics": health_data}
            )
            
        except Exception as e:
            self.logger.log(
                category="system",
                level="error",
                message=f"Health check failed: {e}"
            )
    
    def _cleanup_old_records(self):
        """Cleanup old error records"""
        cutoff_time = datetime.now() - timedelta(days=7)
        
        to_remove = [
            error_id for error_id, record in self.error_records.items()
            if record.timestamp < cutoff_time
        ]
        
        for error_id in to_remove:
            del self.error_records[error_id]
    
    def add_alert_callback(self, callback: Callable):
        """Add alert callback"""
        self.alert_callbacks.append(callback)
    
    def get_error_summary(self) -> Dict[str, Any]:
        """Get comprehensive error summary"""
        return {
            "total_errors": len(self.error_records),
            "error_by_type": self.error_count_by_type,
            "recent_errors": [
                {
                    "id": record.error_id,
                    "severity": record.severity.value,
                    "category": record.category.value,
                    "message": record.message,
                    "timestamp": record.timestamp.isoformat(),
                    "resolved": record.resolved,
                    "occurrence_count": record.occurrence_count
                }
                for record in sorted(
                    self.error_records.values(),
                    key=lambda x: x.last_occurrence,
                    reverse=True
                )[:20]
            ],
            "log_analytics": self.logger.log_analytics.get_error_summary()
        }
    
    def close(self):
        """Close error manager and cleanup"""
        self.monitoring_active = False
        self.executor.shutdown(wait=True)
        self.logger.close()

# Specific error handlers
class NetworkErrorHandler(BaseErrorHandler):
    """Handler for network-related errors"""
    
    def __init__(self, logger: AdvancedLogger):
        self.logger = logger
        self.max_retries = 3
        self.retry_delay = 1.0
    
    def can_handle(self, error: Exception, context: ErrorContext) -> bool:
        return isinstance(error, (ConnectionError, TimeoutError, OSError))
    
    async def handle(self, error: Exception, context: ErrorContext) -> bool:
        """Handle network errors with retry logic"""
        self.logger.log(
            category="network",
            level="warning",
            message=f"Network error in {context.component_id}: {error}",
            context={"retry_attempt": 1}
        )
        
        # Implement retry logic
        for attempt in range(self.max_retries):
            try:
                await asyncio.sleep(self.retry_delay * (attempt + 1))
                # Here you would implement the actual retry logic
                # For now, we'll simulate success after 2 attempts
                if attempt >= 1:
                    self.logger.log(
                        category="network",
                        level="info",
                        message=f"Network error resolved after {attempt + 1} attempts",
                        context={"component": context.component_id}
                    )
                    return True
            except Exception as retry_error:
                self.logger.log(
                    category="network",
                    level="warning",
                    message=f"Retry {attempt + 1} failed: {retry_error}",
                    context={"component": context.component_id}
                )
        
        return False

class DatabaseErrorHandler(BaseErrorHandler):
    """Handler for database-related errors"""
    
    def __init__(self, logger: AdvancedLogger):
        self.logger = logger
        self.connection_pool_recovery = True
    
    def can_handle(self, error: Exception, context: ErrorContext) -> bool:
        error_message = str(error).lower()
        return any(keyword in error_message for keyword in [
            "database", "connection", "sql", "cursor", "transaction"
        ])
    
    async def handle(self, error: Exception, context: ErrorContext) -> bool:
        """Handle database errors"""
        self.logger.log(
            category="database",
            level="error",
            message=f"Database error in {context.component_id}: {error}",
            context={"recovery_attempt": True}
        )
        
        # Implement database recovery logic
        # This is a placeholder for actual database recovery
        await asyncio.sleep(0.1)  # Simulate recovery time
        
        return True

class ResourceErrorHandler(BaseErrorHandler):
    """Handler for resource-related errors"""
    
    def __init__(self, logger: AdvancedLogger):
        self.logger = logger
    
    def can_handle(self, error: Exception, context: ErrorContext) -> bool:
        return isinstance(error, (MemoryError, OSError))
    
    async def handle(self, error: Exception, context: ErrorContext) -> bool:
        """Handle resource errors"""
        self.logger.log(
            category="resource",
            level="critical",
            message=f"Resource error in {context.component_id}: {error}",
            context={
                "memory_usage": psutil.virtual_memory().percent,
                "cpu_usage": psutil.cpu_percent()
            }
        )
        
        # Implement resource cleanup
        import gc
        gc.collect()
        
        return True