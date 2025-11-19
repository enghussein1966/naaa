"""
Celery tasks for file processing operations.
Handles batch file operations, media validation, and dataset organization.
"""

import os
import shutil
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path

from training.celery_app import celery_app, DatabaseTask
from database.models import Dataset, File as FileModel, AuditLog
from core.file_router import get_file_router, FileRoutingError
from core.data_splitter import get_split_manager

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, base=DatabaseTask, name='training.tasks.file_tasks.batch_route_files')
def batch_route_files(
    self, 
    dataset_id: str, 
    file_mappings: List[Dict[str, Any]], 
    uploader_id: str,
    uploader_role: str
) -> Dict[str, Any]:
    """
    Route multiple files in batch using the file router system.
    
    Args:
        dataset_id: Target dataset ID
        file_mappings: List of file routing specifications
        uploader_id: ID of user uploading files
        uploader_role: Role of uploader
    
    Returns:
        Dict with routing results and statistics
    """
    logger.info(f"Starting batch file routing for dataset {dataset_id}")
    
    try:
        # Validate dataset exists
        dataset = self.db.query(Dataset).filter(Dataset.id == dataset_id).first()
        if not dataset:
            raise ValueError(f"Dataset {dataset_id} not found")
        
        # Get file router
        file_router = get_file_router()
        
        # Process files
        results = []
        success_count = 0
        failure_count = 0
        
        total_files = len(file_mappings)
        
        for i, mapping in enumerate(file_mappings):
            try:
                # Update task progress
                progress = (i / total_files) * 100
                self.update_state(
                    state='PROGRESS',
                    meta={
                        'current': i,
                        'total': total_files,
                        'progress': progress,
                        'status': f'Processing file {i+1}/{total_files}'
                    }
                )
                
                # Route the file
                metadata = file_router.route_file(
                    src_path=mapping['src_path'],
                    group=mapping['group'],
                    label=mapping['label'],
                    split=mapping['split'],
                    uploader_id=uploader_id,
                    uploader_role=uploader_role,
                    media_type=mapping.get('media_type'),
                    move=mapping.get('move', True),
                    dataset_id=dataset_id
                )
                
                # Create database record
                db_file = FileModel(
                    dataset_id=dataset_id,
                    filename=metadata.new_filename,
                    original_filename=metadata.original_filename,
                    path=metadata.path,
                    media_type=metadata.media_type,
                    mime_type=metadata.mime_type,
                    group=metadata.group,
                    label=metadata.label,
                    split=metadata.split,
                    size_bytes=metadata.size_bytes,
                    checksum=metadata.checksum,
                    width=metadata.width,
                    height=metadata.height,
                    duration=metadata.duration,
                    quality_score=metadata.quality_score,
                    uploader_id=uploader_id
                )
                
                self.db.add(db_file)
                
                results.append({
                    'filename': metadata.original_filename,
                    'status': 'success',
                    'new_path': metadata.path,
                    'file_id': db_file.id
                })
                
                success_count += 1
                
            except Exception as e:
                logger.error(f"Failed to route file {mapping.get('src_path', 'unknown')}: {e}")
                
                results.append({
                    'filename': mapping.get('src_path', 'unknown'),
                    'status': 'failed',
                    'error': str(e)
                })
                
                failure_count += 1
        
        # Update dataset statistics
        self._update_dataset_statistics(dataset_id)
        
        # Commit all changes
        self.db.commit()
        
        logger.info(f"Batch routing completed: {success_count} success, {failure_count} failures")
        
        return {
            'dataset_id': dataset_id,
            'total_files': total_files,
            'success_count': success_count,
            'failure_count': failure_count,
            'results': results
        }
    
    except Exception as e:
        logger.error(f"Batch file routing failed: {e}")
        self.db.rollback()
        raise

