#!/usr/bin/env python3
"""
Advanced Error Handling System for Medical AI
نظام معالجة الأخطاء المتقدم للذكاء الاصطناعي الطبي
"""

import traceback
import logging
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable, Union
from dataclasses import dataclass, asdict
from enum import Enum
import functools
import threading
from pathlib import Path

class ErrorSeverity(Enum):
    """Error severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ErrorCategory(Enum):
    """Error categories"""
    VALIDATION = "validation"
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    DATABASE = "database"
    NETWORK = "network"
    BUSINESS_LOGIC = "business_logic"
    SYSTEM = "system"
    EXTERNAL_API = "external_api"
    ML_MODEL = "ml_model"
    FILE_IO = "file_io"

@dataclass
class ErrorContext:
    """Error context information"""
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    request_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    endpoint: Optional[str] = None
    method: Optional[str] = None
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()

@dataclass
class ErrorInfo:
    """Error information structure"""
    id: str
    error_type: str
    error_message: str
    error_code: str
    severity: ErrorSeverity
    category: ErrorCategory
    context: ErrorContext
    stack_trace: str
    timestamp: str
    resolved: bool = False
    resolved_at: Optional[str] = None
    resolution_notes: Optional[str] = None
    retry_count: int = 0
    last_retry: Optional[str] = None

class ErrorHandler:
    """Advanced error handler"""
    
    def __init__(self):
        self.logger = logging.getLogger('error_handler')
        self.error_history = []
        self.max_error_history = 10000
        self.error_handlers = {}
        self.retry_policies = {}
        self.circuit_breakers = {}
        
        # Default retry policies
        self._setup_default_retry_policies()
        
        # Default error handlers
        self._setup_default_error_handlers()
    
    def _setup_default_retry_policies(self):
        """Setup default retry policies"""
        self.retry_policies = {
            ErrorCategory.NETWORK: {
                'max_retries': 3,
                'base_delay': 1.0,
                'max_delay': 60.0,
                'exponential_backoff': True
            },
            ErrorCategory.DATABASE: {
                'max_retries': 2,
                'base_delay': 2.0,
                'max_delay': 30.0,
                'exponential_backoff': True
            },
            ErrorCategory.EXTERNAL_API: {
                'max_retries': 3,
                'base_delay': 1.0,
                'max_delay': 30.0,
                'exponential_backoff': True
            },
            ErrorCategory.ML_MODEL: {
                'max_retries': 1,
                'base_delay': 5.0,
                'max_delay': 10.0,
                'exponential_backoff': False
            }
        }
    
    def _setup_default_error_handlers(self):
        """Setup default error handlers"""
        self.error_handlers = {
            ErrorCategory.VALIDATION: self._handle_validation_error,
            ErrorCategory.AUTHENTICATION: self._handle_authentication_error,
            ErrorCategory.AUTHORIZATION: self._handle_authorization_error,
            ErrorCategory.DATABASE: self._handle_database_error,
            ErrorCategory.NETWORK: self._handle_network_error,
            ErrorCategory.BUSINESS_LOGIC: self._handle_business_logic_error,
            ErrorCategory.SYSTEM: self._handle_system_error,
            ErrorCategory.EXTERNAL_API: self._handle_external_api_error,
            ErrorCategory.ML_MODEL: self._handle_ml_model_error,
            ErrorCategory.FILE_IO: self._handle_file_io_error
        }
    
    def handle_error(self, error: Exception, context: ErrorContext = None, 
                    category: ErrorCategory = None, severity: ErrorSeverity = None) -> ErrorInfo:
        """Handle error and return error info"""
        try:
            # Determine error category and severity if not provided
            if category is None:
                category = self._categorize_error(error)
            
            if severity is None:
                severity = self._determine_severity(error, category)
            
            # Create error info
            error_info = ErrorInfo(
                id=self._generate_error_id(),
                error_type=type(error).__name__,
                error_message=str(error),
                error_code=self._generate_error_code(error, category),
                severity=severity,
                category=category,
                context=context or ErrorContext(),
                stack_trace=traceback.format_exc(),
                timestamp=datetime.now().isoformat()
            )
            
            # Store error
            self._store_error(error_info)
            
            # Handle error based on category
            if category in self.error_handlers:
                self.error_handlers[category](error_info)
            
            # Log error
            self._log_error(error_info)
            
            return error_info
            
        except Exception as e:
            self.logger.error(f"Error handling failed: {e}")
            # Return minimal error info
            return ErrorInfo(
                id=self._generate_error_id(),
                error_type=type(error).__name__,
                error_message=str(error),
                error_code="ERROR_HANDLING_FAILED",
                severity=ErrorSeverity.CRITICAL,
                category=ErrorCategory.SYSTEM,
                context=context or ErrorContext(),
                stack_trace=traceback.format_exc(),
                timestamp=datetime.now().isoformat()
            )
    
    def _categorize_error(self, error: Exception) -> ErrorCategory:
        """Categorize error based on type"""
        error_type = type(error).__name__
        
        if 'Validation' in error_type or 'ValueError' in error_type:
            return ErrorCategory.VALIDATION
        elif 'Authentication' in error_type or 'Unauthorized' in error_type:
            return ErrorCategory.AUTHENTICATION
        elif 'Permission' in error_type or 'Forbidden' in error_type:
            return ErrorCategory.AUTHORIZATION
        elif 'Database' in error_type or 'SQL' in error_type:
            return ErrorCategory.DATABASE
        elif 'Network' in error_type or 'Connection' in error_type:
            return ErrorCategory.NETWORK
        elif 'File' in error_type or 'IO' in error_type:
            return ErrorCategory.FILE_IO
        elif 'Model' in error_type or 'ML' in error_type:
            return ErrorCategory.ML_MODEL
        elif 'API' in error_type or 'HTTP' in error_type:
            return ErrorCategory.EXTERNAL_API
        else:
            return ErrorCategory.SYSTEM
    
    def _determine_severity(self, error: Exception, category: ErrorCategory) -> ErrorSeverity:
        """Determine error severity"""
        error_message = str(error).lower()
        
        # Critical errors
        if any(keyword in error_message for keyword in ['critical', 'fatal', 'system down', 'data loss']):
            return ErrorSeverity.CRITICAL
        
        # High severity errors
        if any(keyword in error_message for keyword in ['security', 'unauthorized', 'permission denied', 'database connection']):
            return ErrorSeverity.HIGH
        
        # Medium severity errors
        if any(keyword in error_message for keyword in ['timeout', 'connection failed', 'service unavailable']):
            return ErrorSeverity.MEDIUM
        
        # Default to low severity
        return ErrorSeverity.LOW
    
    def _generate_error_id(self) -> str:
        """Generate unique error ID"""
        import secrets
        return f"ERR_{int(time.time())}_{secrets.token_hex(4)}"
    
    def _generate_error_code(self, error: Exception, category: ErrorCategory) -> str:
        """Generate error code"""
        error_type = type(error).__name__
        category_code = category.value.upper()
        return f"{category_code}_{error_type.upper()}"
    
    def _store_error(self, error_info: ErrorInfo):
        """Store error in history"""
        self.error_history.append(error_info)
        
        # Trim history if too large
        if len(self.error_history) > self.max_error_history:
            self.error_history = self.error_history[-self.max_error_history:]
    
    def _log_error(self, error_info: ErrorInfo):
        """Log error with appropriate level"""
        log_message = f"Error {error_info.id}: {error_info.error_message}"
        
        if error_info.severity == ErrorSeverity.CRITICAL:
            self.logger.critical(log_message)
        elif error_info.severity == ErrorSeverity.HIGH:
            self.logger.error(log_message)
        elif error_info.severity == ErrorSeverity.MEDIUM:
            self.logger.warning(log_message)
        else:
            self.logger.info(log_message)
    
    # Error category handlers
    def _handle_validation_error(self, error_info: ErrorInfo):
        """Handle validation errors"""
        self.logger.warning(f"Validation error: {error_info.error_message}")
        # Validation errors are usually not retryable
    
    def _handle_authentication_error(self, error_info: ErrorInfo):
        """Handle authentication errors"""
        self.logger.warning(f"Authentication error: {error_info.error_message}")
        # Log security event
        if error_info.context.user_id:
            self.logger.warning(f"Authentication failed for user: {error_info.context.user_id}")
    
    def _handle_authorization_error(self, error_info: ErrorInfo):
        """Handle authorization errors"""
        self.logger.warning(f"Authorization error: {error_info.error_message}")
        # Log security event
        if error_info.context.user_id:
            self.logger.warning(f"Authorization failed for user: {error_info.context.user_id}")
    
    def _handle_database_error(self, error_info: ErrorInfo):
        """Handle database errors"""
        self.logger.error(f"Database error: {error_info.error_message}")
        # Database errors might be retryable
    
    def _handle_network_error(self, error_info: ErrorInfo):
        """Handle network errors"""
        self.logger.warning(f"Network error: {error_info.error_message}")
        # Network errors are usually retryable
    
    def _handle_business_logic_error(self, error_info: ErrorInfo):
        """Handle business logic errors"""
        self.logger.error(f"Business logic error: {error_info.error_message}")
        # Business logic errors are usually not retryable
    
    def _handle_system_error(self, error_info: ErrorInfo):
        """Handle system errors"""
        self.logger.critical(f"System error: {error_info.error_message}")
        # System errors might require immediate attention
    
    def _handle_external_api_error(self, error_info: ErrorInfo):
        """Handle external API errors"""
        self.logger.warning(f"External API error: {error_info.error_message}")
        # External API errors are usually retryable
    
    def _handle_ml_model_error(self, error_info: ErrorInfo):
        """Handle ML model errors"""
        self.logger.error(f"ML model error: {error_info.error_message}")
        # ML model errors might be retryable
    
    def _handle_file_io_error(self, error_info: ErrorInfo):
        """Handle file I/O errors"""
        self.logger.error(f"File I/O error: {error_info.error_message}")
        # File I/O errors might be retryable
    
    def retry_with_backoff(self, func: Callable, *args, **kwargs) -> Any:
        """Retry function with exponential backoff"""
        error_info = None
        
        for attempt in range(3):  # Default max retries
            try:
                return func(*args, **kwargs)
            except Exception as e:
                error_info = self.handle_error(e)
                
                if attempt < 2:  # Not the last attempt
                    delay = min(2 ** attempt, 60)  # Exponential backoff, max 60 seconds
                    self.logger.info(f"Retrying in {delay} seconds (attempt {attempt + 1})")
                    time.sleep(delay)
                else:
                    self.logger.error(f"All retry attempts failed")
                    raise
        
        return None
    
    def get_error_statistics(self, hours: int = 24) -> Dict[str, Any]:
        """Get error statistics for the last N hours"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        recent_errors = [
            error for error in self.error_history
            if datetime.fromisoformat(error.timestamp) > cutoff_time
        ]
        
        # Count by category
        category_counts = {}
        for error in recent_errors:
            category = error.category.value
            category_counts[category] = category_counts.get(category, 0) + 1
        
        # Count by severity
        severity_counts = {}
        for error in recent_errors:
            severity = error.severity.value
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        return {
            'total_errors': len(recent_errors),
            'category_counts': category_counts,
            'severity_counts': severity_counts,
            'recent_errors': [asdict(error) for error in recent_errors[-10:]]
        }
    
    def resolve_error(self, error_id: str, resolution_notes: str = None) -> bool:
        """Mark error as resolved"""
        for error in self.error_history:
            if error.id == error_id:
                error.resolved = True
                error.resolved_at = datetime.now().isoformat()
                error.resolution_notes = resolution_notes
                self.logger.info(f"Error {error_id} marked as resolved")
                return True
        
        return False

