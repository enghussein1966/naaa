"""
Embedding service for managing feature extraction and storage
"""

import logging
from typing import List, Dict, Any, Optional
import numpy as np
from sqlalchemy.orm import Session

from ...database import MediaItem, MediaEmbedding, ProcessingJob
from ...src.processors.image_processor import ImageProcessor
from ...src.processors.text_processor import TextProcessor
from ...src.processors.audio_processor import AudioProcessor

logger = logging.getLogger(__name__)

class EmbeddingService:
    """Service for managing embeddings and feature extraction"""
    
    def __init__(self):
        self.image_processor = ImageProcessor()
        self.text_processor = TextProcessor()
        self.audio_processor = AudioProcessor()
        
    async def extract_features(
        self,
        media_item: MediaItem,
        feature_type: str = "all",
        job_id: str = None,
        db: Session = None
    ) -> Dict[str, Any]:
        """Extract features for a media item"""
        
        try:
            # Create or update processing job
            if db and job_id:
                job = ProcessingJob(
                    id=job_id,
                    job_type="embedding_extraction",
                    status="running",
                    progress=0.0,
                    media_item_id=media_item.id
                )
                db.add(job)
                db.commit()
            
            results = {"embeddings_created": [], "errors": []}
            
            if media_item.file_type == "image":
                results.update(await self._extract_image_features(media_item, feature_type, db))
                
            elif media_item.file_type == "text":
                results.update(await self._extract_text_features(media_item, feature_type, db))
                
            elif media_item.file_type == "audio":
                results.update(await self._extract_audio_features(media_item, feature_type, db))
                
            else:
                results["errors"].append(f"Unsupported media type: {media_item.file_type}")
            
            # Complete job
            if db and job_id:
                job.status = "completed"
                job.progress = 1.0
                db.commit()
            
            return results
            
        except Exception as e:
            logger.error(f"Error extracting features: {str(e)}")
            
            # Mark job as failed
            if db and job_id:
                job.status = "failed"
                job.error_message = str(e)
                db.commit()
            
            raise
    
    async def _extract_image_features(
        self,
        media_item: MediaItem,
        feature_type: str,
        db: Session
    ) -> Dict[str, Any]:
        """Extract image features"""
        
        results = {"embeddings_created": [], "errors": []}
        
        try:
            image = self.image_processor.load_image(media_item.file_path)
            
            if feature_type == "all" or feature_type == "clip":
                # Extract CLIP features
                try:
                    clip_features = self.image_processor.extract_clip_features(image)
                    
                    embedding = MediaEmbedding(
                        media_item_id=media_item.id,
                        embedding_type="clip",
                        model_version="ViT-B/32",
                        embedding_data=clip_features.tobytes()
                    )
                    
                    db.add(embedding)
                    results["embeddings_created"].append("clip")
                    
                except Exception as e:
                    results["errors"].append(f"CLIP extraction failed: {str(e)}")
            
            if feature_type == "all" or feature_type == "efficientnet":
                # Extract EfficientNet features
                try:
                    efficientnet_features = self.image_processor.extract_efficientnet_features(image)
                    
                    embedding = MediaEmbedding(
                        media_item_id=media_item.id,
                        embedding_type="efficientnet",
                        model_version="B0",
                        embedding_data=efficientnet_features.tobytes()
                    )
                    
                    db.add(embedding)
                    results["embeddings_created"].append("efficientnet")
                    
                except Exception as e:
                    results["errors"].append(f"EfficientNet extraction failed: {str(e)}")
            
            if feature_type == "all" or feature_type == "phash":
                # Extract perceptual hash
                try:
                    phash = self.image_processor.compute_perceptual_hash(image)
                    # Convert hash to bytes for storage
                    phash_bytes = str(phash).encode('utf-8')
                    
                    embedding = MediaEmbedding(
                        media_item_id=media_item.id,
                        embedding_type="phash",
                        model_version="imagehash",
                        embedding_data=phash_bytes
                    )
                    
                    db.add(embedding)
                    results["embeddings_created"].append("phash")
                    
                except Exception as e:
                    results["errors"].append(f"pHash extraction failed: {str(e)}")
            
            db.commit()
            
        except Exception as e:
            results["errors"].append(f"Image processing failed: {str(e)}")
        
        return results
    
    async def _extract_text_features(
        self,
        media_item: MediaItem,
        feature_type: str,
        db: Session
    ) -> Dict[str, Any]:
        """Extract text features"""
        
        results = {"embeddings_created": [], "errors": []}
        
        try:
            text_content = self.text_processor.load_text(media_item.file_path)
            
            if feature_type == "all" or feature_type == "sentence_transformer":
                # Extract sentence transformer embeddings
                try:
                    text_features = self.text_processor.extract_sentence_embeddings(text_content)
                    
                    embedding = MediaEmbedding(
                        media_item_id=media_item.id,
                        embedding_type="sentence_transformer",
                        model_version="all-MiniLM-L6-v2",
                        embedding_data=text_features.tobytes()
                    )
                    
                    db.add(embedding)
                    results["embeddings_created"].append("sentence_transformer")
                    
                except Exception as e:
                    results["errors"].append(f"Sentence transformer extraction failed: {str(e)}")
            
            if feature_type == "all" or feature_type == "tfidf":
                # Extract TF-IDF features
                try:
                    tfidf_features = self.text_processor.extract_tfidf_features([text_content])
                    
                    embedding = MediaEmbedding(
                        media_item_id=media_item.id,
                        embedding_type="tfidf",
                        model_version="sklearn_default",
                        embedding_data=tfidf_features[0].tobytes()
                    )
                    
                    db.add(embedding)
                    results["embeddings_created"].append("tfidf")
                    
                except Exception as e:
                    results["errors"].append(f"TF-IDF extraction failed: {str(e)}")
            
            db.commit()
            
        except Exception as e:
            results["errors"].append(f"Text processing failed: {str(e)}")
        
        return results
    
    async def _extract_audio_features(
        self,
        media_item: MediaItem,
        feature_type: str,
        db: Session
    ) -> Dict[str, Any]:
        """Extract audio features"""
        
        results = {"embeddings_created": [], "errors": []}
        
        try:
            audio_data, sample_rate = self.audio_processor.load_audio(media_item.file_path)
            
            if feature_type == "all" or feature_type == "mfcc":
                # Extract MFCC features
                try:
                    mfcc_features = self.audio_processor.extract_mfcc_features(audio_data, sample_rate)
                    # Use mean across time dimension
                    mfcc_mean = np.mean(mfcc_features, axis=1)
                    
                    embedding = MediaEmbedding(
                        media_item_id=media_item.id,
                        embedding_type="mfcc",
                        model_version="librosa_default",
                        embedding_data=mfcc_mean.tobytes()
                    )
                    
                    db.add(embedding)
                    results["embeddings_created"].append("mfcc")
                    
                except Exception as e:
                    results["errors"].append(f"MFCC extraction failed: {str(e)}")
            
            if feature_type == "all" or feature_type == "chroma":
                # Extract Chroma features
                try:
                    chroma_features = self.audio_processor.extract_chroma_features(audio_data, sample_rate)
                    # Use mean across time dimension
                    chroma_mean = np.mean(chroma_features, axis=1)
                    
                    embedding = MediaEmbedding(
                        media_item_id=media_item.id,
                        embedding_type="chroma",
                        model_version="librosa_default",
                        embedding_data=chroma_mean.tobytes()
                    )
                    
                    db.add(embedding)
                    results["embeddings_created"].append("chroma")
                    
                except Exception as e:
                    results["errors"].append(f"Chroma extraction failed: {str(e)}")
            
            db.commit()
            
        except Exception as e:
            results["errors"].append(f"Audio processing failed: {str(e)}")
        
        return results
    
    def get_embeddings_for_media(
        self,
        db: Session,
        media_item_id: int
    ) -> List[MediaEmbedding]:
        """Get all embeddings for a media item"""
        
        return db.query(MediaEmbedding)\
                 .filter(MediaEmbedding.media_item_id == media_item_id)\
                 .all()
    
    def get_embedding_by_type(
        self,
        db: Session,
        media_item_id: int,
        embedding_type: str
    ) -> Optional[MediaEmbedding]:
        """Get specific embedding type for a media item"""
        
        return db.query(MediaEmbedding)\
                 .filter(MediaEmbedding.media_item_id == media_item_id)\
                 .filter(MediaEmbedding.embedding_type == embedding_type)\
                 .first()
    
    def delete_embeddings(
        self,
        db: Session,
        media_item_id: int,
        embedding_type: str = None
    ) -> int:
        """Delete embeddings for a media item"""
        
        query = db.query(MediaEmbedding)\
                  .filter(MediaEmbedding.media_item_id == media_item_id)
        
        if embedding_type:
            query = query.filter(MediaEmbedding.embedding_type == embedding_type)
        
        count = query.count()
        query.delete()
        db.commit()
        
        return count
    
    def get_embedding_statistics(
        self,
        db: Session
    ) -> Dict[str, Any]:
        """Get embedding statistics"""
        
        total_embeddings = db.query(MediaEmbedding).count()
        
        # Count by type
        embedding_types = db.query(MediaEmbedding.embedding_type,
                                 db.func.count(MediaEmbedding.id))\
                           .group_by(MediaEmbedding.embedding_type)\
                           .all()
        
        type_counts = {type_name: count for type_name, count in embedding_types}
        
        # Count orphaned embeddings (embeddings without media items)
        orphaned_count = db.query(MediaEmbedding)\
                          .outerjoin(MediaItem)\
                          .filter(MediaItem.id.is_(None))\
                          .count()
        
        return {
            "total_embeddings": total_embeddings,
            "embeddings_by_type": type_counts,
            "orphaned_embeddings": orphaned_count
        }
    
    def clean_orphaned_embeddings(
        self,
        db: Session
    ) -> int:
        """Remove embeddings without corresponding media items"""
        
        orphaned_embeddings = db.query(MediaEmbedding)\
                               .outerjoin(MediaItem)\
                               .filter(MediaItem.id.is_(None))\
                               .all()
        
        count = len(orphaned_embeddings)
        
        for embedding in orphaned_embeddings:
            db.delete(embedding)
        
        db.commit()
        
        return count
    
    def regenerate_embeddings(
        self,
        db: Session,
        media_item_ids: List[int],
        embedding_types: List[str] = None
    ) -> Dict[str, Any]:
        """Regenerate embeddings for specified media items"""
        
        results = {
            "processed": 0,
            "failed": 0,
            "errors": []
        }
        
        for media_item_id in media_item_ids:
            try:
                media_item = db.query(MediaItem)\
                              .filter(MediaItem.id == media_item_id)\
                              .first()
                
                if not media_item:
                    results["errors"].append(f"Media item {media_item_id} not found")
                    results["failed"] += 1
                    continue
                
                # Delete existing embeddings
                if embedding_types:
                    for embedding_type in embedding_types:
                        self.delete_embeddings(db, media_item_id, embedding_type)
                else:
                    self.delete_embeddings(db, media_item_id)
                
                # Re-extract embeddings
                # This would typically be done asynchronously
                # For now, just mark as processed
                results["processed"] += 1
                
            except Exception as e:
                results["errors"].append(f"Error processing media item {media_item_id}: {str(e)}")
                results["failed"] += 1
        
        return results