@celery_app.task(bind=True, base=DatabaseTask, name='training.tasks.file_tasks.validate_media_files')
def validate_media_files(self, dataset_id: str) -> Dict[str, Any]:
    """
    Validate all media files in a dataset for corruption and quality issues.
    
    Args:
        dataset_id: Dataset to validate
    
    Returns:
        Dict with validation results
    """
    logger.info(f"Starting media validation for dataset {dataset_id}")
    
    dataset = self.db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise ValueError(f"Dataset {dataset_id} not found")
    
    files = self.db.query(FileModel).filter(FileModel.dataset_id == dataset_id).all()
    
    validation_results = {
        'dataset_id': dataset_id,
        'total_files': len(files),
        'valid_files': 0,
        'corrupted_files': 0,
        'missing_files': 0,
        'low_quality_files': 0,
        'issues': []
    }
    
    for i, file_record in enumerate(files):
        try:
            # Update progress
            progress = (i / len(files)) * 100
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': i,
                    'total': len(files),
                    'progress': progress,
                    'status': f'Validating {file_record.filename}'
                }
            )
            
            file_path = Path('training_data') / file_record.path
            
            # Check if file exists
            if not file_path.exists():
                validation_results['missing_files'] += 1
                validation_results['issues'].append({
                    'file_id': file_record.id,
                    'filename': file_record.filename,
                    'issue': 'missing',
                    'description': 'File not found on disk'
                })
                continue
            
            # Validate based on media type
            is_valid, quality_score = _validate_media_file(file_path, file_record.media_type)
            
            if not is_valid:
                validation_results['corrupted_files'] += 1
                validation_results['issues'].append({
                    'file_id': file_record.id,
                    'filename': file_record.filename,
                    'issue': 'corrupted',
                    'description': 'File appears to be corrupted'
                })
            elif quality_score < 0.3:
                validation_results['low_quality_files'] += 1
                validation_results['issues'].append({
                    'file_id': file_record.id,
                    'filename': file_record.filename,
                    'issue': 'low_quality',
                    'description': f'Low quality score: {quality_score:.2f}'
                })
            else:
                validation_results['valid_files'] += 1
            
            # Update quality score in database
            if file_record.quality_score != quality_score:
                file_record.quality_score = quality_score
        
        except Exception as e:
            logger.error(f"Failed to validate file {file_record.filename}: {e}")
            validation_results['issues'].append({
                'file_id': file_record.id,
                'filename': file_record.filename,
                'issue': 'validation_error',
                'description': str(e)
            })
    
    self.db.commit()
    
    logger.info(f"Media validation completed for dataset {dataset_id}")
    return validation_results

@celery_app.task(bind=True, base=DatabaseTask, name='training.tasks.file_tasks.reorganize_dataset')
def reorganize_dataset(self, dataset_id: str, new_split_config: Dict[str, float]) -> Dict[str, Any]:
    """
    Reorganize dataset with new split configuration.
    
    Args:
        dataset_id: Dataset to reorganize
        new_split_config: New split ratios
    
    Returns:
        Dict with reorganization results
    """
    logger.info(f"Starting dataset reorganization for {dataset_id}")
    
    try:
        # Get dataset and files
        dataset = self.db.query(Dataset).filter(Dataset.id == dataset_id).first()
        if not dataset:
            raise ValueError(f"Dataset {dataset_id} not found")
        
        files = self.db.query(FileModel).filter(FileModel.dataset_id == dataset_id).all()
        
        if not files:
            return {
                'dataset_id': dataset_id,
                'message': 'No files to reorganize',
                'moved_files': 0
            }
        
        # Get split manager and create new split
        split_manager = get_split_manager()
        
        file_paths = [f'training_data/{f.path}' for f in files]
        labels = [f.label for f in files]
        
        # Create new split configuration
        from core.data_splitter import SplitConfig
        split_config = SplitConfig(
            train_ratio=new_split_config.get('train', 0.8),
            val_ratio=new_split_config.get('val', 0.1),
            test_ratio=new_split_config.get('test', 0.1)
        )
        
        split_result = split_manager.create_split(dataset_id, file_paths, labels, split_config)
        
        # Move files to new locations
        moved_files = 0
        errors = []
        
        # Create mapping of old path to new split
        file_split_mapping = {}
        for split_name in ['train', 'val', 'test']:
            split_files = getattr(split_result, f'{split_name}_files')
            for file_path in split_files:
                file_split_mapping[file_path] = split_name
        
        for file_record in files:
            try:
                old_path = Path('training_data') / file_record.path
                file_key = str(old_path)
                
                if file_key in file_split_mapping:
                    new_split = file_split_mapping[file_key]
                    
                    if file_record.split != new_split:
                        # Calculate new path
                        path_parts = file_record.path.split('/')
                        path_parts[1] = new_split  # Replace split part
                        new_relative_path = '/'.join(path_parts)
                        new_full_path = Path('training_data') / new_relative_path
                        
                        # Create new directory
                        new_full_path.parent.mkdir(parents=True, exist_ok=True)
                        
                        # Move file
                        shutil.move(str(old_path), str(new_full_path))
                        
                        # Update database record
                        file_record.path = new_relative_path
                        file_record.split = new_split
                        
                        moved_files += 1
                        
                        logger.info(f"Moved {file_record.filename} from {file_record.split} to {new_split}")
            
            except Exception as e:
                logger.error(f"Failed to move file {file_record.filename}: {e}")
                errors.append({
                    'filename': file_record.filename,
                    'error': str(e)
                })
        
        # Update dataset split configuration
        dataset.split_config = new_split_config
        
        # Update dataset statistics
        self._update_dataset_statistics(dataset_id)
        
        self.db.commit()
        
        return {
            'dataset_id': dataset_id,
            'moved_files': moved_files,
            'errors': errors,
            'new_split_counts': {
                'train': split_result.train_count,
                'val': split_result.val_count,
                'test': split_result.test_count
            }
        }
    
    except Exception as e:
        logger.error(f"Dataset reorganization failed: {e}")
        self.db.rollback()
        raise

