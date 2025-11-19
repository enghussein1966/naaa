"""
Training job management endpoints.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.core.database import get_db
from backend.core.security import get_current_user
from backend.database.models import User, TrainingJob, TrainingStatus


router = APIRouter()


class TrainingJobResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    model_type: str
    status: TrainingStatus
    progress: float
    current_epoch: Optional[int]
    total_epochs: Optional[int]
    metrics: Optional[dict]
    created_at: str

    class Config:
        from_attributes = True


@router.get("", response_model=List[TrainingJobResponse])
async def list_training_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List user's training jobs."""
    jobs = db.query(TrainingJob).filter(
        TrainingJob.created_by_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return jobs


@router.get("/{job_id}", response_model=TrainingJobResponse)
async def get_training_job(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get training job by ID."""
    job = db.query(TrainingJob).filter(
        TrainingJob.id == job_id,
        TrainingJob.created_by_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Training job not found"
        )
    
    return job