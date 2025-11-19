"""
Training service for processing new data and extracting embeddings
"""

import os
import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import numpy as np
from sqlalchemy.orm import Session

from ...database import MediaItem, MediaEmbedding, TrainingSession, TrainingSessionItem
from ...src.processors.image_processor import ImageProcessor
from ...src.processors.text_processor import TextProcessor
from ...src.processors.audio_processor import AudioProcessor
from ..services.media_service import MediaService

logger = logging.getLogger(__name__)

class TrainingService:
    """Service for training pipeline and embedding extraction"""
    
    def __init__(self):
        self.media_service = MediaService()
        self.image_processor = ImageProcessor()
        self.text_processor = TextProcessor()
        self.audio_processor = AudioProcessor()
        
    async def start_training_session(
        self, 
        file_paths: List[str], 
        config: Dict[str, Any],
        db: Session,
        session_name: Optional[str] = None
    ) -> TrainingSession:
        """Start a new training session"""
        
        if not session_name:
            session_name = f"Training_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Create training session
        training_session = TrainingSession(
            session_name=session_name,
            total_files=len(file_paths),
            config=config,
            status='running'
        )
        
        db.add(training_session)
        db.commit()
        db.refresh(training_session)
        
        # Process files
        try:
            await self.process_training_files(training_session, file_paths, config, db)
            
            # Update session status
            training_session.status = 'completed'
            training_session.end_time = datetime.now()
            
        except Exception as e:
            training_session.status = 'failed'
            training_session.error_message = str(e)
            training_session.end_time = datetime.now()
            logger.error(f"Training session failed: {str(e)}")
            
        db.commit()
        return training_session
    
    async def process_training_files(
        self,
        session: TrainingSession,
        file_paths: List[str],
        config: Dict[str, Any],
        db: Session
    ):
        """Process all files in the training session"""
        
        for file_path in file_paths:
            try:
                # Create training session item
                session_item = TrainingSessionItem(
                    session_id=session.id,
                    processing_status='processing',
                    processing_start_time=datetime.now()
                )
                
                # Check if file already exists
                existing_media = db.query(MediaItem).filter(
                    MediaItem.file_path == file_path
                ).first()
                
                if existing_media and config.get('duplicate_detection', True):
                    # Skip duplicate
                    session_item.processing_status = 'completed'
                    session_item.processing_end_time = datetime.now()
                    session_item.media_item_id = existing_media.id
                    logger.info(f"Skipped duplicate file: {file_path}")
                    
                else:
                    # Process new file
                    media_item = await self.process_single_file(file_path, config, db)
                    
                    if media_item:
                        session_item.media_item_id = media_item.id
                        
                        # Extract embeddings
                        embeddings_count = await self.extract_embeddings(media_item, config, db)
                        session_item.embeddings_generated = embeddings_count
                        
                        session_item.processing_status = 'completed'
                        session.processed_files += 1
                        
                    else:
                        session_item.processing_status = 'failed'
                        session_item.error_message = "Failed to process file"
                        session.failed_files += 1
                
                session_item.processing_end_time = datetime.now()
                db.add(session_item)
                
            except Exception as e:
                session.failed_files += 1
                logger.error(f"Error processing {file_path}: {str(e)}")
                
                # Create failed session item
                session_item = TrainingSessionItem(
                    session_id=session.id,
                    processing_status='failed',
                    processing_start_time=datetime.now(),
                    processing_end_time=datetime.now(),
                    error_message=str(e)
                )
                db.add(session_item)
            
            db.commit()
    
    async def process_single_file(
        self,
        file_path: str,
        config: Dict[str, Any],
        db: Session
    ) -> Optional[MediaItem]:
        """Process a single file and create media item"""
        
        try:
            # Use existing media service to handle file upload
            from fastapi import UploadFile
            
            # Create a mock UploadFile object for processing
            path = Path(file_path)
            
            # Copy file to upload directory if needed
            if not file_path.startswith(str(self.media_service.upload_dir)):
                import shutil
                dest_path = self.media_service.upload_dir / path.name
                shutil.copy2(file_path, dest_path)
                file_path = str(dest_path)
            
            # Create media item directly
            file_type = self.media_service._determine_file_type(path.suffix.lower())
            file_size = path.stat().st_size
            
            import mimetypes
            mime_type, _ = mimetypes.guess_type(str(path))
            if not mime_type:
                mime_type = "application/octet-stream"
            
            # Extract metadata
            metadata = await self.media_service._extract_metadata(path, file_type)
            
            media_item = MediaItem(
                file_path=file_path,
                file_name=path.name,
                file_type=file_type,
                file_size=file_size,
                mime_type=mime_type,
                metadata=metadata
            )
            
            db.add(media_item)
            db.commit()
            db.refresh(media_item)
            
            return media_item
            
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")
            return None
    
    async def extract_embeddings(
        self,
        media_item: MediaItem,
        config: Dict[str, Any],
        db: Session
    ) -> int:
        """Extract embeddings for a media item"""
        
        embeddings_count = 0
        
        try:
            if media_item.file_type == 'image':
                embeddings_count += await self.extract_image_embeddings(media_item, config, db)
                
            elif media_item.file_type == 'text':
                embeddings_count += await self.extract_text_embeddings(media_item, config, db)
                
            elif media_item.file_type == 'audio':
                embeddings_count += await self.extract_audio_embeddings(media_item, config, db)
                
            elif media_item.file_type == 'video':
                # For video, extract image embeddings from keyframes
                embeddings_count += await self.extract_video_embeddings(media_item, config, db)
            
        except Exception as e:
            logger.error(f"Error extracting embeddings for {media_item.file_name}: {str(e)}")
        
        return embeddings_count
    
    async def extract_image_embeddings(
        self,
        media_item: MediaItem,
        config: Dict[str, Any],
        db: Session
    ) -> int:
        """Extract image embeddings"""
        
        embeddings_count = 0
        
        try:
            image = self.image_processor.load_image(media_item.file_path)
            
            # Extract CLIP embeddings
            if 'CLIP' in config.get('image_model', 'CLIP'):
                clip_features = self.image_processor.extract_clip_features(image)
                
                embedding = MediaEmbedding(
                    media_item_id=media_item.id,
                    embedding_type='clip',
                    model_version=config.get('image_model', 'ViT-B/32'),
                    embedding_data=clip_features.tobytes()
                )
                db.add(embedding)
                embeddings_count += 1
            
            # Extract EfficientNet embeddings if configured
            if 'EfficientNet' in config.get('image_model', ''):
                efficientnet_features = self.image_processor.extract_efficientnet_features(image)
                
                embedding = MediaEmbedding(
                    media_item_id=media_item.id,
                    embedding_type='efficientnet',
                    model_version='B0',
                    embedding_data=efficientnet_features.tobytes()
                )
                db.add(embedding)
                embeddings_count += 1
            
            db.commit()
            
        except Exception as e:
            logger.error(f"Error extracting image embeddings: {str(e)}")
        
        return embeddings_count
    
    async def extract_text_embeddings(
        self,
        media_item: MediaItem,
        config: Dict[str, Any],
        db: Session
    ) -> int:
        """Extract text embeddings"""
        
        embeddings_count = 0
        
        try:
            text_content = self.text_processor.load_text(media_item.file_path)
            
            # Extract sentence transformer embeddings
            text_features = self.text_processor.extract_sentence_embeddings(text_content)
            
            embedding = MediaEmbedding(
                media_item_id=media_item.id,
                embedding_type='sentence_transformer',
                model_version=config.get('text_model', 'all-MiniLM-L6-v2'),
                embedding_data=text_features.tobytes()
            )
            
            db.add(embedding)
            embeddings_count += 1
            db.commit()
            
        except Exception as e:
            logger.error(f"Error extracting text embeddings: {str(e)}")
        
        return embeddings_count
    
    async def extract_audio_embeddings(
        self,
        media_item: MediaItem,
        config: Dict[str, Any],
        db: Session
    ) -> int:
        """Extract audio embeddings"""
        
        embeddings_count = 0
        
        try:
            audio_data, sample_rate = self.audio_processor.load_audio(media_item.file_path)
            
            # Extract MFCC features
            if 'MFCC' in config.get('audio_features', 'MFCC'):
                mfcc_features = self.audio_processor.extract_mfcc_features(audio_data, sample_rate)
                mfcc_mean = np.mean(mfcc_features, axis=1)
                
                embedding = MediaEmbedding(
                    media_item_id=media_item.id,
                    embedding_type='mfcc',
                    model_version='librosa_default',
                    embedding_data=mfcc_mean.tobytes()
                )
                db.add(embedding)
                embeddings_count += 1
            
            # Extract Chroma features if configured
            if 'Chroma' in config.get('audio_features', ''):
                chroma_features = self.audio_processor.extract_chroma_features(audio_data, sample_rate)
                chroma_mean = np.mean(chroma_features, axis=1)
                
                embedding = MediaEmbedding(
                    media_item_id=media_item.id,
                    embedding_type='chroma',
                    model_version='librosa_default',
                    embedding_data=chroma_mean.tobytes()
                )
                db.add(embedding)
                embeddings_count += 1
            
            db.commit()
            
        except Exception as e:
            logger.error(f"Error extracting audio embeddings: {str(e)}")
        
        return embeddings_count
    
    async def extract_video_embeddings(
        self,
        media_item: MediaItem,
        config: Dict[str, Any],
        db: Session
    ) -> int:
        """Extract video embeddings (using keyframes)"""
        
        embeddings_count = 0
        
        try:
            # Extract keyframes and process as images
            from ...src.processors.video_processor import VideoProcessor
            video_processor = VideoProcessor()
            
            keyframes = video_processor.extract_keyframes(media_item.file_path, max_frames=5)
            
            if keyframes:
                # Process first keyframe as representative image
                from PIL import Image
                keyframe_image = Image.fromarray(keyframes[0])
                
                # Extract CLIP features for the keyframe
                clip_features = self.image_processor.extract_clip_features(keyframe_image)
                
                embedding = MediaEmbedding(
                    media_item_id=media_item.id,
                    embedding_type='video_clip',
                    model_version='keyframe_ViT-B/32',
                    embedding_data=clip_features.tobytes()
                )
                
                db.add(embedding)
                embeddings_count += 1
                db.commit()
            
        except Exception as e:
            logger.error(f"Error extracting video embeddings: {str(e)}")
        
        return embeddings_count
    
    def get_training_sessions(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100
    ) -> List[TrainingSession]:
        """Get training sessions"""
        
        return db.query(TrainingSession)\
                 .order_by(TrainingSession.start_time.desc())\
                 .offset(skip)\
                 .limit(limit)\
                 .all()
    
    def get_training_session(
        self,
        db: Session,
        session_id: int
    ) -> Optional[TrainingSession]:
        """Get a specific training session"""
        
        return db.query(TrainingSession)\
                 .filter(TrainingSession.id == session_id)\
                 .first()
    
    def delete_training_session(
        self,
        db: Session,
        session_id: int
    ) -> bool:
        """Delete a training session"""
        
        session = self.get_training_session(db, session_id)
        if session:
            db.delete(session)
            db.commit()
            return True
        return False
    
    def get_training_statistics(
        self,
        db: Session
    ) -> Dict[str, Any]:
        """Get training statistics"""
        
        total_sessions = db.query(TrainingSession).count()
        
        completed_sessions = db.query(TrainingSession)\
                              .filter(TrainingSession.status == 'completed')\
                              .count()
        
        total_files_processed = db.query(TrainingSession)\
                                 .with_entities(db.func.sum(TrainingSession.processed_files))\
                                 .scalar() or 0
        
        total_embeddings = db.query(MediaEmbedding).count()
        
        return {
            "total_sessions": total_sessions,
            "completed_sessions": completed_sessions,
            "success_rate": completed_sessions / total_sessions if total_sessions > 0 else 0,
            "total_files_processed": total_files_processed,
            "total_embeddings": total_embeddings
        }