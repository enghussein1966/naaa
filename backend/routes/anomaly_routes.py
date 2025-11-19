"""
Anomaly Detection Routes for Medical AI System
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional
from ..anomaly_detection import (
    detect_patient_anomalies, 
    generate_anomaly_alert
)


# Create router
router = APIRouter(prefix="/api/anomalies", tags=["Anomaly Detection"])


# Pydantic models for request/response
class AnomalyDetectionRequest(BaseModel):
    patient_data: Dict[str, Any]
    method: Optional[str] = "statistical"
    user_id: Optional[int] = None


class AnomalyDetectionResponse(BaseModel):
    success: bool
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class AnomalyAlertRequest(BaseModel):
    detection_result: Dict[str, Any]
    user_id: Optional[int] = None


class AnomalyAlertResponse(BaseModel):
    alert_generated: bool
    message: Optional[str] = None
    error: Optional[str] = None


def require_anomaly_permission(user_id: int = 1):  # Placeholder
    """
    Dependency to require anomaly detection permission
    In a real implementation, this would extract user_id from request
    and check permissions
    """
    # In a real implementation:
    # rbac_manager.require_permission(user_id, Permission.VIEW_ALL_RECORDS)
    pass


@router.post("/detect", response_model=AnomalyDetectionResponse)
async def detect_anomalies(
    request: AnomalyDetectionRequest,
    user_id: int = Depends(require_anomaly_permission)
):
    """
    Detect anomalies in patient medical data
    """
    try:
        result = detect_patient_anomalies(
            patient_data=request.patient_data,
            method=request.method or "statistical",
            user_id=request.user_id
        )
        
        if not result.get('success', False):
            raise HTTPException(status_code=500, detail=result.get('error'))
        
        return AnomalyDetectionResponse(
            success=True,
            result=result.get('result')
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/alert", response_model=AnomalyAlertResponse)
async def generate_alert(
    request: AnomalyAlertRequest,
    user_id: int = Depends(require_anomaly_permission)
):
    """
    Generate alert for detected anomalies
    """
    try:
        result = generate_anomaly_alert(
            detection_result=request.detection_result,
            user_id=request.user_id
        )
        
        if not result.get('alert_generated', False):
            return AnomalyAlertResponse(
                alert_generated=False,
                message=result.get('message', 'No anomalies detected')
            )
        
        return AnomalyAlertResponse(
            alert_generated=True,
            message=result.get('message')
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/methods")
async def get_detection_methods():
    """
    Get available anomaly detection methods
    """
    methods = {
        'statistical': 'Statistical anomaly detection using z-scores',
        'ml': 'Machine learning anomaly detection using Isolation Forest',
        'clustering': 'Clustering-based anomaly detection using DBSCAN',
        'threshold': 'Threshold-based anomaly detection'
    }
    
    return {
        'success': True,
        'methods': methods
    }