@celery_app.task(bind=True, base=DatabaseTask, name='training.tasks.file_tasks.cleanup_orphaned_files')
def cleanup_orphaned_files(self, dry_run: bool = True) -> Dict[str, Any]:
    """
    Clean up orphaned files that exist on disk but not in database.
    
    Args:
        dry_run: If True, only report what would be deleted
    
    Returns:
        Dict with cleanup results
    """
    logger.info(f"Starting orphaned file cleanup (dry_run={dry_run})")
    
    try:
        file_router = get_file_router()
        orphaned_files = file_router.cleanup_orphaned_files(dry_run=dry_run)
        
        return {
            'orphaned_files_found': len(orphaned_files),
            'orphaned_files': orphaned_files,
            'dry_run': dry_run,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Orphaned file cleanup failed: {e}")
        raise

@celery_app.task(bind=True, base=DatabaseTask, name='training.tasks.file_tasks.generate_dataset_report')
def generate_dataset_report(self, dataset_id: str) -> Dict[str, Any]:
    """
    Generate comprehensive dataset report with statistics and analysis.
    
    Args:
        dataset_id: Dataset to analyze
    
    Returns:
        Dict with dataset report
    """
    logger.info(f"Generating dataset report for {dataset_id}")
    
    dataset = self.db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise ValueError(f"Dataset {dataset_id} not found")
    
    files = self.db.query(FileModel).filter(FileModel.dataset_id == dataset_id).all()
    
    # Basic statistics
    total_files = len(files)
    total_size = sum(f.size_bytes for f in files)
    
    # Split distribution
    split_distribution = {'train': 0, 'val': 0, 'test': 0}
    for file_record in files:
        split_distribution[file_record.split] = split_distribution.get(file_record.split, 0) + 1
    
    # Class distribution
    class_distribution = {}
    for file_record in files:
        key = f"{file_record.group}.{file_record.label}"
        class_distribution[key] = class_distribution.get(key, 0) + 1
    
    # Quality distribution
    quality_scores = [f.quality_score for f in files if f.quality_score is not None]
    avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
    
    # File type distribution
    file_types = {}
    for file_record in files:
        ext = Path(file_record.filename).suffix.lower()
        file_types[ext] = file_types.get(ext, 0) + 1
    
    # Generate recommendations
    recommendations = []
    
    # Check class balance
    if class_distribution:
        min_count = min(class_distribution.values())
        max_count = max(class_distribution.values())
        if max_count > 0 and min_count / max_count < 0.1:
            recommendations.append("Consider balancing classes - significant imbalance detected")
    
    # Check split sizes
    if split_distribution['val'] == 0:
        recommendations.append("Add validation data for better model evaluation")
    
    if split_distribution['test'] == 0:
        recommendations.append("Add test data for final model evaluation")
    
    # Check quality
    if avg_quality < 0.5:
        recommendations.append("Consider reviewing data quality - low average quality score")
    
    report = {
        'dataset_id': dataset_id,
        'dataset_name': dataset.name,
        'media_type': dataset.media_type,
        'generated_at': datetime.utcnow().isoformat(),
        'statistics': {
            'total_files': total_files,
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'average_quality_score': round(avg_quality, 3),
            'split_distribution': split_distribution,
            'class_distribution': class_distribution,
            'file_type_distribution': file_types
        },
        'analysis': {
            'class_balance_ratio': round(min(class_distribution.values()) / max(class_distribution.values()), 3) if class_distribution else 0,
            'has_validation_data': split_distribution['val'] > 0,
            'has_test_data': split_distribution['test'] > 0,
            'quality_issues': len([q for q in quality_scores if q < 0.3])
        },
        'recommendations': recommendations
    }
    
    logger.info(f"Dataset report generated for {dataset_id}")
    return report

# Helper functions
def _validate_media_file(file_path: Path, media_type: str) -> tuple[bool, float]:
    """Validate a media file and return validity and quality score"""
    try:
        if media_type == 'images':
            return _validate_image_file(file_path)
        elif media_type == 'audio':
            return _validate_audio_file(file_path)
        elif media_type == 'video':
            return _validate_video_file(file_path)
        elif media_type == 'text':
            return _validate_text_file(file_path)
        else:
            return True, 0.5  # Unknown type, assume valid with medium quality
    except Exception as e:
        logger.warning(f"Validation failed for {file_path}: {e}")
        return False, 0.0

def _validate_image_file(file_path: Path) -> tuple[bool, float]:
    """Validate image file"""
    try:
        from PIL import Image
        
        with Image.open(file_path) as img:
            # Basic validation - try to load the image
            img.verify()
            
            # Reopen for quality assessment
            with Image.open(file_path) as img:
                width, height = img.size
                
                # Quality score based on resolution and format
                quality_score = 0.5
                
                # Resolution scoring
                pixels = width * height
                if pixels >= 1920 * 1080:
                    quality_score += 0.3
                elif pixels >= 1280 * 720:
                    quality_score += 0.2
                elif pixels >= 640 * 480:
                    quality_score += 0.1
                
                # Format scoring
                if img.format in ['PNG', 'TIFF']:
                    quality_score += 0.1
                elif img.format == 'JPEG':
                    quality_score += 0.05
                
                # Size check (too small is low quality)
                if width < 64 or height < 64:
                    quality_score = max(0.1, quality_score - 0.3)
                
                return True, min(1.0, quality_score)
    
    except Exception:
        return False, 0.0

def _validate_audio_file(file_path: Path) -> tuple[bool, float]:
    """Validate audio file"""
    try:
        import librosa
        
        # Try to load audio
        y, sr = librosa.load(str(file_path), sr=None, duration=1.0)  # Load first second
        
        # Basic quality assessment
        quality_score = 0.5
        
        # Sample rate scoring
        if sr >= 44100:
            quality_score += 0.2
        elif sr >= 22050:
            quality_score += 0.1
        
        # Signal quality (basic RMS check)
        rms = librosa.feature.rms(y=y)[0]
        avg_rms = float(rms.mean())
        
        if avg_rms > 0.01:
            quality_score += 0.2
        elif avg_rms > 0.001:
            quality_score += 0.1
        
        return True, min(1.0, quality_score)
    
    except Exception:
        return False, 0.0

def _validate_video_file(file_path: Path) -> tuple[bool, float]:
    """Validate video file"""
    try:
        import cv2
        
        cap = cv2.VideoCapture(str(file_path))
        
        if not cap.isOpened():
            return False, 0.0
        
        # Get video properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        cap.release()
        
        # Quality scoring
        quality_score = 0.5
        
        # Resolution scoring
        if width >= 1920 and height >= 1080:
            quality_score += 0.3
        elif width >= 1280 and height >= 720:
            quality_score += 0.2
        elif width >= 640 and height >= 480:
            quality_score += 0.1
        
        # Frame rate scoring
        if fps >= 30:
            quality_score += 0.1
        elif fps >= 24:
            quality_score += 0.05
        
        # Duration check (too short is lower quality)
        duration = frame_count / fps if fps > 0 else 0
        if duration < 1:
            quality_score = max(0.2, quality_score - 0.2)
        
        return True, min(1.0, quality_score)
    
    except Exception:
        return False, 0.0

def _validate_text_file(file_path: Path) -> tuple[bool, float]:
    """Validate text file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if not content.strip():
            return False, 0.0
        
        # Basic quality assessment
        quality_score = 0.5
        
        # Length scoring
        if len(content) > 1000:
            quality_score += 0.2
        elif len(content) > 100:
            quality_score += 0.1
        
        # Character variety (simple measure)
        unique_chars = len(set(content.lower()))
        if unique_chars > 50:
            quality_score += 0.2
        elif unique_chars > 20:
            quality_score += 0.1
        
        return True, min(1.0, quality_score)
    
    except Exception:
        return False, 0.0

def _update_dataset_statistics(self, dataset_id: str):
    """Update dataset statistics in database"""
    dataset = self.db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        return
    
    files = self.db.query(FileModel).filter(FileModel.dataset_id == dataset_id).all()
    
    # Update counts
    dataset.total_files = len(files)
    dataset.total_size_bytes = sum(f.size_bytes for f in files)
    
    # Update split counts
    split_counts = {'train': 0, 'val': 0, 'test': 0}
    for file_record in files:
        split_counts[file_record.split] = split_counts.get(file_record.split, 0) + 1
    
    dataset.train_count = split_counts['train']
    dataset.val_count = split_counts['val'] 
    dataset.test_count = split_counts['test']
    
    # Update class distribution
    class_distribution = {}
    for file_record in files:
        key = f"{file_record.group}.{file_record.label}"
        class_distribution[key] = class_distribution.get(key, 0) + 1
    
    dataset.class_distribution = class_distribution

# Export tasks
__all__ = [
    'batch_route_files',
    'validate_media_files',
    'reorganize_dataset', 
    'cleanup_orphaned_files',
    'generate_dataset_report'
]