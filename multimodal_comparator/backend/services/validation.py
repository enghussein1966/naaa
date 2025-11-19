"""
Request Validation Service
Provides comprehensive input validation and sanitization
"""

from typing import Any, Dict, List, Optional, Union
from pathlib import Path
import mimetypes
import magic
from pydantic import BaseModel, validator, Field

from core.config import get_config
from core.exceptions import ValidationError
from core.logging import get_logger

logger = get_logger(__name__)
config = get_config()

class FileUploadRequest(BaseModel):
    """File upload request validation"""
    filename: str = Field(..., min_length=1, max_length=255)
    content_type: str = Field(...)
    size: int = Field(..., ge=1)
    
    @validator('filename')
    def validate_filename(cls, v):
        # Check for suspicious file names
        if '..' in v or '/' in v or '\\' in v:
            raise ValueError("Invalid filename")
        
        # Check file extension
        path = Path(v)
        if not path.suffix:
            raise ValueError("File must have an extension")
        
        # Check supported formats
        if path.suffix.lower() not in (
            config.media.supported_image_formats +
            config.media.supported_video_formats +
            config.media.supported_audio_formats +
            config.media.supported_text_formats
        ):
            raise ValueError(f"Unsupported file format: {path.suffix}")
        
        return v
    
    @validator('size')
    def validate_size(cls, v):
        if v > config.media.max_file_size:
            raise ValueError(f"File too large: {v} bytes (max: {config.media.max_file_size})")
        return v
    
    @validator('content_type')
    def validate_content_type(cls, v):
        if not any(v.startswith(ct) for ct in config.security.allowed_content_types):
            raise ValueError(f"Content type not allowed: {v}")
        return v

class ComparisonRequest(BaseModel):
    """Comparison request validation"""
    source_id: int = Field(..., ge=1)
    target_id: int = Field(..., ge=1)
    algorithm: Optional[str] = Field(None, max_length=50)
    
    @validator('algorithm')
    def validate_algorithm(cls, v):
        if v and not v.isalnum():
            raise ValueError("Algorithm name must be alphanumeric")
        return v

class RequestValidator:
    """Main request validation service"""
    
    def __init__(self):
        self.magic_mime = magic.Magic(mime=True)
    
    def validate_file_upload(self, file_data: bytes, filename: str, declared_content_type: str) -> Dict[str, Any]:
        """Validate uploaded file"""
        try:
            # Detect actual content type
            actual_content_type = self.magic_mime.from_buffer(file_data)
            
            # Validate against declared type
            if not self._content_types_match(actual_content_type, declared_content_type):
                raise ValidationError(
                    f"Content type mismatch: declared {declared_content_type}, actual {actual_content_type}",
                    field="content_type"
                )
            
            # Create validation request
            request = FileUploadRequest(
                filename=filename,
                content_type=actual_content_type,
                size=len(file_data)
            )
            
            return {
                "valid": True,
                "filename": request.filename,
                "content_type": request.content_type,
                "size": request.size,
                "file_type": config.get_file_type(filename)
            }
            
        except Exception as e:
            logger.error(f"File validation failed: {e}")
            raise ValidationError(f"File validation failed: {str(e)}")
    
    def validate_comparison_request(self, source_id: int, target_id: int, algorithm: str = None) -> Dict[str, Any]:
        """Validate comparison request"""
        try:
            request = ComparisonRequest(
                source_id=source_id,
                target_id=target_id,
                algorithm=algorithm
            )
            
            return {
                "valid": True,
                "source_id": request.source_id,
                "target_id": request.target_id,
                "algorithm": request.algorithm
            }
            
        except Exception as e:
            logger.error(f"Comparison validation failed: {e}")
            raise ValidationError(f"Comparison validation failed: {str(e)}")
    
    def _content_types_match(self, actual: str, declared: str) -> bool:
        """Check if content types are compatible"""
        # Exact match
        if actual == declared:
            return True
        
        # Generic type match (e.g., image/* matches image/jpeg)
        actual_main = actual.split('/')[0]
        declared_main = declared.split('/')[0]
        
        return actual_main == declared_main
    
    def sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for safe storage"""
        # Remove path separators
        filename = filename.replace('/', '_').replace('\\', '_')
        
        # Remove null bytes and control characters
        filename = ''.join(char for char in filename if ord(char) >= 32)
        
        # Limit length
        if len(filename) > 255:
            path = Path(filename)
            stem = path.stem[:200]  # Keep some of the original name
            filename = f"{stem}{path.suffix}"
        
        return filename