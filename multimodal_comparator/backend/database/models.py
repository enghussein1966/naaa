"""
Database models for the Multimodal Comparator application.
Following FastAPI best practices with SQLAlchemy 2.0 style.
"""
import uuid
import enum
import datetime
from typing import List, Optional
from sqlalchemy import (
    String, Integer, Text, DateTime, Boolean, Float, JSON, 
    ForeignKey, Index, Enum, LargeBinary, UniqueConstraint
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from backend.core.database.base import Base


class UserRole(str, enum.Enum):
    """User roles in the system."""
    ADMIN = "admin"
    MODERATOR = "moderator" 
    USER = "user"
    VIEWER = "viewer"


class FileType(str, enum.Enum):
    """Supported file types."""
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    TEXT = "text"


class ProcessingStatus(str, enum.Enum):
    """File processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class TrainingStatus(str, enum.Enum):
    """Training job status."""
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class User(Base):
    """User model for authentication and authorization."""
    __tablename__ = "users"
    
    id: Mapped[str] = mapped_column(
        String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    first_name: Mapped[Optional[str]] = mapped_column(String(100))
    last_name: Mapped[Optional[str]] = mapped_column(String(100))
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500))
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole), 
        default=UserRole.USER,
        index=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    last_login: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default=datetime.datetime.utcnow
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default=datetime.datetime.utcnow,
        onupdate=datetime.datetime.utcnow
    )
    
    # Relationships
    files: Mapped[List["File"]] = relationship(
        "File", 
        back_populates="owner",
        cascade="all, delete-orphan"
    )
    comparisons: Mapped[List["Comparison"]] = relationship(
        "Comparison", 
        back_populates="created_by",
        cascade="all, delete-orphan"
    )
    training_jobs: Mapped[List["TrainingJob"]] = relationship(
        "TrainingJob", 
        back_populates="created_by",
        cascade="all, delete-orphan"
    )
    models: Mapped[List["Model"]] = relationship(
        "Model", 
        back_populates="created_by",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, email={self.email})>"


class File(Base):
    """File model for uploaded media files."""
    __tablename__ = "files"
    
    id: Mapped[str] = mapped_column(
        String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    owner_id: Mapped[str] = mapped_column(
        String(36), 
        ForeignKey("users.id"),
        index=True
    )
    filename: Mapped[str] = mapped_column(String(255))
    original_filename: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(500), index=True)
    file_size: Mapped[int] = mapped_column(Integer)
    file_type: Mapped[FileType] = mapped_column(
        Enum(FileType),
        index=True
    )
    mime_type: Mapped[str] = mapped_column(String(100))
    sha256_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    processing_status: Mapped[ProcessingStatus] = mapped_column(
        Enum(ProcessingStatus),
        default=ProcessingStatus.PENDING,
        index=True
    )
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String(500))
    download_url: Mapped[Optional[str]] = mapped_column(String(500))
    processing_error: Mapped[Optional[str]] = mapped_column(Text)
    processed_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default=datetime.datetime.utcnow
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default=datetime.datetime.utcnow,
        onupdate=datetime.datetime.utcnow
    )
    
    # Relationships
    owner: Mapped["User"] = relationship("User", back_populates="files")
    file_comparisons: Mapped[List["FileComparison"]] = relationship(
        "FileComparison",
        back_populates="file",
        cascade="all, delete-orphan"
    )
    
    # Indexes for performance
    __table_args__ = (
        Index("ix_files_owner_type", "owner_id", "file_type"),
        Index("ix_files_status_created", "processing_status", "created_at"),
    )
    
    def __repr__(self):
        return f"<File(id={self.id}, filename={self.filename}, type={self.file_type})>"


class Comparison(Base):
    """Comparison model for file comparison jobs."""
    __tablename__ = "comparisons"
    
    id: Mapped[str] = mapped_column(
        String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    created_by_id: Mapped[str] = mapped_column(
        String(36), 
        ForeignKey("users.id"),
        index=True
    )
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(Text)
    comparison_type: Mapped[str] = mapped_column(String(50))  # "similarity", "difference", etc.
    algorithm: Mapped[str] = mapped_column(String(50))  # "cosine", "euclidean", etc.
    status: Mapped[ProcessingStatus] = mapped_column(
        Enum(ProcessingStatus),
        default=ProcessingStatus.PENDING,
        index=True
    )
    progress: Mapped[float] = mapped_column(Float, default=0.0)
    results: Mapped[Optional[dict]] = mapped_column(JSON)
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    started_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    completed_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default=datetime.datetime.utcnow
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default=datetime.datetime.utcnow,
        onupdate=datetime.datetime.utcnow
    )
    
    # Relationships
    created_by: Mapped["User"] = relationship("User", back_populates="comparisons")
    file_comparisons: Mapped[List["FileComparison"]] = relationship(
        "FileComparison",
        back_populates="comparison",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<Comparison(id={self.id}, name={self.name}, status={self.status})>"


class FileComparison(Base):
    """Association table for files in comparisons."""
    __tablename__ = "file_comparisons"
    
    id: Mapped[str] = mapped_column(
        String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    comparison_id: Mapped[str] = mapped_column(
        String(36), 
        ForeignKey("comparisons.id"),
        index=True
    )
    file_id: Mapped[str] = mapped_column(
        String(36), 
        ForeignKey("files.id"),
        index=True
    )
    file_order: Mapped[int] = mapped_column(Integer)  # Order in comparison
    similarity_score: Mapped[Optional[float]] = mapped_column(Float)
    comparison_metadata: Mapped[Optional[dict]] = mapped_column(JSON)
    
    # Relationships
    comparison: Mapped["Comparison"] = relationship(
        "Comparison", 
        back_populates="file_comparisons"
    )
    file: Mapped["File"] = relationship(
        "File", 
        back_populates="file_comparisons"
    )
    
    # Ensure unique file per comparison
    __table_args__ = (
        UniqueConstraint("comparison_id", "file_id", name="uq_comparison_file"),
        Index("ix_file_comparisons_comparison", "comparison_id", "file_order"),
    )
    
    def __repr__(self):
        return f"<FileComparison(comparison_id={self.comparison_id}, file_id={self.file_id})>"


class TrainingJob(Base):
    """Training job model for ML model training."""
    __tablename__ = "training_jobs"
    
    id: Mapped[str] = mapped_column(
        String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    created_by_id: Mapped[str] = mapped_column(
        String(36), 
        ForeignKey("users.id"),
        index=True
    )
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(Text)
    model_type: Mapped[str] = mapped_column(String(100))  # "image_classification", etc.
    dataset_path: Mapped[Optional[str]] = mapped_column(String(500))
    config: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[TrainingStatus] = mapped_column(
        Enum(TrainingStatus),
        default=TrainingStatus.QUEUED,
        index=True
    )
    progress: Mapped[float] = mapped_column(Float, default=0.0)
    current_epoch: Mapped[Optional[int]] = mapped_column(Integer)
    total_epochs: Mapped[Optional[int]] = mapped_column(Integer)
    metrics: Mapped[Optional[dict]] = mapped_column(JSON)
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    started_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    completed_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default=datetime.datetime.utcnow
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default=datetime.datetime.utcnow,
        onupdate=datetime.datetime.utcnow
    )
    
    # Relationships
    created_by: Mapped["User"] = relationship("User", back_populates="training_jobs")
    models: Mapped[List["Model"]] = relationship(
        "Model",
        back_populates="training_job",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<TrainingJob(id={self.id}, name={self.name}, status={self.status})>"


class Model(Base):
    """Model definition for trained ML models."""
    __tablename__ = "models"
    
    id: Mapped[str] = mapped_column(
        String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    created_by_id: Mapped[str] = mapped_column(
        String(36), 
        ForeignKey("users.id"),
        index=True
    )
    training_job_id: Mapped[Optional[str]] = mapped_column(
        String(36), 
        ForeignKey("training_jobs.id"),
        index=True
    )
    name: Mapped[str] = mapped_column(String(255))
    version: Mapped[str] = mapped_column(String(50))
    description: Mapped[Optional[str]] = mapped_column(Text)
    model_type: Mapped[str] = mapped_column(String(100))
    model_path: Mapped[str] = mapped_column(String(500))
    config: Mapped[dict] = mapped_column(JSON, default=dict)
    metrics: Mapped[Optional[dict]] = mapped_column(JSON)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)
    is_deployed: Mapped[bool] = mapped_column(Boolean, default=False)
    deployed_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default=datetime.datetime.utcnow
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default=datetime.datetime.utcnow,
        onupdate=datetime.datetime.utcnow
    )
    
    # Relationships
    created_by: Mapped["User"] = relationship("User", back_populates="models")
    training_job: Mapped[Optional["TrainingJob"]] = relationship(
        "TrainingJob", 
        back_populates="models"
    )
    
    # Unique model name and version per user
    __table_args__ = (
        UniqueConstraint("created_by_id", "name", "version", name="uq_user_model_version"),
        Index("ix_models_type_active", "model_type", "is_active"),
    )
    
    def __repr__(self):
        return f"<Model(id={self.id}, name={self.name}, version={self.version})>"


class AuditLog(Base):
    """Audit log for tracking user actions."""
    __tablename__ = "audit_logs"
    
    id: Mapped[str] = mapped_column(
        String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[Optional[str]] = mapped_column(
        String(36), 
        ForeignKey("users.id"),
        index=True
    )
    action: Mapped[str] = mapped_column(String(100), index=True)
    resource_type: Mapped[str] = mapped_column(String(50), index=True)
    resource_id: Mapped[Optional[str]] = mapped_column(String(36))
    details: Mapped[Optional[dict]] = mapped_column(JSON)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45))
    user_agent: Mapped[Optional[str]] = mapped_column(String(500))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, 
        default=datetime.datetime.utcnow,
        index=True
    )
    
    # Indexes for performance
    __table_args__ = (
        Index("ix_audit_logs_user_action", "user_id", "action"),
        Index("ix_audit_logs_resource", "resource_type", "resource_id"),
        Index("ix_audit_logs_created", "created_at"),
    )
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, action={self.action}, user_id={self.user_id})>"


# Database utility functions
def create_all_tables(engine):
    """Create all database tables."""
    Base.metadata.create_all(engine)


def get_table_names():
    """Get all table names."""
    return [table.name for table in Base.metadata.tables.values()]


def get_model_by_tablename(tablename: str):
    """Get model class by table name."""
    for model in Base.registry._class_registry.values():
        if hasattr(model, '__tablename__') and model.__tablename__ == tablename:
            return model
    return None