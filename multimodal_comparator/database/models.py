"""
Database models for the Admin Training Dashboard & User Portal system.
Defines the complete schema for users, roles, plans, datasets, files, training jobs,
model artifacts, and audit logging.
"""

from datetime import datetime
from typing import Optional, Dict, List, Any
from enum import Enum
from sqlalchemy import (
    Column, Integer, String, DateTime, JSON, Text, Boolean, 
    ForeignKey, Float, BigInteger, UniqueConstraint, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, Session
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

class UserRole(str, Enum):
    """User role enumeration"""
    ADMIN = "ADMIN"
    DOCTOR = "DOCTOR" 
    STUDENT = "STUDENT"
    USER = "USER"

class PlanType(str, Enum):
    """Subscription plan enumeration"""
    FREE = "FREE"
    BASIC = "BASIC"
    PRO = "PRO"
    ENTERPRISE = "ENTERPRISE"

class UserStatus(str, Enum):
    """User account status"""
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    SUSPENDED = "SUSPENDED"
    PENDING = "PENDING"

class JobStatus(str, Enum):
    """Training job status"""
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    PAUSED = "PAUSED"

class MediaType(str, Enum):
    """Supported media types"""
    IMAGES = "images"
    TEXT = "text"
    AUDIO = "audio"
    VIDEO = "video"

class TaxonomyGroup(str, Enum):
    """Taxonomy groups"""
    INTERNAL_ORGANS = "internal_organs"
    EXTERNAL_BODY = "external_body"

class User(Base):
    """User accounts and authentication"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default=UserRole.USER.value)
    plan = Column(String(20), nullable=False, default=PlanType.FREE.value)
    status = Column(String(20), nullable=False, default=UserStatus.ACTIVE.value)
    
    # Profile information
    first_name = Column(String(100))
    last_name = Column(String(100))
    organization = Column(String(255))
    phone = Column(String(20))
    
    # Security
    mfa_enabled = Column(Boolean, default=False)
    mfa_secret = Column(String(100))
    last_login = Column(DateTime(timezone=True))
    login_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    datasets = relationship("Dataset", back_populates="owner", cascade="all, delete-orphan")
    uploaded_files = relationship("File", back_populates="uploader")
    training_jobs = relationship("TrainingJob", back_populates="user")
    audit_entries = relationship("AuditLog", back_populates="actor")
    
    __table_args__ = (
        Index('idx_user_role_plan', 'role', 'plan'),
        Index('idx_user_status', 'status'),
    )

class Role(Base):
    """Role definitions and permissions"""
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    display_name = Column(String(100), nullable=False)
    description = Column(Text)
    permissions = Column(JSON)  # List of permission strings
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Plan(Base):
    """Subscription plans and feature definitions"""
    __tablename__ = "plans"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    display_name = Column(String(100), nullable=False)
    description = Column(Text)
    features_json = Column(JSON, nullable=False)  # Feature limits and permissions
    price_monthly = Column(Float)
    price_yearly = Column(Float)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Dataset(Base):
    """Dataset definitions and metadata"""
    __tablename__ = "datasets"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text)
    media_type = Column(String(20), nullable=False)
    taxonomy_version = Column(Integer, default=1)
    
    # Statistics
    total_files = Column(Integer, default=0)
    total_size_bytes = Column(BigInteger, default=0)
    train_count = Column(Integer, default=0)
    val_count = Column(Integer, default=0)
    test_count = Column(Integer, default=0)
    
    # Configuration
    split_config = Column(JSON)  # Split ratios and strategy
    augmentation_config = Column(JSON)
    class_distribution = Column(JSON)  # Label counts
    
    # Ownership and access
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    is_public = Column(Boolean, default=False)
    allowed_roles = Column(JSON)  # List of roles that can access
    
    # Status
    status = Column(String(20), default="ACTIVE")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    owner = relationship("User", back_populates="datasets")
    files = relationship("File", back_populates="dataset", cascade="all, delete-orphan")
    training_jobs = relationship("TrainingJob", back_populates="dataset")
    
    __table_args__ = (
        Index('idx_dataset_media_type', 'media_type'),
        Index('idx_dataset_owner', 'owner_id'),
        Index('idx_dataset_status', 'status'),
    )

class File(Base):
    """Individual file records with metadata"""
    __tablename__ = "files"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    dataset_id = Column(String, ForeignKey("datasets.id"), nullable=False)
    
    # File information
    filename = Column(String(500), nullable=False)
    original_filename = Column(String(500), nullable=False)
    path = Column(String(1000), nullable=False)  # Relative to training_data/
    media_type = Column(String(20), nullable=False)
    mime_type = Column(String(100))
    
    # Taxonomy classification
    group = Column(String(50), nullable=False)  # internal_organs, external_body
    label = Column(String(100), nullable=False)  # heart, lungs, skin, etc.
    split = Column(String(10), nullable=False)   # train, val, test
    
    # File metadata
    size_bytes = Column(BigInteger, nullable=False)
    checksum = Column(String(64), nullable=False)  # SHA-256
    width = Column(Integer)   # For images/videos
    height = Column(Integer)  # For images/videos
    duration = Column(Float)  # For audio/video in seconds
    
    # Processing metadata
    preprocessing_applied = Column(JSON)  # List of applied transformations
    quality_score = Column(Float)  # Automatic quality assessment
    validation_errors = Column(JSON)  # Any validation issues
    
    # Upload information
    uploader_id = Column(String, ForeignKey("users.id"), nullable=False)
    upload_session_id = Column(String)  # For chunked uploads
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed_at = Column(DateTime(timezone=True))
    
    # Relationships
    dataset = relationship("Dataset", back_populates="files")
    uploader = relationship("User", back_populates="uploaded_files")
    
    __table_args__ = (
        Index('idx_file_dataset', 'dataset_id'),
        Index('idx_file_media_type', 'media_type'),
        Index('idx_file_taxonomy', 'group', 'label'),
        Index('idx_file_split', 'split'),
        Index('idx_file_checksum', 'checksum'),
        UniqueConstraint('dataset_id', 'checksum', name='uq_dataset_checksum'),
    )

class TrainingJob(Base):
    """Training job specifications and tracking"""
    __tablename__ = "training_jobs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    dataset_id = Column(String, ForeignKey("datasets.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    # Job specification
    name = Column(String(255))
    spec_json = Column(JSON, nullable=False)  # Complete training spec
    model_type = Column(String(100), nullable=False)
    run_id = Column(String(100), nullable=False)  # Unique run identifier
    
    # Execution details
    status = Column(String(20), nullable=False, default=JobStatus.PENDING.value)
    priority = Column(Integer, default=0)
    worker_id = Column(String(100))  # Celery worker handling the job
    
    # Progress tracking
    current_epoch = Column(Integer, default=0)
    total_epochs = Column(Integer)
    progress_percentage = Column(Float, default=0.0)
    
    # Metrics and results
    metrics_json = Column(JSON)  # Training metrics over time
    best_metrics = Column(JSON)  # Best achieved metrics
    final_metrics = Column(JSON)  # Final validation metrics
    
    # Resource usage
    gpu_hours = Column(Float, default=0.0)
    cpu_hours = Column(Float, default=0.0)
    memory_peak_gb = Column(Float)
    
    # Paths and artifacts
    logs_path = Column(String(1000))
    model_path = Column(String(1000))
    config_path = Column(String(1000))
    
    # Error handling
    error_message = Column(Text)
    error_traceback = Column(Text)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=1)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True))
    finished_at = Column(DateTime(timezone=True))
    cancelled_at = Column(DateTime(timezone=True))
    
    # Relationships
    dataset = relationship("Dataset", back_populates="training_jobs")
    user = relationship("User", back_populates="training_jobs")
    model_artifacts = relationship("ModelArtifact", back_populates="job", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_job_status', 'status'),
        Index('idx_job_dataset', 'dataset_id'),
        Index('idx_job_user', 'user_id'),
        Index('idx_job_created', 'created_at'),
    )

class ModelArtifact(Base):
    """Trained model artifacts and metadata"""
    __tablename__ = "model_artifacts"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(String, ForeignKey("training_jobs.id"), nullable=False)
    
    # Artifact information
    name = Column(String(255), nullable=False)
    description = Column(Text)
    path = Column(String(1000), nullable=False)  # Relative to models/trained/
    artifact_type = Column(String(50), nullable=False)  # model, checkpoint, config, etc.
    
    # Model metadata
    model_architecture = Column(String(100))
    framework = Column(String(50))  # pytorch, tensorflow, etc.
    framework_version = Column(String(20))
    
    # Performance metrics
    metrics_json = Column(JSON)
    validation_accuracy = Column(Float)
    validation_loss = Column(Float)
    test_accuracy = Column(Float)
    test_loss = Column(Float)
    
    # File information
    size_bytes = Column(BigInteger)
    checksum = Column(String(64))
    
    # Versioning
    version = Column(String(20), default="1.0.0")
    is_best = Column(Boolean, default=False)
    is_latest = Column(Boolean, default=False)
    
    # Deployment
    is_deployed = Column(Boolean, default=False)
    deployment_url = Column(String(500))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    job = relationship("TrainingJob", back_populates="model_artifacts")
    
    __table_args__ = (
        Index('idx_artifact_job', 'job_id'),
        Index('idx_artifact_type', 'artifact_type'),
        Index('idx_artifact_best', 'is_best'),
    )

class AuditLog(Base):
    """Comprehensive audit logging for all system actions"""
    __tablename__ = "audit"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Actor information
    actor_id = Column(String, ForeignKey("users.id"))
    actor_role = Column(String(20))
    actor_ip = Column(String(45))  # IPv4 or IPv6
    user_agent = Column(String(500))
    
    # Action details
    action = Column(String(100), nullable=False)  # CREATE, UPDATE, DELETE, etc.
    entity = Column(String(100), nullable=False)  # User, Dataset, File, etc.
    entity_id = Column(String, nullable=False)
    
    # Request context
    endpoint = Column(String(200))
    method = Column(String(10))  # GET, POST, PUT, DELETE
    payload_json = Column(JSON)  # Request payload (sanitized)
    response_code = Column(Integer)
    
    # Changes tracking
    old_values = Column(JSON)  # Previous state
    new_values = Column(JSON)  # New state
    
    # Additional context
    session_id = Column(String(100))
    correlation_id = Column(String(100))  # For tracing related actions
    tags = Column(JSON)  # Additional categorization
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    actor = relationship("User", back_populates="audit_entries")
    
    __table_args__ = (
        Index('idx_audit_actor', 'actor_id'),
        Index('idx_audit_action', 'action'),
        Index('idx_audit_entity', 'entity', 'entity_id'),
        Index('idx_audit_created', 'created_at'),
    )

class SystemConfig(Base):
    """System-wide configuration settings"""
    __tablename__ = "system_config"
    
    id = Column(Integer, primary_key=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(JSON, nullable=False)
    description = Column(Text)
    is_public = Column(Boolean, default=False)  # Can be read by non-admin users
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

# Database utility functions
def create_all_tables(engine):
    """Create all database tables"""
    Base.metadata.create_all(engine)

def get_table_names():
    """Get all table names"""
    return [table.name for table in Base.metadata.tables.values()]

def get_model_by_tablename(tablename: str):
    """Get model class by table name"""
    for model in Base.registry._class_registry.values():
        if hasattr(model, '__tablename__') and model.__tablename__ == tablename:
            return model
    return None
