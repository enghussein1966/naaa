"""
Access Tracking Routes for Medical AI System
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from datetime import datetime
from ..audit import audit_logger


# Create router
router = APIRouter(prefix="/api/access", tags=["Access Tracking"])


# Pydantic models for request/response
class FileAccessLog(BaseModel):
    user_id: int
    file_id: str
    file_name: str
    access_time: datetime
    action: str  # read, write, delete
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class FileAccessRequest(BaseModel):
    user_id: int
    file_id: str
    file_name: str
    action: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class FileAccessResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    error: Optional[str] = None


class FileAccessHistoryResponse(BaseModel):
    success: bool
    access_logs: List[Dict[str, Any]]
    error: Optional[str] = None


def require_access_tracking_permission(user_id: int = 1):  # Placeholder
    """
    Dependency to require access tracking permission
    In a real implementation, this would extract user_id from request
    and check permissions
    """
    # In a real implementation:
    # rbac_manager.require_permission(user_id, Permission.VIEW_AUDIT_LOGS)
    pass


@router.post("/log", response_model=FileAccessResponse)
async def log_file_access(
    request: FileAccessRequest,
    user_id: int = Depends(require_access_tracking_permission)
):
    """
    Log file access for audit trail
    """
    try:
        # Log the file access
        audit_logger.log_user_action(
            user_id=request.user_id,
            action=request.action,
            resource_type="medical_file",
            resource_id=request.file_id,
            details={
                'file_name': request.file_name,
                'access_type': request.action
            },
            ip_address=request.ip_address,
            user_agent=request.user_agent
        )
        
        return FileAccessResponse(
            success=True,
            message=f"File access logged successfully for {request.file_name}"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{user_id}", response_model=FileAccessHistoryResponse)
async def get_user_access_history(
    user_id: int,
    limit: int = 100
):
    """
    Get file access history for a user
    """
    try:
        # Get audit logs for file access
        logs = audit_logger.get_user_audit_logs(user_id, limit)
        
        # Filter for file access logs
        file_access_logs = [
            log for log in logs 
            if log.get('resource_type') == 'medical_file'
        ]
        
        return FileAccessHistoryResponse(
            success=True,
            access_logs=file_access_logs
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/file/{file_id}", response_model=FileAccessHistoryResponse)
async def get_file_access_history(
    file_id: str,
    limit: int = 100
):
    """
    Get access history for a specific file
    """
    try:
        # Get audit logs for this file
        logs = audit_logger.get_audit_logs_by_action("read", limit)
        
        # Filter for this specific file
        file_access_logs = [
            log for log in logs 
            if log.get('resource_id') == file_id and 
               log.get('resource_type') == 'medical_file'
        ]
        
        return FileAccessHistoryResponse(
            success=True,
            access_logs=file_access_logs
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recent", response_model=FileAccessHistoryResponse)
async def get_recent_access_logs(
    limit: int = 50
):
    """
    Get recent file access logs across the system
    """
    try:
        # Get recent audit logs
        logs = audit_logger.get_audit_logs_by_action("read", limit)
        
        # Filter for file access logs
        file_access_logs = [
            log for log in logs 
            if log.get('resource_type') == 'medical_file'
        ]
        
        return FileAccessHistoryResponse(
            success=True,
            access_logs=file_access_logs
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))