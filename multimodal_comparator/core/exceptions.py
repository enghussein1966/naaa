"""
Comprehensive Exception Handling System
Provides custom exceptions and error handling utilities
"""

from typing import Optional, Dict, Any, List
import traceback
from datetime import datetime
from enum import Enum

class ErrorCode(str, Enum):
    """Standardized error codes"""
    # General errors
    UNKNOWN_ERROR = "UNKNOWN_ERROR"
    INVALID_INPUT = "INVALID_INPUT"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    
    # File errors
    FILE_NOT_FOUND = "FILE_NOT_FOUND"
    FILE_TOO_LARGE = "FILE_TOO_LARGE"
    UNSUPPORTED_FORMAT = "UNSUPPORTED_FORMAT"
    FILE_CORRUPTED = "FILE_CORRUPTED"
    UPLOAD_FAILED = "UPLOAD_FAILED"
    
    # Database errors
    DATABASE_ERROR = "DATABASE_ERROR"
    CONNECTION_ERROR = "CONNECTION_ERROR"
    CONSTRAINT_VIOLATION = "CONSTRAINT_VIOLATION"
    
    # Processing errors
    PROCESSING_FAILED = "PROCESSING_FAILED"
    MODEL_LOAD_ERROR = "MODEL_LOAD_ERROR"
    FEATURE_EXTRACTION_ERROR = "FEATURE_EXTRACTION_ERROR"
    COMPARISON_FAILED = "COMPARISON_FAILED"
    
    # API errors
    UNAUTHORIZED = "UNAUTHORIZED"
    FORBIDDEN = "FORBIDDEN"
    NOT_FOUND = "NOT_FOUND"
    RATE_LIMITED = "RATE_LIMITED"
    
    # Service errors
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"
    TIMEOUT_ERROR = "TIMEOUT_ERROR"
    EXTERNAL_API_ERROR = "EXTERNAL_API_ERROR"

