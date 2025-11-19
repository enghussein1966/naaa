"""
FastAPI main application for the Admin Training Dashboard.
Provides REST API endpoints for dataset management, file upload, training orchestration, and user management.
"""

import os
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import uvicorn
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, asc

# Import our modules
from database.config import get_db_session, get_database, check_database_health
from database.models import User, Dataset, File as FileModel, TrainingJob, ModelArtifact, AuditLog
from core.taxonomy import get_taxonomy_manager
from core.file_router import get_file_router
from core.data_splitter import get_split_manager
from core.rbac import get_rbac_manager, Permission, Feature, require_permission, require_feature
from training.celery_app import job_manager, task_monitor, check_celery_health
from api.schemas import *

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting Admin Training Dashboard API...")
    
    # Initialize database
    db = get_database()
    if not db.test_connection():
        logger.error("Database connection failed")
        raise RuntimeError("Database connection failed")
    
    # Initialize core services
    taxonomy_manager = get_taxonomy_manager()
    taxonomy_manager.load_taxonomy()
    
    file_router = get_file_router()
    split_manager = get_split_manager()
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Admin Training Dashboard API...")

app = FastAPI(
    title="Admin Training Dashboard API",
    description="REST API for multimodal machine learning training and dataset management",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],  # React/Vue dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*.multimodal-comparator.com"]
)

# Security
security = HTTPBearer()

# Authentication dependency
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db_session)
) -> User:
    """Get current authenticated user"""
    token = credentials.credentials
    
    # This would be implemented with JWT token validation
    # For now, mock implementation
    user = db.query(User).filter(User.email == "admin@multimodal-comparator.com").first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user

# Optional auth dependency
async def get_current_user_optional(
    request: Request,
    db: Session = Depends(get_db_session)
) -> Optional[User]:
    """Get current user if authenticated, None otherwise"""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    
    try:
        user = await get_current_user(
            HTTPAuthorizationCredentials(scheme="Bearer", credentials=auth_header[7:]),
            db
        )
        return user
    except HTTPException:
        return None