class CircuitBreaker:
    """Circuit breaker pattern implementation"""
    
    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = 'CLOSED'  # CLOSED, OPEN, HALF_OPEN
        self.logger = logging.getLogger('circuit_breaker')
    
    def call(self, func: Callable, *args, **kwargs):
        """Call function with circuit breaker protection"""
        if self.state == 'OPEN':
            if self._should_attempt_reset():
                self.state = 'HALF_OPEN'
            else:
                raise Exception("Circuit breaker is OPEN")
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise
    
    def _should_attempt_reset(self) -> bool:
        """Check if should attempt reset"""
        if self.last_failure_time is None:
            return True
        
        return time.time() - self.last_failure_time >= self.timeout
    
    def _on_success(self):
        """Handle successful call"""
        self.failure_count = 0
        self.state = 'CLOSED'
    
    def _on_failure(self):
        """Handle failed call"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = 'OPEN'
            self.logger.warning(f"Circuit breaker opened after {self.failure_count} failures")

class ErrorRecoveryManager:
    """Error recovery manager"""
    
    def __init__(self):
        self.logger = logging.getLogger('error_recovery')
        self.recovery_strategies = {}
        self._setup_default_recovery_strategies()
    
    def _setup_default_recovery_strategies(self):
        """Setup default recovery strategies"""
        self.recovery_strategies = {
            ErrorCategory.DATABASE: self._recover_database_error,
            ErrorCategory.NETWORK: self._recover_network_error,
            ErrorCategory.EXTERNAL_API: self._recover_external_api_error,
            ErrorCategory.ML_MODEL: self._recover_ml_model_error
        }
    
    def attempt_recovery(self, error_info: ErrorInfo) -> bool:
        """Attempt to recover from error"""
        if error_info.category in self.recovery_strategies:
            try:
                return self.recovery_strategies[error_info.category](error_info)
            except Exception as e:
                self.logger.error(f"Recovery attempt failed: {e}")
                return False
        
        return False
    
    def _recover_database_error(self, error_info: ErrorInfo) -> bool:
        """Recover from database error"""
        self.logger.info("Attempting database recovery...")
        # Implement database recovery logic
        return True
    
    def _recover_network_error(self, error_info: ErrorInfo) -> bool:
        """Recover from network error"""
        self.logger.info("Attempting network recovery...")
        # Implement network recovery logic
        return True
    
    def _recover_external_api_error(self, error_info: ErrorInfo) -> bool:
        """Recover from external API error"""
        self.logger.info("Attempting external API recovery...")
        # Implement external API recovery logic
        return True
    
    def _recover_ml_model_error(self, error_info: ErrorInfo) -> bool:
        """Recover from ML model error"""
        self.logger.info("Attempting ML model recovery...")
        # Implement ML model recovery logic
        return True

# Error handling decorators
def handle_errors(category: ErrorCategory = None, severity: ErrorSeverity = None):
    """Decorator to handle errors automatically"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            error_handler = ErrorHandler()
            
            try:
                return func(*args, **kwargs)
            except Exception as e:
                # Create context from function arguments
                context = ErrorContext()
                
                # Try to extract context from Flask request if available
                try:
                    from flask import request
                    context.ip_address = request.remote_addr
                    context.user_agent = request.headers.get('User-Agent')
                    context.endpoint = request.endpoint
                    context.method = request.method
                except ImportError:
                    pass
                
                # Handle error
                error_info = error_handler.handle_error(e, context, category, severity)
                
                # Re-raise the error
                raise
        
        return wrapper
    return decorator

