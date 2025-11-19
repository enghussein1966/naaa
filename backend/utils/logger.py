"""
Advanced Logging System for Production
Structured logging with multiple outputs and log rotation
"""

import logging
import sys
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from pathlib import Path
import json
from datetime import datetime
from typing import Any, Dict

# Create logs directory
LOGS_DIR = Path("/app/logs")
LOGS_DIR.mkdir(parents=True, exist_ok=True)


class JSONFormatter(logging.Formatter):
    """
    Custom JSON formatter for structured logging
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON
        
        Args:
            record: Log record
            
        Returns:
            JSON formatted log string
        """
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields
        if hasattr(record, "extra"):
            log_data.update(record.extra)
        
        return json.dumps(log_data)


def setup_logger(
    name: str = "medical_ai",
    level: int = logging.INFO,
    log_file: str = "medical_ai.log",
    max_bytes: int = 100 * 1024 * 1024,  # 100 MB
    backup_count: int = 10
) -> logging.Logger:
    """
    Setup and configure logger
    
    Args:
        name: Logger name
        level: Logging level
        log_file: Log file name
        max_bytes: Maximum log file size before rotation
        backup_count: Number of backup files to keep
        
    Returns:
        Configured logger
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Console handler (human-readable)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)
    
    # File handler with rotation (JSON format)
    file_path = LOGS_DIR / log_file
    file_handler = RotatingFileHandler(
        file_path,
        maxBytes=max_bytes,
        backupCount=backup_count
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(JSONFormatter())
    logger.addHandler(file_handler)
    
    # Error file handler (errors only)
    error_file_path = LOGS_DIR / f"error_{log_file}"
    error_handler = RotatingFileHandler(
        error_file_path,
        maxBytes=max_bytes,
        backupCount=backup_count
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(JSONFormatter())
    logger.addHandler(error_handler)
    
    # Daily rotating handler
    daily_file_path = LOGS_DIR / f"daily_{log_file}"
    daily_handler = TimedRotatingFileHandler(
        daily_file_path,
        when='midnight',
        interval=1,
        backupCount=30  # Keep 30 days
    )
    daily_handler.setLevel(level)
    daily_handler.setFormatter(JSONFormatter())
    logger.addHandler(daily_handler)
    
    return logger


# Create default logger
logger = setup_logger()


class RequestLogger:
    """
    Middleware for logging HTTP requests
    """
    
    def __init__(self, logger: logging.Logger):
        """
        Initialize request logger
        
        Args:
            logger: Logger instance
        """
        self.logger = logger
    
    async def log_request(
        self,
        method: str,
        path: str,
        status_code: int,
        duration: float,
        user_id: str = None,
        extra: Dict[str, Any] = None
    ):
        """
        Log HTTP request
        
        Args:
            method: HTTP method
            path: Request path
            status_code: Response status code
            duration: Request duration in seconds
            user_id: User ID if authenticated
            extra: Additional data to log
        """
        log_data = {
            "type": "http_request",
            "method": method,
            "path": path,
            "status_code": status_code,
            "duration_ms": round(duration * 1000, 2),
            "user_id": user_id
        }
        
        if extra:
            log_data.update(extra)
        
        # Log with appropriate level based on status code
        if status_code >= 500:
            self.logger.error(f"Request failed: {method} {path}", extra=log_data)
        elif status_code >= 400:
            self.logger.warning(f"Client error: {method} {path}", extra=log_data)
        else:
            self.logger.info(f"Request: {method} {path}", extra=log_data)


class AIModelLogger:
    """
    Logger for AI model operations
    """
    
    def __init__(self, logger: logging.Logger):
        """
        Initialize AI model logger
        
        Args:
            logger: Logger instance
        """
        self.logger = logger
    
    def log_inference(
        self,
        model_name: str,
        input_shape: tuple,
        duration: float,
        success: bool,
        result_summary: Dict[str, Any] = None
    ):
        """
        Log AI model inference
        
        Args:
            model_name: Name of the model
            input_shape: Shape of input data
            duration: Inference duration in seconds
            success: Whether inference was successful
            result_summary: Summary of results
        """
        log_data = {
            "type": "ai_inference",
            "model": model_name,
            "input_shape": str(input_shape),
            "duration_ms": round(duration * 1000, 2),
            "success": success
        }
        
        if result_summary:
            log_data["result"] = result_summary
        
        if success:
            self.logger.info(f"AI inference completed: {model_name}", extra=log_data)
        else:
            self.logger.error(f"AI inference failed: {model_name}", extra=log_data)
    
    def log_training(
        self,
        model_name: str,
        epoch: int,
        loss: float,
        metrics: Dict[str, float]
    ):
        """
        Log training progress
        
        Args:
            model_name: Name of the model
            epoch: Current epoch
            loss: Training loss
            metrics: Training metrics
        """
        log_data = {
            "type": "ai_training",
            "model": model_name,
            "epoch": epoch,
            "loss": loss,
            "metrics": metrics
        }
        
        self.logger.info(f"Training epoch {epoch}: {model_name}", extra=log_data)


# Create specialized loggers
request_logger = RequestLogger(logger)
ai_logger = AIModelLogger(logger)

# Export
__all__ = [
    'logger',
    'setup_logger',
    'request_logger',
    'ai_logger',
    'RequestLogger',
    'AIModelLogger'
]
