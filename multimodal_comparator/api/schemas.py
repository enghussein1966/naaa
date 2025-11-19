"""
Pydantic models for API request/response schemas.
Defines data validation and serialization models for the Admin Training Dashboard.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field, validator
from enum import Enum

# Enums for validation
class MediaTypeEnum(str, Enum):
    images = "images"
    text = "text"
    audio = "audio"
    video = "video"

class TaxonomyGroupEnum(str, Enum):
    internal_organs = "internal_organs"
    external_body = "external_body"

class DataSplitEnum(str, Enum):
    train = "train"
    val = "val"
    test = "test"

class ModelTypeEnum(str, Enum):
    resnet50 = "resnet50"
    efficientnet_b0 = "efficientnet_b0"
    vit_base = "vit_base"
    bert_base = "bert_base"
    wav2vec2 = "wav2vec2"
    videomae = "videomae"

class JobStatusEnum(str, Enum):
    pending = "PENDING"
    running = "RUNNING"
    completed = "COMPLETED"
    failed = "FAILED"
    cancelled = "CANCELLED"

class UserRoleEnum(str, Enum):
    admin = "ADMIN"
    doctor = "DOCTOR"
    student = "STUDENT"
    user = "USER"

class PlanTypeEnum(str, Enum):
    free = "FREE"
    basic = "BASIC"
    pro = "PRO"
    enterprise = "ENTERPRISE"

# Base models
class BaseResponse(BaseModel):
    """Base response model"""
    success: bool = True
    message: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ErrorResponse(BaseResponse):
    """Error response model"""
    success: bool = False
    error_code: Optional[str] = None
    details: Optional[Dict[str, Any]] = None

# User models
class UserBase(BaseModel):
    email: str = Field(..., description="User email address")
    username: str = Field(..., description="Username")
    role: UserRoleEnum = Field(default=UserRoleEnum.user, description="User role")
    plan: PlanTypeEnum = Field(default=PlanTypeEnum.free, description="Subscription plan")
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    organization: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, description="User password")

class UserUpdate(BaseModel):
    email: Optional[str] = None
    username: Optional[str] = None
    role: Optional[UserRoleEnum] = None
    plan: Optional[PlanTypeEnum] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    organization: Optional[str] = None

class UserResponse(UserBase):
    id: str
    status: str
    created_at: datetime
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class UserStats(BaseModel):
    total_datasets: int
    total_files: int
    total_training_jobs: int
    storage_used_gb: float
    plan_limits: Dict[str, Any]

# Authentication models
class LoginRequest(BaseModel):
    email: str = Field(..., description="User email")
    password: str = Field(..., description="User password")

class LoginResponse(BaseResponse):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse

class TokenRefreshRequest(BaseModel):
    refresh_token: str

# Dataset models
class DatasetBase(BaseModel):
    name: str = Field(..., description="Dataset name")
    description: Optional[str] = None
    media_type: MediaTypeEnum = Field(..., description="Media type")

class DatasetCreate(DatasetBase):
    pass

class DatasetUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class DatasetResponse(DatasetBase):
    id: str
    total_files: int = 0
    total_size_bytes: int = 0
    train_count: int = 0
    val_count: int = 0
    test_count: int = 0
    class_distribution: Optional[Dict[str, int]] = None
    owner_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class DatasetStats(BaseModel):
    total_files: int
    size_bytes: int
    class_distribution: Dict[str, Dict[str, int]]  # {split: {class: count}}
    file_types: Dict[str, int]  # {extension: count}
    quality_scores: Dict[str, float]  # {metric: score}

# File models
class FileMetadataResponse(BaseModel):
    id: str
    original_filename: str
    new_filename: str
    path: str
    media_type: MediaTypeEnum
    mime_type: Optional[str] = None
    group: TaxonomyGroupEnum
    label: str
    split: DataSplitEnum
    size_bytes: int
    checksum: str
    width: Optional[int] = None
    height: Optional[int] = None
    duration: Optional[float] = None
    quality_score: Optional[float] = None
    uploader_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class FileUploadRequest(BaseModel):
    dataset_id: str = Field(..., description="Target dataset ID")
    media_type: Optional[MediaTypeEnum] = None
    group: TaxonomyGroupEnum = Field(..., description="Taxonomy group")
    label: str = Field(..., description="Taxonomy label")
    split_policy: Optional[Dict[str, float]] = Field(
        default={"train": 0.8, "val": 0.1, "test": 0.1},
        description="Split ratios"
    )

class BatchRouteRequest(BaseModel):
    dataset_id: str
    media_type: MediaTypeEnum
    group: TaxonomyGroupEnum
    label: str
    split_policy: Dict[str, float] = Field(default={"train": 0.8, "val": 0.1, "test": 0.1})
    move: bool = Field(default=True, description="Move files instead of copy")

class RouteResponse(BaseResponse):
    routed_files: List[FileMetadataResponse]
    failed_files: List[Dict[str, str]]  # {filename: error_message}
    total_processed: int
    success_count: int
    failure_count: int

# Training models
class TrainingJobSpec(BaseModel):
    dataset_id: str = Field(..., description="Dataset to train on")
    media_type: MediaTypeEnum = Field(..., description="Media type")
    model_type: ModelTypeEnum = Field(..., description="Model architecture")
    epochs: int = Field(20, ge=1, le=1000, description="Number of training epochs")
    batch_size: int = Field(32, ge=1, le=256, description="Batch size")
    learning_rate: float = Field(3e-4, gt=0, lt=1, description="Learning rate")
    monitor: bool = Field(True, description="Enable training monitoring")
    
    # Optional parameters
    optimizer: str = Field("adam", description="Optimizer type")
    scheduler: Optional[str] = Field(None, description="Learning rate scheduler")
    augmentation: bool = Field(True, description="Enable data augmentation")
    early_stopping: bool = Field(True, description="Enable early stopping")
    save_best: bool = Field(True, description="Save best model")
    
    @validator('learning_rate')
    def validate_learning_rate(cls, v):
        if not 1e-6 <= v <= 1e-1:
            raise ValueError('Learning rate must be between 1e-6 and 1e-1')
        return v

class TrainingJobCreate(TrainingJobSpec):
    name: Optional[str] = None

class TrainingJobResponse(BaseModel):
    id: str
    name: Optional[str] = None
    dataset_id: str
    user_id: str
    spec_json: Dict[str, Any]
    model_type: str
    run_id: str
    status: JobStatusEnum
    current_epoch: int = 0
    total_epochs: int
    progress_percentage: float = 0.0
    metrics_json: Optional[Dict[str, Any]] = None
    best_metrics: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class TrainingJobUpdate(BaseModel):
    status: Optional[JobStatusEnum] = None
    current_epoch: Optional[int] = None
    progress_percentage: Optional[float] = None
    metrics_json: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None

class TrainingMetrics(BaseModel):
    epoch: int
    train_loss: float
    train_accuracy: Optional[float] = None
    val_loss: Optional[float] = None
    val_accuracy: Optional[float] = None
    learning_rate: float
    timestamp: datetime

# Model artifact models
class ModelArtifactResponse(BaseModel):
    id: str
    job_id: str
    name: str
    path: str
    artifact_type: str
    metrics_json: Optional[Dict[str, Any]] = None
    validation_accuracy: Optional[float] = None
    test_accuracy: Optional[float] = None
    size_bytes: Optional[int] = None
    version: str
    is_best: bool = False
    is_deployed: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True

# Taxonomy models
class TaxonomyLabelResponse(BaseModel):
    name: str
    display_name: str
    description: Optional[str] = None
    aliases: List[str] = []
    deprecated: bool = False

class TaxonomyGroupResponse(BaseModel):
    name: str
    display_name: str
    description: str
    labels: Dict[str, TaxonomyLabelResponse]
    color: Optional[str] = None
    icon: Optional[str] = None

class TaxonomyResponse(BaseModel):
    version: int
    created_at: str
    created_by: Optional[str] = None
    description: Optional[str] = None
    groups: Dict[str, TaxonomyGroupResponse]
    changelog: List[str] = []

class TaxonomyUpdateRequest(BaseModel):
    groups: Optional[Dict[str, Dict[str, Any]]] = None
    remove_labels: Optional[Dict[str, List[str]]] = None
    remove_groups: Optional[List[str]] = None
    description: Optional[str] = None

class TaxonomySearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Search query")
    group: Optional[TaxonomyGroupEnum] = None

class TaxonomySearchResult(BaseModel):
    group: str
    label: str
    display_name: str
    description: Optional[str] = None
    aliases: List[str] = []

# System models
class SystemHealthResponse(BaseModel):
    status: str  # healthy, degraded, unhealthy
    version: str
    uptime_seconds: float
    database: Dict[str, Any]
    storage: Dict[str, Any]
    services: Dict[str, str]
    timestamp: datetime

class QuotaStatus(BaseModel):
    name: str
    limit: int  # -1 for unlimited
    used: int
    remaining: Union[int, str]  # "unlimited" for unlimited quotas
    percentage: float
    exceeded: bool

class UserQuotaResponse(BaseModel):
    user_id: str
    plan: PlanTypeEnum
    quotas: Dict[str, QuotaStatus]
    overall_status: str  # ok, warning, exceeded

# Monitoring models
class TrainingProgressResponse(BaseModel):
    job_id: str
    status: JobStatusEnum
    current_epoch: int
    total_epochs: int
    progress_percentage: float
    elapsed_time_seconds: float
    estimated_remaining_seconds: Optional[float] = None
    current_metrics: Optional[TrainingMetrics] = None
    resource_usage: Optional[Dict[str, float]] = None

class SystemMetricsResponse(BaseModel):
    cpu_usage_percent: float
    memory_usage_percent: float
    disk_usage_percent: float
    gpu_usage_percent: Optional[float] = None
    active_training_jobs: int
    queued_jobs: int
    total_users: int
    total_datasets: int
    total_files: int
    timestamp: datetime

# Pagination models
class PaginationParams(BaseModel):
    page: int = Field(1, ge=1, description="Page number")
    size: int = Field(20, ge=1, le=100, description="Page size")
    sort_by: Optional[str] = Field(None, description="Field to sort by")
    sort_order: str = Field("desc", regex="^(asc|desc)$", description="Sort order")

class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    size: int
    pages: int
    has_next: bool
    has_prev: bool

# Audit models
class AuditLogResponse(BaseModel):
    id: str
    actor_id: Optional[str] = None
    actor_role: Optional[str] = None
    action: str
    entity: str
    entity_id: str
    endpoint: Optional[str] = None
    method: Optional[str] = None
    old_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Bulk operation models
class BulkOperationRequest(BaseModel):
    operation: str  # delete, update, move
    target_ids: List[str] = Field(..., min_items=1)
    parameters: Optional[Dict[str, Any]] = None

class BulkOperationResponse(BaseResponse):
    total_requested: int
    successful: int
    failed: int
    results: List[Dict[str, Any]]

# Export models
class ExportRequest(BaseModel):
    format: str = Field("json", regex="^(json|csv|excel)$")
    filters: Optional[Dict[str, Any]] = None
    include_metadata: bool = True

class ExportResponse(BaseResponse):
    download_url: str
    expires_at: datetime
    file_size_bytes: int

# Validation helpers
def validate_split_ratios(ratios: Dict[str, float]) -> Dict[str, float]:
    """Validate that split ratios sum to 1.0"""
    total = sum(ratios.values())
    if abs(total - 1.0) > 1e-6:
        raise ValueError(f"Split ratios must sum to 1.0, got {total}")
    
    for split, ratio in ratios.items():
        if ratio < 0 or ratio > 1:
            raise ValueError(f"Split ratio for {split} must be between 0 and 1, got {ratio}")
    
    return ratios

# Custom validators
class SplitPolicyValidator(BaseModel):
    train: float = Field(..., ge=0, le=1)
    val: float = Field(..., ge=0, le=1)
    test: float = Field(..., ge=0, le=1)
    
    @validator('test')
    def validate_sum(cls, v, values):
        total = values.get('train', 0) + values.get('val', 0) + v
        if abs(total - 1.0) > 1e-6:
            raise ValueError('Split ratios must sum to 1.0')
        return v