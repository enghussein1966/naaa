"""
Comparison management endpoints.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.core.database import get_db
from backend.core.security import get_current_user
from backend.database.models import User, Comparison, ProcessingStatus


router = APIRouter()


class ComparisonResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    comparison_type: str
    algorithm: str
    status: ProcessingStatus
    progress: float
    results: Optional[dict]
    created_at: str

    class Config:
        from_attributes = True


@router.get("", response_model=List[ComparisonResponse])
async def list_comparisons(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List user's comparisons."""
    comparisons = db.query(Comparison).filter(
        Comparison.created_by_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return comparisons


@router.get("/{comparison_id}", response_model=ComparisonResponse)
async def get_comparison(
    comparison_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get comparison by ID."""
    comparison = db.query(Comparison).filter(
        Comparison.id == comparison_id,
        Comparison.created_by_id == current_user.id
    ).first()
    
    if not comparison:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comparison not found"
        )
    
    return comparison