# Root endpoint
@app.get("/", response_model=Dict[str, str])
async def root():
    """API root endpoint"""
    return {
        "message": "Admin Training Dashboard API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

# Health check
@app.get("/health", response_model=SystemHealthResponse)
async def health_check():
    """System health check"""
    health = check_database_health()
    celery_health = check_celery_health()
    
    return SystemHealthResponse(
        status="healthy" if health["connection"] and celery_health["status"] == "healthy" else "unhealthy",
        version="1.0.0",
        uptime_seconds=0.0,  # Would be calculated from app start time
        database=health,
        storage={"available": True, "free_space_gb": 100.0},
        services={
            "training": "running" if celery_health["status"] == "healthy" else "unhealthy",
            "file_router": "running",
            "celery_workers": str(celery_health.get("worker_count", 0))
        },
        timestamp=datetime.utcnow()
    )

# Authentication endpoints
@app.post("/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db_session)):
    """User login"""
    user = db.query(User).filter(User.email == request.email).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # This would verify password hash
    # For now, mock implementation
    
    # Generate tokens (would use JWT)
    access_token = f"access_token_for_{user.id}"
    refresh_token = f"refresh_token_for_{user.id}"
    
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=3600,
        user=UserResponse.from_orm(user)
    )

@app.post("/auth/refresh", response_model=Dict[str, str])
async def refresh_token(request: TokenRefreshRequest):
    """Refresh access token"""
    # Would validate refresh token and generate new access token
    return {
        "access_token": "new_access_token",
        "token_type": "bearer",
        "expires_in": "3600"
    }

# User management endpoints
@app.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse.from_orm(current_user)

@app.get("/me/stats", response_model=UserStats)
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Get user statistics"""
    dataset_count = db.query(Dataset).filter(Dataset.owner_id == current_user.id).count()
    file_count = db.query(FileModel).filter(FileModel.uploader_id == current_user.id).count()
    job_count = db.query(TrainingJob).filter(TrainingJob.user_id == current_user.id).count()
    
    return UserStats(
        total_datasets=dataset_count,
        total_files=file_count,
        total_training_jobs=job_count,
        storage_used_gb=0.0,
        plan_limits={}
    )

@app.get("/me/quotas", response_model=UserQuotaResponse)
async def get_user_quotas(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Get user quota status"""
    rbac = get_rbac_manager(db)
    quotas = rbac.get_plan_quotas(current_user.plan)
    
    quota_status = {}
    for name, quota in quotas.items():
        quota_status[name] = QuotaStatus(
            name=name,
            limit=quota.limit,
            used=quota.used,
            remaining="unlimited" if quota.limit == -1 else quota.remaining(),
            percentage=quota.usage_percentage(),
            exceeded=quota.is_exceeded()
        )
    
    return UserQuotaResponse(
        user_id=current_user.id,
        plan=PlanTypeEnum(current_user.plan),
        quotas=quota_status,
        overall_status="ok"
    )

# Dataset management endpoints
@app.post("/admin/datasets", response_model=DatasetResponse)
async def create_dataset(
    dataset: DatasetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Create a new dataset"""
    # Check permissions
    rbac = get_rbac_manager(db)
    context = rbac.create_access_context(current_user.id)
    allowed, reason = rbac.check_access(context, required_permission=Permission.DATASET_CREATE)
    
    if not allowed:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=reason)
    
    # Create dataset
    db_dataset = Dataset(
        name=dataset.name,
        description=dataset.description,
        media_type=dataset.media_type.value,
        owner_id=current_user.id
    )
    
    db.add(db_dataset)
    db.commit()
    db.refresh(db_dataset)
    
    return DatasetResponse.from_orm(db_dataset)

@app.get("/admin/datasets", response_model=List[DatasetResponse])
async def list_datasets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session),
    page: int = 1,
    size: int = 20
):
    """List user's datasets"""
    offset = (page - 1) * size
    
    datasets = db.query(Dataset).filter(
        Dataset.owner_id == current_user.id
    ).offset(offset).limit(size).all()
    
    return [DatasetResponse.from_orm(dataset) for dataset in datasets]

@app.get("/admin/datasets/{dataset_id}", response_model=DatasetResponse)
async def get_dataset(
    dataset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Get dataset by ID"""
    dataset = db.query(Dataset).filter(
        and_(Dataset.id == dataset_id, Dataset.owner_id == current_user.id)
    ).first()
    
    if not dataset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")
    
    return DatasetResponse.from_orm(dataset)

@app.put("/admin/datasets/{dataset_id}", response_model=DatasetResponse)
async def update_dataset(
    dataset_id: str,
    dataset_update: DatasetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Update dataset"""
    dataset = db.query(Dataset).filter(
        and_(Dataset.id == dataset_id, Dataset.owner_id == current_user.id)
    ).first()
    
    if not dataset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")
    
    # Update fields
    if dataset_update.name is not None:
        dataset.name = dataset_update.name
    if dataset_update.description is not None:
        dataset.description = dataset_update.description
    
    dataset.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(dataset)
    
    return DatasetResponse.from_orm(dataset)

@app.delete("/admin/datasets/{dataset_id}")
async def delete_dataset(
    dataset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Delete dataset"""
    dataset = db.query(Dataset).filter(
        and_(Dataset.id == dataset_id, Dataset.owner_id == current_user.id)
    ).first()
    
    if not dataset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")
    
    db.delete(dataset)
    db.commit()
    
    return {"message": "Dataset deleted successfully"}

# File upload and routing endpoints
@app.post("/admin/uploads", response_model=FileMetadataResponse)
async def upload_file(
    file: UploadFile = File(...),
    dataset_id: str = Form(...),
    media_type: Optional[str] = Form(None),
    group: str = Form(...),
    label: str = Form(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Upload and route a single file"""
    # Validate dataset ownership
    dataset = db.query(Dataset).filter(
        and_(Dataset.id == dataset_id, Dataset.owner_id == current_user.id)
    ).first()
    
    if not dataset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")
    
    # Validate taxonomy
    taxonomy_manager = get_taxonomy_manager()
    valid, error = taxonomy_manager.validate_label_path(group, label)
    if not valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    
    # Save uploaded file temporarily
    temp_path = f"uploads/temp/{file.filename}"
    os.makedirs(os.path.dirname(temp_path), exist_ok=True)
    
    with open(temp_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    try:
        # Route file
        file_router = get_file_router()
        
        # Determine split (for now, use default train)
        split = "train"  # This would be determined by split policy
        
        metadata = file_router.route_file(
            src_path=temp_path,
            group=group,
            label=label,
            split=split,
            uploader_id=current_user.id,
            uploader_role=current_user.role,
            media_type=media_type,
            dataset_id=dataset_id
        )
        
        # Save to database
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
            uploader_id=current_user.id
        )
        
        db.add(db_file)
        db.commit()
        db.refresh(db_file)
        
        return FileMetadataResponse.from_orm(db_file)
    
    except Exception as e:
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@app.post("/admin/route", response_model=RouteResponse)
async def route_files(
    request: BatchRouteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Route existing files based on rules"""
    # Validate dataset
    dataset = db.query(Dataset).filter(
        and_(Dataset.id == request.dataset_id, Dataset.owner_id == current_user.id)
    ).first()
    
    if not dataset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")
    
    # This would implement batch file routing logic
    # For now, return mock response
    return RouteResponse(
        routed_files=[],
        failed_files=[],
        total_processed=0,
        success_count=0,
        failure_count=0
    )

# Training job endpoints
@app.post("/admin/training/jobs", response_model=TrainingJobResponse)
async def create_training_job(
    job_spec: TrainingJobCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Create and start a training job"""
    # Check permissions
    rbac = get_rbac_manager(db)
    context = rbac.create_access_context(current_user.id)
    allowed, reason = rbac.check_access(context, required_permission=Permission.TRAINING_CREATE)
    
    if not allowed:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=reason)
    
    # Validate dataset
    dataset = db.query(Dataset).filter(
        and_(Dataset.id == job_spec.dataset_id, Dataset.owner_id == current_user.id)
    ).first()
    
    if not dataset:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")
    
    # Create training job
    import uuid
    run_id = str(uuid.uuid4())[:8]
    
    db_job = TrainingJob(
        dataset_id=job_spec.dataset_id,
        user_id=current_user.id,
        name=job_spec.name or f"Training_{run_id}",
        spec_json=job_spec.dict(),
        model_type=job_spec.model_type.value,
        run_id=run_id,
        total_epochs=job_spec.epochs,
        status="PENDING"
    )
    
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    
    # Submit job to Celery queue
    try:
        task_id = job_manager.submit_training_job(db_job.id, job_spec.dict())
        logger.info(f"Created and submitted training job {db_job.id} with task {task_id}")
    except Exception as e:
        logger.error(f"Failed to submit training job to queue: {e}")
        db_job.status = "FAILED"
        db_job.error_message = f"Failed to submit to queue: {e}"
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit training job"
        )
    
    return TrainingJobResponse.from_orm(db_job)

@app.get("/admin/training/jobs", response_model=List[TrainingJobResponse])
async def list_training_jobs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session),
    status_filter: Optional[str] = None,
    page: int = 1,
    size: int = 20
):
    """List user's training jobs"""
    query = db.query(TrainingJob).filter(TrainingJob.user_id == current_user.id)
    
    if status_filter:
        query = query.filter(TrainingJob.status == status_filter.upper())
    
    offset = (page - 1) * size
    jobs = query.order_by(desc(TrainingJob.created_at)).offset(offset).limit(size).all()
    
    return [TrainingJobResponse.from_orm(job) for job in jobs]

@app.get("/admin/training/jobs/{job_id}", response_model=TrainingJobResponse)
async def get_training_job(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Get training job details"""
    job = db.query(TrainingJob).filter(
        and_(TrainingJob.id == job_id, TrainingJob.user_id == current_user.id)
    ).first()
    
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Training job not found")
    
    return TrainingJobResponse.from_orm(job)

@app.put("/admin/training/jobs/{job_id}", response_model=TrainingJobResponse)
async def update_training_job(
    job_id: str,
    job_update: TrainingJobUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Update training job (for monitoring/control)"""
    job = db.query(TrainingJob).filter(
        and_(TrainingJob.id == job_id, TrainingJob.user_id == current_user.id)
    ).first()
    
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Training job not found")
    
    # Update fields
    if job_update.status is not None:
        job.status = job_update.status.value
    if job_update.current_epoch is not None:
        job.current_epoch = job_update.current_epoch
    if job_update.progress_percentage is not None:
        job.progress_percentage = job_update.progress_percentage
    if job_update.metrics_json is not None:
        job.metrics_json = job_update.metrics_json
    if job_update.error_message is not None:
        job.error_message = job_update.error_message
    
    db.commit()
    db.refresh(job)
    
    return TrainingJobResponse.from_orm(job)

@app.delete("/admin/training/jobs/{job_id}")
async def cancel_training_job(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Cancel a training job"""
    job = db.query(TrainingJob).filter(
        and_(TrainingJob.id == job_id, TrainingJob.user_id == current_user.id)
    ).first()
    
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Training job not found")
    
    if job.status in ["COMPLETED", "FAILED", "CANCELLED"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel job in {job.status} status"
        )
    
    # Cancel job in Celery
    try:
        cancelled = job_manager.cancel_training_job(job_id)
        if cancelled:
            return {"message": "Training job cancelled successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to cancel training job"
            )
    except Exception as e:
        logger.error(f"Failed to cancel job {job_id}: {e}")
        # Fallback to manual status update
        job.status = "CANCELLED"
        job.cancelled_at = datetime.utcnow()
        db.commit()
        return {"message": "Training job cancelled (manual)"}

# Taxonomy endpoints
@app.get("/admin/taxonomy", response_model=TaxonomyResponse)
async def get_taxonomy():
    """Get current taxonomy"""
    taxonomy_manager = get_taxonomy_manager()
    taxonomy = taxonomy_manager.load_taxonomy()
    
    return TaxonomyResponse(
        version=taxonomy.get_version(),
        created_at=taxonomy.metadata.created_at,
        created_by=taxonomy.metadata.created_by,
        description=taxonomy.metadata.description,
        groups={
            name: TaxonomyGroupResponse(
                name=group.name,
                display_name=group.display_name,
                description=group.description,
                labels={
                    label_name: TaxonomyLabelResponse(
                        name=label.name,
                        display_name=label.display_name,
                        description=label.description,
                        aliases=label.aliases,
                        deprecated=label.deprecated
                    )
                    for label_name, label in group.labels.items()
                },
                color=group.color,
                icon=group.icon
            )
            for name, group in taxonomy.groups.items()
        },
        changelog=taxonomy.metadata.changelog
    )

@app.put("/admin/taxonomy", response_model=TaxonomyResponse)
async def update_taxonomy(
    update_request: TaxonomyUpdateRequest,
    current_user: User = Depends(get_current_user)
):
    """Update taxonomy (admin only)"""
    # Check admin permission
    rbac = get_rbac_manager(None)  # Would need proper session
    # This would check for TAXONOMY_UPDATE permission
    
    taxonomy_manager = get_taxonomy_manager()
    changes = update_request.dict(exclude_none=True)
    
    try:
        updated_taxonomy = taxonomy_manager.create_new_version(
            changes=changes,
            created_by=current_user.id
        )
        
        # Return updated taxonomy (similar to get_taxonomy)
        return await get_taxonomy()
    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@app.post("/admin/taxonomy/search", response_model=List[TaxonomySearchResult])
async def search_taxonomy(request: TaxonomySearchRequest):
    """Search taxonomy labels"""
    taxonomy_manager = get_taxonomy_manager()
    results = taxonomy_manager.search_labels(
        query=request.query,
        group=request.group.value if request.group else None
    )
    
    return [
        TaxonomySearchResult(
            group=result['group'],
            label=result['label'],
            display_name=result['display_name'],
            description=result['description'],
            aliases=result['aliases']
        )
        for result in results
    ]

# Model artifact endpoints
@app.get("/admin/models", response_model=List[ModelArtifactResponse])
async def list_model_artifacts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session),
    job_id: Optional[str] = None
):
    """List model artifacts"""
    query = db.query(ModelArtifact).join(TrainingJob).filter(
        TrainingJob.user_id == current_user.id
    )
    
    if job_id:
        query = query.filter(ModelArtifact.job_id == job_id)
    
    artifacts = query.order_by(desc(ModelArtifact.created_at)).all()
    
    return [ModelArtifactResponse.from_orm(artifact) for artifact in artifacts]

# Monitoring and system endpoints
@app.get("/admin/monitoring/system", response_model=SystemMetricsResponse)
async def get_system_metrics(current_user: User = Depends(get_current_user)):
    """Get current system metrics"""
    # Check admin permission
    rbac = get_rbac_manager(None)
    # Would check admin permission here
    
    # Get metrics from monitoring task
    from training.tasks.monitoring_tasks import update_system_metrics
    try:
        metrics = update_system_metrics.apply().get(timeout=10)
        
        return SystemMetricsResponse(
            cpu_usage_percent=metrics['system']['cpu_percent'],
            memory_usage_percent=metrics['system']['memory_percent'],
            disk_usage_percent=metrics['system']['disk_percent'],
            gpu_usage_percent=metrics['gpu']['devices'][0]['gpu_utilization'] if metrics['gpu']['available'] and metrics['gpu']['devices'] else None,
            active_training_jobs=metrics['training']['active_jobs'],
            queued_jobs=metrics['training']['queued_jobs'],
            total_users=0,  # Would be calculated
            total_datasets=0,  # Would be calculated
            total_files=0,  # Would be calculated
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        logger.error(f"Failed to get system metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve system metrics"
        )

@app.get("/admin/monitoring/jobs")
async def get_active_jobs(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get information about active Celery tasks"""
    # Check admin permission
    
    try:
        active_tasks = task_monitor.get_active_tasks()
        worker_stats = task_monitor.get_worker_stats()
        queue_lengths = task_monitor.get_queue_lengths()
        
        return {
            "active_tasks": active_tasks,
            "worker_stats": worker_stats,
            "queue_lengths": queue_lengths,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Failed to get job monitoring info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve job monitoring information"
        )

@app.get("/admin/training/jobs/{job_id}/progress", response_model=TrainingProgressResponse)
async def get_training_progress(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db_session)
):
    """Get detailed training job progress"""
    job = db.query(TrainingJob).filter(
        and_(TrainingJob.id == job_id, TrainingJob.user_id == current_user.id)
    ).first()
    
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Training job not found")
    
    # Get progress from job manager
    try:
        progress_info = job_manager.get_job_progress(job_id)
        
        if not progress_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Progress information not available"
            )
        
        # Calculate elapsed time
        elapsed_seconds = 0
        if job.started_at:
            elapsed_seconds = (datetime.utcnow() - job.started_at).total_seconds()
        
        # Estimate remaining time
        estimated_remaining = None
        if job.current_epoch > 0 and job.total_epochs > job.current_epoch:
            avg_time_per_epoch = elapsed_seconds / job.current_epoch
            remaining_epochs = job.total_epochs - job.current_epoch
            estimated_remaining = avg_time_per_epoch * remaining_epochs
        
        return TrainingProgressResponse(
            job_id=job_id,
            status=JobStatusEnum(job.status),
            current_epoch=job.current_epoch,
            total_epochs=job.total_epochs,
            progress_percentage=job.progress_percentage,
            elapsed_time_seconds=elapsed_seconds,
            estimated_remaining_seconds=estimated_remaining,
            current_metrics=None,  # Would extract from metrics_json
            resource_usage=progress_info.get('info', {})
        )
    
    except Exception as e:
        logger.error(f"Failed to get training progress: {e}")
        # Fallback to basic job info
        return TrainingProgressResponse(
            job_id=job_id,
            status=JobStatusEnum(job.status),
            current_epoch=job.current_epoch,
            total_epochs=job.total_epochs,
            progress_percentage=job.progress_percentage,
            elapsed_time_seconds=0,
            current_metrics=None
        )

# Static file serving
app.mount("/static", StaticFiles(directory="static"), name="static")

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            message=exc.detail,
            error_code=f"HTTP_{exc.status_code}"
        ).dict()
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            message="Internal server error",
            error_code="INTERNAL_ERROR"
        ).dict()
    )

# Run the application
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )