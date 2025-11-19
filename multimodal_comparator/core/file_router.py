"""
File Router System for the Admin Training Dashboard.
Handles media type detection, safe file routing, and metadata generation.
"""

import os
import shutil
import mimetypes
import hashlib
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, asdict
import logging

# Optional imports for media detection
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import librosa
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

try:
    import magic
    MAGIC_AVAILABLE = True
except ImportError:
    MAGIC_AVAILABLE = False

logger = logging.getLogger(__name__)

class FileRoutingError(Exception):
    """Raised when file routing fails"""
    pass

class MediaDetectionError(Exception):
    """Raised when media type detection fails"""
    pass

@dataclass
class FileMetadata:
    """Metadata for routed files"""
    original_filename: str
    new_filename: str
    path: str
    media_type: str
    mime_type: Optional[str]
    group: str
    label: str
    split: str
    size_bytes: int
    checksum: str
    uploader_id: str
    uploader_role: str
    created_at: str
    
    # Media-specific metadata
    width: Optional[int] = None
    height: Optional[int] = None
    duration: Optional[float] = None
    channels: Optional[int] = None
    sample_rate: Optional[int] = None
    
    # Quality and validation
    quality_score: Optional[float] = None
    validation_errors: List[str] = None
    
    def __post_init__(self):
        if self.validation_errors is None:
            self.validation_errors = []

