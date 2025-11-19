#!/usr/bin/env python3
"""
Unified Logging System for Medical AI System
نظام السجلات الموحد لنظام الذكاء الاصطناعي الطبي
"""

import logging
import logging.handlers
import os
import sys
import json
import traceback
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

class MedicalAILogger:
    """Custom logger for Medical AI System"""
    
    def __init__(self, name: str, config: Any = None):
        self.name = name
        self.config = config
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        """Setup logger with proper configuration"""
        logger = logging.getLogger(self.name)
        
        # Avoid duplicate handlers
        if logger.handlers:
            return logger
            
        logger.setLevel(logging.INFO)
        
        # Create logs directory
        logs_dir = Path('logs')
        logs_dir.mkdir(exist_ok=True)
        
        # File handler with rotation
        file_handler = logging.handlers.RotatingFileHandler(
            logs_dir / f'{self.name}.log',
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger
    
    def info(self, message: str, extra: Dict[str, Any] = None):
        """Log info message"""
        self._log(logging.INFO, message, extra)
    
    def warning(self, message: str, extra: Dict[str, Any] = None):
        """Log warning message"""
        self._log(logging.WARNING, message, extra)
    
    def error(self, message: str, extra: Dict[str, Any] = None):
        """Log error message"""
        self._log(logging.ERROR, message, extra)
    
    def debug(self, message: str, extra: Dict[str, Any] = None):
        """Log debug message"""
        self._log(logging.DEBUG, message, extra)
    
    def critical(self, message: str, extra: Dict[str, Any] = None):
        """Log critical message"""
        self._log(logging.CRITICAL, message, extra)
    
    def _log(self, level: int, message: str, extra: Dict[str, Any] = None):
        """Internal logging method"""
        if extra:
            message = f"{message} | Extra: {json.dumps(extra)}"
        
        self.logger.log(level, message)
    
    def log_exception(self, message: str = "Exception occurred"):
        """Log exception with traceback"""
        self.error(f"{message}: {traceback.format_exc()}")

# Global logger instances
_loggers = {}

def get_logger(name: str, config: Any = None) -> MedicalAILogger:
    """Get or create logger instance"""
    if name not in _loggers:
        _loggers[name] = MedicalAILogger(name, config)
    return _loggers[name]

def setup_logging(config: Any = None):
    """Setup global logging configuration"""
    # Create logs directory
    logs_dir = Path('logs')
    logs_dir.mkdir(exist_ok=True)
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Add file handler
    file_handler = logging.handlers.RotatingFileHandler(
        logs_dir / 'medical_ai_system.log',
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    
    # Add console handler
    console_handler = logging.StreamHandler(sys.stdout)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

# Specialized logging functions
def log_api_request(method: str, endpoint: str, status_code: int, 
                   response_time: float, user_id: str = None):
    """Log API request details"""
    logger = get_logger('api_requests')
    logger.info(
        f"API Request: {method} {endpoint}",
        extra={
            'method': method,
            'endpoint': endpoint,
            'status_code': status_code,
            'response_time': response_time,
            'user_id': user_id,
            'timestamp': datetime.utcnow().isoformat()
        }
    )

def log_prediction(model_name: str, input_data: Dict, output_data: Dict, 
                  user_id: str = None):
    """Log prediction details"""
    logger = get_logger('predictions')
    logger.info(
        f"Prediction: {model_name}",
        extra={
            'model_name': model_name,
            'input_data': input_data,
            'output_data': output_data,
            'user_id': user_id,
            'timestamp': datetime.utcnow().isoformat()
        }
    )

def log_database_operation(operation: str, table: str, success: bool, 
                          execution_time: float):
    """Log database operation details"""
    logger = get_logger('database')
    logger.info(
        f"Database Operation: {operation} on {table}",
        extra={
            'operation': operation,
            'table': table,
            'success': success,
            'execution_time': execution_time,
            'timestamp': datetime.utcnow().isoformat()
        }
    )

def log_security_event(event_type: str, user_id: str = None, 
                      ip_address: str = None, details: Dict = None):
    """Log security events"""
    logger = get_logger('security')
    logger.warning(
        f"Security Event: {event_type}",
        extra={
            'event_type': event_type,
            'user_id': user_id,
            'ip_address': ip_address,
            'details': details or {},
            'timestamp': datetime.utcnow().isoformat()
        }
    )

def log_system_health(component: str, status: str, metrics: Dict = None):
    """Log system health status"""
    logger = get_logger('system_health')
    logger.info(
        f"System Health: {component} - {status}",
        extra={
            'component': component,
            'status': status,
            'metrics': metrics or {},
            'timestamp': datetime.utcnow().isoformat()
        }
    )

# Performance logging
def log_performance(operation: str, duration: float, memory_usage: float = None):
    """Log performance metrics"""
    logger = get_logger('performance')
    logger.info(
        f"Performance: {operation}",
        extra={
            'operation': operation,
            'duration': duration,
            'memory_usage': memory_usage,
            'timestamp': datetime.utcnow().isoformat()
        }
    )

# Error logging with context
def log_error_with_context(error: Exception, context: Dict = None, 
                          user_id: str = None):
    """Log error with additional context"""
    logger = get_logger('errors')
    logger.error(
        f"Error: {str(error)}",
        extra={
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context or {},
            'user_id': user_id,
            'traceback': traceback.format_exc(),
            'timestamp': datetime.utcnow().isoformat()
        }
    )

# Audit logging
def log_audit_event(action: str, resource: str, user_id: str = None, 
                   details: Dict = None):
    """Log audit events"""
    logger = get_logger('audit')
    logger.info(
        f"Audit: {action} on {resource}",
        extra={
            'action': action,
            'resource': resource,
            'user_id': user_id,
            'details': details or {},
            'timestamp': datetime.utcnow().isoformat()
        }
    )

# Initialize default logger
default_logger = get_logger('medical_ai_system')
