"""
Comparison service for handling media comparisons
"""

import asyncio
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime
import logging

from database.models import MediaItem, Comparison, ProcessingJob
from src.processors.image_processor import ImageProcessor
from src.processors.text_processor import TextProcessor
from src.processors.audio_processor import AudioProcessor
from src.processors.video_processor import VideoProcessor

logger = logging.getLogger(__name__)

class ComparisonService:
    """Service for handling media comparisons"""
    
    def __init__(self):
        self.processors = {
            "image": ImageProcessor(),
            "text": TextProcessor(),
            "audio": AudioProcessor(),
            "video": VideoProcessor()
        }
    
    async def start_comparison(
        self, 
        source_id: int, 
        target_id: int, 
        algorithm: str, 
        db: Session
    ) -> ProcessingJob:
        """Start a comparison job"""
        # Validate media items
        source_media = db.query(MediaItem).filter(MediaItem.id == source_id).first()
        target_media = db.query(MediaItem).filter(MediaItem.id == target_id).first()
        
        if not source_media or not target_media:
            raise ValueError("Media items not found")
        
        if source_media.file_type != target_media.file_type:
            raise ValueError("Media types must match for comparison")
        
        # Create processing job
        job = ProcessingJob(
            job_type="comparison",
            status="pending",
            data={
                "source_id": source_id,
                "target_id": target_id,
                "algorithm": algorithm,
                "media_type": source_media.file_type
            }
        )
        
        db.add(job)
        db.commit()
        db.refresh(job)
        
        return job
    
    async def process_comparison(self, job_id: int, db: Session):
        """Process a comparison job"""
        job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
        if not job:
            return
        
        try:
            # Update job status
            job.status = "running"
            job.progress = 0.1
            db.commit()
            
            # Get job data
            data = job.data
            source_id = data["source_id"]
            target_id = data["target_id"]
            algorithm = data["algorithm"]
            media_type = data["media_type"]
            
            # Get media items
            source_media = db.query(MediaItem).filter(MediaItem.id == source_id).first()
            target_media = db.query(MediaItem).filter(MediaItem.id == target_id).first()
            
            job.progress = 0.3
            db.commit()
            
            # Perform comparison
            processor = self.processors.get(media_type)
            if not processor:
                raise ValueError(f"No processor available for media type: {media_type}")
            
            result = await processor.compare(
                source_media.file_path,
                target_media.file_path,
                algorithm
            )
            
            job.progress = 0.8
            db.commit()
            
            # Create comparison record
            comparison = Comparison(
                source_media_id=source_id,
                target_media_id=target_id,
                comparison_type=media_type,
                algorithm_used=algorithm,
                similarity_score=result.get("similarity_score", 0.0),
                results=result
            )
            
            db.add(comparison)
            db.commit()
            db.refresh(comparison)
            
            # Update job
            job.status = "completed"
            job.progress = 1.0
            job.comparison_id = comparison.id
            job.completed_at = datetime.now()
            db.commit()
            
            logger.info(f"Comparison job {job_id} completed successfully")
            
        except Exception as e:
            logger.error(f"Comparison job {job_id} failed: {str(e)}")
            job.status = "failed"
            job.error_message = str(e)
            db.commit()
    
    def list_comparisons(
        self, 
        db: Session, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Comparison]:
        """List comparison results"""
        return db.query(Comparison).offset(skip).limit(limit).all()
    
    def get_comparison(self, db: Session, comparison_id: int) -> Optional[Comparison]:
        """Get a specific comparison"""
        return db.query(Comparison).filter(Comparison.id == comparison_id).first()
    
    async def compare_with_dataset(
        self,
        query_media_id: int,
        dataset_id: int,
        algorithm: str,
        threshold: float,
        db: Session
    ) -> List[Dict[str, Any]]:
        """Compare a media item against a dataset"""
        # Implementation for dataset comparison
        # This would involve comparing the query media against all items in the dataset
        pass
    
    async def batch_compare(
        self,
        media_ids: List[int],
        algorithm: str,
        db: Session
    ) -> ProcessingJob:
        """Start a batch comparison job"""
        # Implementation for batch comparisons
        pass