class MediaTypeDetector:
    """Detects media types using multiple methods"""
    
    def __init__(self):
        # Define supported extensions
        self.extensions = {
            'images': {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp', '.gif'},
            'text': {'.txt', '.json', '.csv', '.tsv', '.md', '.xml'},
            'audio': {'.wav', '.mp3', '.flac', '.ogg', '.m4a', '.aac'},
            'video': {'.mp4', '.avi', '.mov', '.wmv', '.mkv', '.webm', '.flv'}
        }
        
        # MIME type mappings
        self.mime_types = {
            'images': {
                'image/jpeg', 'image/png', 'image/bmp', 'image/tiff', 
                'image/webp', 'image/gif'
            },
            'text': {
                'text/plain', 'application/json', 'text/csv', 
                'text/tab-separated-values', 'text/markdown', 'application/xml'
            },
            'audio': {
                'audio/wav', 'audio/mpeg', 'audio/flac', 'audio/ogg',
                'audio/mp4', 'audio/aac'
            },
            'video': {
                'video/mp4', 'video/x-msvideo', 'video/quicktime',
                'video/x-ms-wmv', 'video/x-matroska', 'video/webm'
            }
        }
    
    def detect_media_type(self, file_path: Path) -> Tuple[str, str, Dict[str, Any]]:
        """
        Detect media type using multiple methods.
        Returns: (media_type, mime_type, metadata)
        """
        file_path = Path(file_path)
        metadata = {}
        
        # Method 1: Extension-based detection
        extension = file_path.suffix.lower()
        media_type_by_ext = self._detect_by_extension(extension)
        
        # Method 2: MIME type detection
        mime_type, _ = mimetypes.guess_type(str(file_path))
        media_type_by_mime = self._detect_by_mime_type(mime_type) if mime_type else None
        
        # Method 3: Magic number detection (if available)
        media_type_by_magic = None
        if MAGIC_AVAILABLE and file_path.exists():
            try:
                mime_magic = magic.from_file(str(file_path), mime=True)
                media_type_by_magic = self._detect_by_mime_type(mime_magic)
                if not mime_type:  # Use magic MIME type if mimetypes failed
                    mime_type = mime_magic
            except Exception as e:
                logger.warning(f"Magic detection failed for {file_path}: {e}")
        
        # Method 4: Content-based detection
        media_type_by_content, content_metadata = self._detect_by_content(file_path)
        metadata.update(content_metadata)
        
        # Determine final media type (priority: content > magic > mime > extension)
        final_media_type = (
            media_type_by_content or 
            media_type_by_magic or 
            media_type_by_mime or 
            media_type_by_ext
        )
        
        if not final_media_type:
            raise MediaDetectionError(f"Unable to detect media type for {file_path}")
        
        # Validate consistency
        detected_types = [
            t for t in [media_type_by_ext, media_type_by_mime, media_type_by_magic, media_type_by_content]
            if t is not None
        ]
        
        if len(set(detected_types)) > 1:
            logger.warning(f"Inconsistent media type detection for {file_path}: {detected_types}")
            metadata['detection_warning'] = f"Inconsistent detection: {detected_types}"
        
        return final_media_type, mime_type or 'application/octet-stream', metadata
    
    def _detect_by_extension(self, extension: str) -> Optional[str]:
        """Detect media type by file extension"""
        for media_type, extensions in self.extensions.items():
            if extension in extensions:
                return media_type
        return None
    
    def _detect_by_mime_type(self, mime_type: str) -> Optional[str]:
        """Detect media type by MIME type"""
        if not mime_type:
            return None
        
        for media_type, mime_types in self.mime_types.items():
            if mime_type in mime_types:
                return media_type
        return None
    
    def _detect_by_content(self, file_path: Path) -> Tuple[Optional[str], Dict[str, Any]]:
        """Detect media type by analyzing file content"""
        if not file_path.exists():
            return None, {}
        
        metadata = {}
        
        try:
            # Try image detection with PIL
            if PIL_AVAILABLE:
                try:
                    with Image.open(file_path) as img:
                        metadata.update({
                            'width': img.width,
                            'height': img.height,
                            'format': img.format,
                            'mode': img.mode
                        })
                        return 'images', metadata
                except Exception:
                    pass
            
            # Try audio detection with librosa
            if LIBROSA_AVAILABLE:
                try:
                    y, sr = librosa.load(str(file_path), sr=None, duration=0.1)  # Load just first 0.1s
                    metadata.update({
                        'sample_rate': sr,
                        'channels': 1 if y.ndim == 1 else y.shape[0],
                        'duration': librosa.get_duration(filename=str(file_path))
                    })
                    return 'audio', metadata
                except Exception:
                    pass
            
            # Try video detection with cv2
            if CV2_AVAILABLE:
                try:
                    cap = cv2.VideoCapture(str(file_path))
                    if cap.isOpened():
                        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                        fps = cap.get(cv2.CAP_PROP_FPS)
                        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                        duration = frame_count / fps if fps > 0 else 0
                        
                        metadata.update({
                            'width': width,
                            'height': height,
                            'fps': fps,
                            'frame_count': frame_count,
                            'duration': duration
                        })
                        cap.release()
                        return 'video', metadata
                except Exception:
                    pass
            
            # Try text detection
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    sample = f.read(1024)  # Read first 1KB
                    if sample.isprintable() or '\n' in sample:
                        metadata.update({
                            'encoding': 'utf-8',
                            'line_count': sample.count('\n') + 1,
                            'char_count': len(sample)
                        })
                        return 'text', metadata
            except Exception:
                pass
        
        except Exception as e:
            logger.warning(f"Content detection failed for {file_path}: {e}")
        
        return None, metadata

class FileValidator:
    """Validates files before routing"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.max_file_size = self.config.get('max_file_size_mb', 1000) * 1024 * 1024
        self.allowed_extensions = self.config.get('allowed_extensions', {
            'images': ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'],
            'text': ['.txt', '.json', '.csv', '.tsv'],
            'audio': ['.wav', '.mp3', '.flac', '.ogg'],
            'video': ['.mp4', '.avi', '.mov', '.wmv']
        })
    
    def validate_file(self, file_path: Path, media_type: str) -> Tuple[bool, List[str]]:
        """
        Validate file for routing.
        Returns: (is_valid, error_messages)
        """
        errors = []
        
        if not file_path.exists():
            errors.append("File does not exist")
            return False, errors
        
        # Check file size
        file_size = file_path.stat().st_size
        if file_size > self.max_file_size:
            errors.append(f"File size {file_size} exceeds limit {self.max_file_size}")
        
        # Check extension
        extension = file_path.suffix.lower()
        allowed_exts = self.allowed_extensions.get(media_type, [])
        if allowed_exts and extension not in allowed_exts:
            errors.append(f"Extension {extension} not allowed for {media_type}")
        
        # Media-specific validation
        if media_type == 'images':
            errors.extend(self._validate_image(file_path))
        elif media_type == 'audio':
            errors.extend(self._validate_audio(file_path))
        elif media_type == 'video':
            errors.extend(self._validate_video(file_path))
        elif media_type == 'text':
            errors.extend(self._validate_text(file_path))
        
        return len(errors) == 0, errors
    
    def _validate_image(self, file_path: Path) -> List[str]:
        """Validate image file"""
        errors = []
        if PIL_AVAILABLE:
            try:
                with Image.open(file_path) as img:
                    if img.width < 32 or img.height < 32:
                        errors.append("Image too small (minimum 32x32)")
                    if img.width > 8192 or img.height > 8192:
                        errors.append("Image too large (maximum 8192x8192)")
            except Exception as e:
                errors.append(f"Invalid image file: {e}")
        return errors
    
    def _validate_audio(self, file_path: Path) -> List[str]:
        """Validate audio file"""
        errors = []
        if LIBROSA_AVAILABLE:
            try:
                duration = librosa.get_duration(filename=str(file_path))
                if duration < 0.1:
                    errors.append("Audio too short (minimum 0.1 seconds)")
                if duration > 3600:  # 1 hour
                    errors.append("Audio too long (maximum 1 hour)")
            except Exception as e:
                errors.append(f"Invalid audio file: {e}")
        return errors
    
    def _validate_video(self, file_path: Path) -> List[str]:
        """Validate video file"""
        errors = []
        if CV2_AVAILABLE:
            try:
                cap = cv2.VideoCapture(str(file_path))
                if not cap.isOpened():
                    errors.append("Cannot open video file")
                else:
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    duration = frame_count / fps if fps > 0 else 0
                    
                    if duration < 0.1:
                        errors.append("Video too short (minimum 0.1 seconds)")
                    if duration > 7200:  # 2 hours
                        errors.append("Video too long (maximum 2 hours)")
                    
                    cap.release()
            except Exception as e:
                errors.append(f"Invalid video file: {e}")
        return errors
    
    def _validate_text(self, file_path: Path) -> List[str]:
        """Validate text file"""
        errors = []
        try:
            with open(file_path, 'r', encoding='utf-8', errors='strict') as f:
                content = f.read(1024)  # Read first 1KB
                if not content.strip():
                    errors.append("Text file is empty")
        except UnicodeDecodeError:
            errors.append("Text file is not valid UTF-8")
        except Exception as e:
            errors.append(f"Cannot read text file: {e}")
        return errors

class FileRouter:
    """Routes files to appropriate directories with metadata"""
    
    def __init__(self, base_path: str = "training_data", config: Dict[str, Any] = None):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        self.config = config or {}
        self.detector = MediaTypeDetector()
        self.validator = FileValidator(config)
        
        # Create directory structure
        self._ensure_directory_structure()
    
    def route_file(
        self,
        src_path: Union[str, Path],
        group: str,
        label: str,
        split: str,
        uploader_id: str,
        uploader_role: str,
        media_type: Optional[str] = None,
        move: bool = True,
        dataset_id: Optional[str] = None
    ) -> FileMetadata:
        """
        Route a file to the appropriate directory structure.
        
        Args:
            src_path: Source file path
            group: Taxonomy group (e.g., 'internal_organs')
            label: Taxonomy label (e.g., 'heart')
            split: Data split ('train', 'val', 'test')
            uploader_id: ID of user uploading the file
            uploader_role: Role of user uploading the file
            media_type: Force specific media type (optional)
            move: Move file instead of copy
            dataset_id: Dataset ID for organization
        
        Returns:
            FileMetadata object with routing information
        """
        src_path = Path(src_path)
        original_filename = src_path.name
        
        # Detect media type if not provided
        if media_type is None:
            detected_type, mime_type, detection_metadata = self.detector.detect_media_type(src_path)
            media_type = detected_type
        else:
            mime_type, _ = mimetypes.guess_type(str(src_path))
            detection_metadata = {}
        
        # Validate file
        is_valid, validation_errors = self.validator.validate_file(src_path, media_type)
        if not is_valid:
            raise FileRoutingError(f"File validation failed: {', '.join(validation_errors)}")
        
        # Generate destination path
        dest_dir = self.base_path / media_type / split / group / label
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        file_stem = src_path.stem
        file_ext = src_path.suffix
        unique_id = str(uuid.uuid4())[:8]
        new_filename = f"{file_stem}_{unique_id}{file_ext}"
        dest_path = dest_dir / new_filename
        
        # Handle filename conflicts
        counter = 1
        while dest_path.exists():
            new_filename = f"{file_stem}_{unique_id}_{counter}{file_ext}"
            dest_path = dest_dir / new_filename
            counter += 1
        
        # Calculate checksum before moving
        checksum = self._calculate_checksum(src_path)
        file_size = src_path.stat().st_size
        
        # Move or copy file
        try:
            if move:
                shutil.move(str(src_path), str(dest_path))
            else:
                shutil.copy2(str(src_path), str(dest_path))
        except Exception as e:
            raise FileRoutingError(f"Failed to route file: {e}")
        
        # Create metadata
        relative_path = str(dest_path.relative_to(self.base_path))
        metadata = FileMetadata(
            original_filename=original_filename,
            new_filename=new_filename,
            path=relative_path,
            media_type=media_type,
            mime_type=mime_type,
            group=group,
            label=label,
            split=split,
            size_bytes=file_size,
            checksum=checksum,
            uploader_id=uploader_id,
            uploader_role=uploader_role,
            created_at=datetime.utcnow().isoformat(),
            validation_errors=validation_errors
        )
        
        # Add detection metadata
        if 'width' in detection_metadata:
            metadata.width = detection_metadata['width']
        if 'height' in detection_metadata:
            metadata.height = detection_metadata['height']
        if 'duration' in detection_metadata:
            metadata.duration = detection_metadata['duration']
        if 'channels' in detection_metadata:
            metadata.channels = detection_metadata['channels']
        if 'sample_rate' in detection_metadata:
            metadata.sample_rate = detection_metadata['sample_rate']
        
        # Calculate quality score
        metadata.quality_score = self._calculate_quality_score(dest_path, media_type, detection_metadata)
        
        # Write metadata file
        self._write_metadata_file(dest_path, metadata)
        
        logger.info(f"Routed file {original_filename} -> {relative_path}")
        return metadata
    
    def batch_route_files(
        self,
        file_mappings: List[Dict[str, Any]],
        uploader_id: str,
        uploader_role: str,
        dataset_id: Optional[str] = None
    ) -> List[Tuple[str, Union[FileMetadata, Exception]]]:
        """
        Route multiple files in batch.
        
        Args:
            file_mappings: List of dicts with keys: src_path, group, label, split, media_type (optional)
            uploader_id: ID of user uploading files
            uploader_role: Role of user uploading files
            dataset_id: Dataset ID for organization
        
        Returns:
            List of (filename, result) tuples where result is FileMetadata or Exception
        """
        results = []
        
        for mapping in file_mappings:
            src_path = mapping['src_path']
            filename = Path(src_path).name
            
            try:
                metadata = self.route_file(
                    src_path=src_path,
                    group=mapping['group'],
                    label=mapping['label'],
                    split=mapping['split'],
                    uploader_id=uploader_id,
                    uploader_role=uploader_role,
                    media_type=mapping.get('media_type'),
                    move=mapping.get('move', True),
                    dataset_id=dataset_id
                )
                results.append((filename, metadata))
            except Exception as e:
                logger.error(f"Failed to route file {filename}: {e}")
                results.append((filename, e))
        
        return results
    
    def get_file_info(self, file_path: Union[str, Path]) -> Optional[FileMetadata]:
        """Get metadata for a routed file"""
        file_path = Path(file_path)
        metadata_path = file_path.parent / f"{file_path.name}.meta.json"
        
        if metadata_path.exists():
            try:
                with open(metadata_path, 'r') as f:
                    data = json.load(f)
                return FileMetadata(**data)
            except Exception as e:
                logger.error(f"Failed to read metadata for {file_path}: {e}")
        
        return None
    
    def cleanup_orphaned_files(self, dry_run: bool = True) -> List[str]:
        """Clean up files without corresponding metadata"""
        orphaned_files = []
        
        for file_path in self.base_path.rglob("*"):
            if file_path.is_file() and not file_path.name.endswith('.meta.json'):
                metadata_path = file_path.parent / f"{file_path.name}.meta.json"
                if not metadata_path.exists():
                    orphaned_files.append(str(file_path))
                    if not dry_run:
                        try:
                            file_path.unlink()
                            logger.info(f"Removed orphaned file: {file_path}")
                        except Exception as e:
                            logger.error(f"Failed to remove orphaned file {file_path}: {e}")
        
        return orphaned_files
    
    def _ensure_directory_structure(self):
        """Create required directory structure"""
        media_types = ['images', 'text', 'audio', 'video']
        splits = ['train', 'val', 'test']
        
        for media_type in media_types:
            for split in splits:
                dir_path = self.base_path / media_type / split
                dir_path.mkdir(parents=True, exist_ok=True)
    
    def _calculate_checksum(self, file_path: Path) -> str:
        """Calculate SHA-256 checksum of file"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    
    def _calculate_quality_score(self, file_path: Path, media_type: str, metadata: Dict[str, Any]) -> float:
        """Calculate quality score for file (0.0 to 1.0)"""
        score = 0.5  # Base score
        
        try:
            if media_type == 'images' and PIL_AVAILABLE:
                with Image.open(file_path) as img:
                    # Score based on resolution
                    pixels = img.width * img.height
                    if pixels >= 1920 * 1080:  # HD+
                        score += 0.3
                    elif pixels >= 1280 * 720:  # HD
                        score += 0.2
                    elif pixels >= 640 * 480:  # SD
                        score += 0.1
                    
                    # Score based on format
                    if img.format in ['PNG', 'TIFF']:
                        score += 0.1
                    
                    # Check for corruption
                    img.verify()
                    score += 0.1
            
            elif media_type == 'audio' and 'sample_rate' in metadata:
                # Score based on sample rate
                sr = metadata.get('sample_rate', 0)
                if sr >= 44100:
                    score += 0.2
                elif sr >= 22050:
                    score += 0.1
                
                # Score based on duration
                duration = metadata.get('duration', 0)
                if 1.0 <= duration <= 300:  # 1 second to 5 minutes
                    score += 0.2
            
            elif media_type == 'video' and 'width' in metadata:
                # Score based on resolution
                width = metadata.get('width', 0)
                height = metadata.get('height', 0)
                if width >= 1920 and height >= 1080:
                    score += 0.3
                elif width >= 1280 and height >= 720:
                    score += 0.2
                elif width >= 640 and height >= 480:
                    score += 0.1
        
        except Exception as e:
            logger.warning(f"Quality calculation failed for {file_path}: {e}")
            score = 0.3  # Lower score for files we can't analyze
        
        return min(1.0, max(0.0, score))
    
    def _write_metadata_file(self, file_path: Path, metadata: FileMetadata):
        """Write metadata to companion JSON file"""
        metadata_path = file_path.parent / f"{file_path.name}.meta.json"
        
        try:
            with open(metadata_path, 'w') as f:
                json.dump(asdict(metadata), f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to write metadata for {file_path}: {e}")

# Global router instance
_file_router: Optional[FileRouter] = None

def get_file_router(base_path: str = "training_data", config: Dict[str, Any] = None) -> FileRouter:
    """Get global file router instance"""
    global _file_router
    if _file_router is None:
        _file_router = FileRouter(base_path, config)
    return _file_router

# Export commonly used items
__all__ = [
    'FileRouter', 'MediaTypeDetector', 'FileValidator', 'FileMetadata',
    'FileRoutingError', 'MediaDetectionError',
    'get_file_router'
]