class BaseAppException(Exception):
    """Base exception for all application exceptions"""
    
    def __init__(
        self,
        message: str,
        error_code: ErrorCode = ErrorCode.UNKNOWN_ERROR,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.cause = cause
        self.timestamp = datetime.utcnow()
        self.traceback_str = traceback.format_exc() if cause else None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary"""
        return {
            "error_code": self.error_code.value,
            "message": self.message,
            "details": self.details,
            "timestamp": self.timestamp.isoformat(),
            "traceback": self.traceback_str
        }
    
    def __str__(self) -> str:
        return f"[{self.error_code.value}] {self.message}"

class ValidationError(BaseAppException):
    """Raised when input validation fails"""
    
    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        value: Optional[Any] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=ErrorCode.VALIDATION_ERROR,
            details=details or {}
        )
        if field:
            self.details["field"] = field
        if value is not None:
            self.details["value"] = str(value)

class FileError(BaseAppException):
    """Base class for file-related errors"""
    
    def __init__(
        self,
        message: str,
        error_code: ErrorCode,
        file_path: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message=message, error_code=error_code, details=details)
        if file_path:
            self.details["file_path"] = file_path

class FileNotFoundError(FileError):
    """Raised when a file is not found"""
    
    def __init__(self, file_path: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"File not found: {file_path}",
            error_code=ErrorCode.FILE_NOT_FOUND,
            file_path=file_path,
            details=details
        )

class FileTooLargeError(FileError):
    """Raised when a file exceeds size limits"""
    
    def __init__(
        self,
        file_path: str,
        file_size: int,
        max_size: int,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=f"File too large: {file_size} bytes (max: {max_size} bytes)",
            error_code=ErrorCode.FILE_TOO_LARGE,
            file_path=file_path,
            details=details or {}
        )
        self.details.update({
            "file_size": file_size,
            "max_size": max_size
        })

class UnsupportedFormatError(FileError):
    """Raised when file format is not supported"""
    
    def __init__(
        self,
        file_path: str,
        format_type: str,
        supported_formats: List[str],
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=f"Unsupported format: {format_type}",
            error_code=ErrorCode.UNSUPPORTED_FORMAT,
            file_path=file_path,
            details=details or {}
        )
        self.details.update({
            "format": format_type,
            "supported_formats": supported_formats
        })

class ProcessingError(BaseAppException):
    """Base class for processing-related errors"""
    
    def __init__(
        self,
        message: str,
        error_code: ErrorCode,
        processor: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            cause=cause
        )
        if processor:
            self.details["processor"] = processor

class ModelLoadError(ProcessingError):
    """Raised when ML model fails to load"""
    
    def __init__(
        self,
        model_name: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message=f"Failed to load model: {model_name}",
            error_code=ErrorCode.MODEL_LOAD_ERROR,
            details=details or {},
            cause=cause
        )
        self.details["model_name"] = model_name

class FeatureExtractionError(ProcessingError):
    """Raised when feature extraction fails"""
    
    def __init__(
        self,
        message: str,
        file_path: Optional[str] = None,
        algorithm: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code=ErrorCode.FEATURE_EXTRACTION_ERROR,
            details=details or {},
            cause=cause
        )
        if file_path:
            self.details["file_path"] = file_path
        if algorithm:
            self.details["algorithm"] = algorithm

class ComparisonError(ProcessingError):
    """Raised when comparison fails"""
    
    def __init__(
        self,
        message: str,
        source_file: Optional[str] = None,
        target_file: Optional[str] = None,
        algorithm: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code=ErrorCode.COMPARISON_FAILED,
            details=details or {},
            cause=cause
        )
        if source_file:
            self.details["source_file"] = source_file
        if target_file:
            self.details["target_file"] = target_file
        if algorithm:
            self.details["algorithm"] = algorithm

class DatabaseError(BaseAppException):
    """Base class for database-related errors"""
    
    def __init__(
        self,
        message: str,
        error_code: ErrorCode = ErrorCode.DATABASE_ERROR,
        operation: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            cause=cause
        )
        if operation:
            self.details["operation"] = operation

class APIError(BaseAppException):
    """Base class for API-related errors"""
    
    def __init__(
        self,
        message: str,
        error_code: ErrorCode,
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details
        )
        self.status_code = status_code

class UnauthorizedError(APIError):
    """Raised when authentication fails"""
    
    def __init__(self, message: str = "Authentication required"):
        super().__init__(
            message=message,
            error_code=ErrorCode.UNAUTHORIZED,
            status_code=401
        )

class ForbiddenError(APIError):
    """Raised when access is forbidden"""
    
    def __init__(self, message: str = "Access forbidden"):
        super().__init__(
            message=message,
            error_code=ErrorCode.FORBIDDEN,
            status_code=403
        )

class NotFoundError(APIError):
    """Raised when resource is not found"""
    
    def __init__(self, resource: str, resource_id: Optional[str] = None):
        message = f"{resource} not found"
        if resource_id:
            message += f": {resource_id}"
        
        super().__init__(
            message=message,
            error_code=ErrorCode.NOT_FOUND,
            status_code=404
        )

class RateLimitError(APIError):
    """Raised when rate limit is exceeded"""
    
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(
            message=message,
            error_code=ErrorCode.RATE_LIMITED,
            status_code=429
        )

class ServiceError(BaseAppException):
    """Base class for service-related errors"""
    
    def __init__(
        self,
        message: str,
        error_code: ErrorCode,
        service: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            cause=cause
        )
        if service:
            self.details["service"] = service

class ErrorHandler:
    """Centralized error handling utilities"""
    
    @staticmethod
    def wrap_exception(func):
        """Decorator to wrap exceptions in BaseAppException"""
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except BaseAppException:
                # Re-raise our custom exceptions
                raise
            except Exception as e:
                # Wrap unknown exceptions
                raise BaseAppException(
                    message=f"Unexpected error in {func.__name__}: {str(e)}",
                    error_code=ErrorCode.UNKNOWN_ERROR,
                    cause=e
                )
        return wrapper
    
    @staticmethod
    def handle_database_error(error: Exception, operation: str) -> DatabaseError:
        """Convert database exceptions to DatabaseError"""
        if "connection" in str(error).lower():
            return DatabaseError(
                message=f"Database connection failed during {operation}",
                error_code=ErrorCode.CONNECTION_ERROR,
                operation=operation,
                cause=error
            )
        elif "constraint" in str(error).lower():
            return DatabaseError(
                message=f"Database constraint violation during {operation}",
                error_code=ErrorCode.CONSTRAINT_VIOLATION,
                operation=operation,
                cause=error
            )
        else:
            return DatabaseError(
                message=f"Database error during {operation}: {str(error)}",
                operation=operation,
                cause=error
            )
    
    @staticmethod
    def create_error_response(error: BaseAppException) -> Dict[str, Any]:
        """Create standardized error response"""
        return {
            "success": False,
            "error": {
                "code": error.error_code.value,
                "message": error.message,
                "details": error.details,
                "timestamp": error.timestamp.isoformat()
            }
        }