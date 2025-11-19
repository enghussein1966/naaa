"""
Simple database models for testing
"""

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, LargeBinary, Boolean
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional
import json

class Base(DeclarativeBase):
    pass

class MediaItem(Base):
    """Stores metadata for uploaded media files"""
    __tablename__ = "media_items"
    
    id = Column(Integer, primary_key=True, index=True)
    file_path = Column(String, unique=True, index=True, nullable=False)
    file_name = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # 'image', 'video', 'audio', 'text'
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String, nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Metadata specific to file type
    metadata_json = Column(Text)  # JSON string for additional metadata

class MediaEmbedding(Base):
    """Stores precomputed embeddings for media items"""
    __tablename__ = "media_embeddings"
    
    id = Column(Integer, primary_key=True, index=True)
    media_item_id = Column(Integer, ForeignKey("media_items.id"), nullable=False)
    embedding_type = Column(String, nullable=False)  # 'clip', 'efficientnet', 'phash', 'mfcc'
    model_version = Column(String, nullable=False)
    embedding_data = Column(LargeBinary, nullable=False)  # Serialized numpy array
    created_at = Column(DateTime, default=func.now())

class Comparison(Base):
    """Stores comparison results between media items"""
    __tablename__ = "comparisons"
    
    id = Column(Integer, primary_key=True, index=True)
    source_media_id = Column(Integer, ForeignKey("media_items.id"), nullable=False)
    target_media_id = Column(Integer, ForeignKey("media_items.id"), nullable=False)
    comparison_type = Column(String, nullable=False)  # 'image', 'video', 'audio', 'text'
    algorithm_used = Column(String, nullable=False)
    similarity_score = Column(Float, nullable=False)
    comparison_data = Column(Text)  # JSON string for detailed results
    created_at = Column(DateTime, default=func.now())

class ProcessingJob(Base):
    """Tracks long-running processing jobs"""
    __tablename__ = "processing_jobs"
    
    id = Column(String, primary_key=True, index=True)  # Use string ID for job tracking
    job_type = Column(String, nullable=False)  # 'embedding_extraction', 'comparison'
    status = Column(String, nullable=False, default='pending')  # 'pending', 'running', 'completed', 'failed'
    progress = Column(Float, default=0.0)  # 0.0 to 1.0
    media_item_id = Column(Integer, ForeignKey("media_items.id"), nullable=True)
    job_data = Column(Text)  # JSON string for job-specific data
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

class TrainingSession(Base):
    """Stores training session information"""
    __tablename__ = "training_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_name = Column(String, nullable=False)
    start_time = Column(DateTime, default=func.now())
    end_time = Column(DateTime, nullable=True)
    status = Column(String, nullable=False, default='running')  # 'running', 'completed', 'failed'
    total_files = Column(Integer, default=0)
    processed_files = Column(Integer, default=0)
    failed_files = Column(Integer, default=0)
    configuration = Column(Text)  # JSON string for training configuration
    error_message = Column(Text, nullable=True)

class TrainingSessionItem(Base):
    """Links media items to training sessions"""
    __tablename__ = "training_session_items"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("training_sessions.id"), nullable=False)
    media_item_id = Column(Integer, ForeignKey("media_items.id"), nullable=False)
    processing_status = Column(String, nullable=False, default='pending')
    processing_start_time = Column(DateTime, nullable=True)
    processing_end_time = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    embeddings_generated = Column(Integer, default=0)