def retry_on_error(max_retries: int = 3, delay: float = 1.0):
    """Decorator to retry on error"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            error_handler = ErrorHandler()
            return error_handler.retry_with_backoff(func, *args, **kwargs)
        
        return wrapper
    return decorator

def circuit_breaker(failure_threshold: int = 5, timeout: int = 60):
    """Decorator to implement circuit breaker pattern"""
    def decorator(func):
        breaker = CircuitBreaker(failure_threshold, timeout)
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return breaker.call(func, *args, **kwargs)
        
        return wrapper
    return decorator

# Global error handler instance
error_handler = None

def get_error_handler() -> ErrorHandler:
    """Get global error handler instance"""
    global error_handler
    if error_handler is None:
        error_handler = ErrorHandler()
    return error_handler

def init_error_handling_system() -> ErrorHandler:
    """Initialize error handling system"""
    global error_handler
    error_handler = ErrorHandler()
    return error_handler

if __name__ == '__main__':
    # Test error handling system
    error_handler = ErrorHandler()
    
    # Test error handling
    try:
        raise ValueError("Test validation error")
    except Exception as e:
        error_info = error_handler.handle_error(e)
        print(f"Error handled: {error_info.id}")
    
    # Test retry mechanism
    @retry_on_error(max_retries=3, delay=1.0)
    def failing_function():
        raise ConnectionError("Connection failed")
    
    try:
        failing_function()
    except Exception as e:
        print(f"Retry failed: {e}")
    
    # Test circuit breaker
    @circuit_breaker(failure_threshold=3, timeout=5)
    def unreliable_function():
        import random
        if random.random() < 0.7:  # 70% failure rate
            raise Exception("Random failure")
        return "Success"
    
    for i in range(10):
        try:
            result = unreliable_function()
            print(f"Call {i}: {result}")
        except Exception as e:
            print(f"Call {i}: {e}")
    
    print("Error handling system tests completed")
