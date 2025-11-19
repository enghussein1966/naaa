"""
Enhanced Media Service
Provides comprehensive media file management with validation, processing, and metadata extraction
"""

import os
import shutil
import hashlib
from pathlib import Path
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import UploadFile

from core.config import get_config
from core.logging import get_logger
from core.exceptions import FileError, FileNotFoundError, FileTooLargeError, UnsupportedFormatError, DatabaseError, ErrorCode
from database.models import MediaItem
from backend.services.validation import RequestValidator

logger = get_logger(__name__)
config = get_config()

class MediaService:
    """Enhanced service for media file management"""
    
    def __init__(self):
        self.validator = RequestValidator()
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure required directories exist"""
        directories = [config.uploads_dir, config.cache_dir]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    async def save_uploaded_file(
        self,
        file: UploadFile,
        db: Session,
        tags: Optional[List[str]] = None,
        description: Optional[str] = None
    ) -> MediaItem:
        """Save uploaded file with comprehensive validation and metadata extraction"""
        try:
            # Read file content
            file_content = await file.read()
            
            # Validate file
            validation_result = self.validator.validate_file_upload(
                file_content, file.filename, file.content_type
            )
            
            # Calculate file hash for deduplication
            file_hash = hashlib.sha256(file_content).hexdigest()
            
            # Check for existing file
            existing_item = db.query(MediaItem).filter(
                MediaItem.file_hash == file_hash
            ).first()
            
            if existing_item:
                logger.info(f"File already exists: {existing_item.file_name}")
                return existing_item
            
            # Generate unique filename
            sanitized_filename = self.validator.sanitize_filename(file.filename)
            unique_filename = self._generate_unique_filename(sanitized_filename)
            file_path = config.uploads_dir / unique_filename
            
            # Save file to disk
            with open(file_path, 'wb') as f:
                f.write(file_content)
            
            # Extract metadata
            metadata = self._extract_metadata(file_path, validation_result['file_type'])
            
            # Create database record
            media_item = MediaItem(
                file_path=str(file_path),
                file_name=sanitized_filename,
                file_type=validation_result['file_type'],
                file_size=validation_result['size'],
                mime_type=validation_result['content_type'],
                file_hash=file_hash,
                metadata=metadata,
                description=description
            )
            
            # Set tags if provided
            if tags:
                media_item.tag_list = tags
            
            db.add(media_item)
            db.commit()
            db.refresh(media_item)
            
            logger.info(f"File saved successfully: {unique_filename} (ID: {media_item.id})")
            return media_item
            
        except Exception as e:
            # Cleanup file if database operation failed
            if 'file_path' in locals() and file_path.exists():
                file_path.unlink()
            
            logger.error(f"Failed to save uploaded file: {e}")
            if isinstance(e, (FileError, DatabaseError)):
                raise
            else:
                raise FileError(
                    f"Failed to save file: {str(e)}",
                    ErrorCode.UPLOAD_FAILED,
                    file_path=file.filename if file else None,
                    cause=e
                )
    
    def _generate_unique_filename(self, filename: str) -> str:
        """Generate unique filename to avoid conflicts"""
        path = Path(filename)
        stem = path.stem
        suffix = path.suffix
        counter = 1
        
        unique_filename = filename
        while (config.uploads_dir / unique_filename).exists():
            unique_filename = f"{stem}_{counter}{suffix}"
            counter += 1
        
        return unique_filename
    
    def _extract_metadata(self, file_path: Path, file_type: str) -> Dict[str, Any]:
        """Extract metadata based on file type"""
        metadata = {
            "extracted_at": datetime.utcnow().isoformat(),
            "file_type": file_type
        }
        
        try:
            if file_type == "image":
                metadata.update(self._extract_image_metadata(file_path))
            elif file_type == "video":
                metadata.update(self._extract_video_metadata(file_path))
            elif file_type == "audio":
                metadata.update(self._extract_audio_metadata(file_path))
            elif file_type == "text":
                metadata.update(self._extract_text_metadata(file_path))
        
        except Exception as e:
            logger.warning(f"Failed to extract metadata for {file_path}: {e}")
            metadata["extraction_error"] = str(e)
        
        return metadata
    
    def _extract_image_metadata(self, file_path: Path) -> Dict[str, Any]:
        """Extract image-specific metadata"""
        try:
            from PIL import Image, ExifTags
            
            with Image.open(file_path) as img:
                metadata = {
                    "width": img.width,
                    "height": img.height,
                    "mode": img.mode,
                    "format": img.format,
                    "has_transparency": img.mode in ('RGBA', 'LA') or 'transparency' in img.info
                }
                
                # Extract EXIF data if available
                if hasattr(img, '_getexif') and img._getexif():
                    exif = img._getexif()
                    if exif:
                        exif_data = {}
                        for tag_id, value in exif.items():
                            tag = ExifTags.TAGS.get(tag_id, tag_id)
                            exif_data[tag] = str(value)  # Convert to string for JSON serialization
                        metadata["exif"] = exif_data
                
                return metadata
        
        except Exception as e:
            logger.warning(f"Image metadata extraction failed: {e}")
            return {"error": str(e)}
    
    def _extract_video_metadata(self, file_path: Path) -> Dict[str, Any]:
        """Extract video-specific metadata"""
        # Placeholder - would use ffprobe or similar
        return {
            "type": "video",
            "note": "Video metadata extraction not implemented"
        }
    
    def _extract_audio_metadata(self, file_path: Path) -> Dict[str, Any]:
        """Extract audio-specific metadata"""
        # Placeholder - would use librosa or mutagen
        return {
            "type": "audio",
            "note": "Audio metadata extraction not implemented"
        }
    
    def _extract_text_metadata(self, file_path: Path) -> Dict[str, Any]:
        """Extract text-specific metadata"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            return {
                "character_count": len(content),
                "line_count": content.count('\n') + 1,
                "word_count": len(content.split()),
                "encoding": "utf-8"
            }
        
        except Exception as e:
            logger.warning(f"Text metadata extraction failed: {e}")
            return {"error": str(e)}
    
    def get_media_item(self, db: Session, media_id: int) -> Optional[MediaItem]:
        """Get media item by ID"""
        try:
            item = db.query(MediaItem).filter(
                MediaItem.id == media_id,
                MediaItem.is_active == True
            ).first()
            
            if item:
                item.increment_access_count()
                db.commit()
            
            return item
        
        except Exception as e:
            logger.error(f"Failed to get media item {media_id}: {e}")
            raise DatabaseError(
                f"Failed to retrieve media item: {str(e)}",
                operation="get_media_item",
                cause=e
            )
    
    def list_media_items(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        file_type: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> List[MediaItem]:
        """List media items with filtering"""
        try:
            query = db.query(MediaItem).filter(MediaItem.is_active == True)
            
            if file_type:
                query = query.filter(MediaItem.file_type == file_type)
            
            if tags:
                for tag in tags:
                    query = query.filter(MediaItem.tags.contains(tag))
            
            return query.offset(skip).limit(limit).all()
        
        except Exception as e:
            logger.error(f"Failed to list media items: {e}")
            raise DatabaseError(
                f"Failed to list media items: {str(e)}",
                operation="list_media_items",
                cause=e
            )
    
    def delete_media_item(self, db: Session, media_id: int, permanent: bool = False) -> bool:
        """Delete media item (soft delete by default)"""
        try:
            item = self.get_media_item(db, media_id)
            if not item:
                raise FileNotFoundError(f"Media item {media_id} not found")
            
            if permanent:
                # Delete file from disk
                file_path = Path(item.file_path)
                if file_path.exists():
                    file_path.unlink()
                
                # Delete from database
                db.delete(item)
            else:
                # Soft delete
                item.is_active = False
            
            db.commit()
            logger.info(f"Media item {media_id} deleted (permanent: {permanent})")
            return True
        
        except Exception as e:
            logger.error(f"Failed to delete media item {media_id}: {e}")
            raise DatabaseError(
                f"Failed to delete media item: {str(e)}",
                operation="delete_media_item",
                cause=e
            )
    
    def get_status(self) -> Dict[str, Any]:
        """Get service status"""
        return {
            "service": "MediaService",
            "status": "operational",
            "uploads_dir": str(config.uploads_dir),
            "cache_dir": str(config.cache_dir),
            "max_file_size": config.media.max_file_size,
            "supported_formats": {
                "image": config.media.supported_image_formats,
                "video": config.media.supported_video_formats,
                "audio": config.media.supported_audio_formats,
                "text": config.media.supported_text_formats
            }
        }